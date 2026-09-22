# -*- coding: utf-8 -*-
"""生成 3 分钟讲解视频的旁白音轨与字幕排期。

用法: python scripts/build_voice.py [voice] [rate]
输出: assets/audio/narration.wav + assets/audio/schedule.json
"""
import asyncio
import json
import os
import subprocess
import sys

import edge_tts

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import CHAPTERS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICE_DIR = os.path.join(ROOT, "assets", "voice")
AUDIO_DIR = os.path.join(ROOT, "assets", "audio")
FFMPEG = os.environ.get("ZIEN_FFMPEG", r"F:\全局工具箱\工具\ffmpeg\ffmpeg.exe")
FFPROBE = os.environ.get("ZIEN_FFPROBE", r"F:\全局工具箱\工具\ffmpeg\ffprobe.exe")

VOICE = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("ZIEN_VOICE", "zh-CN-XiaoxiaoNeural")
RATE = sys.argv[2] if len(sys.argv) > 2 else "+8%"
# 语气微调：亲和/缓和的旁白可以把音高压低一点点（例：ZIEN_TTS_PITCH=-2Hz）
PITCH = os.environ.get("ZIEN_TTS_PITCH", "+0Hz")
# edge-tts 需要联网访问微软语音服务；本机如走代理，显式传入（aiohttp 的 env 代理在部分环境不生效）
PROXY = os.environ.get("ZIEN_TTS_PROXY") or os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")

LEAD_IN = 0.40          # 视频开头留白
LINE_GAP = 0.26         # 句与句之间
CHAPTER_GAP = 0.70      # 章节之间
CAP_LEAD = 0.06         # 字幕比声音略早出现


def duration(path):
    out = subprocess.run(
        [FFPROBE, "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", path],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())


def trim(src, dst):
    af = ("areverse,silenceremove=start_periods=1:start_duration=0.05:"
          "start_threshold=-45dB,areverse")
    subprocess.run(
        [FFMPEG, "-y", "-v", "error", "-i", src, "-af", af,
         "-ar", "48000", "-ac", "2", dst],
        check=True,
    )
    return duration(dst)


def wav(path, seconds, rate=48000):
    subprocess.run(
        [FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i",
         "anullsrc=r=%d:cl=stereo" % rate, "-t", "%.4f" % seconds, path],
        check=True,
    )
    return path


def split_captions(caps, start, end):
    """按字数比例把一个句子的时间切给多条字幕。"""
    weights = [max(len(c), 1) for c in caps]
    total = sum(weights)
    span = end - start
    out, cursor = [], start
    for i, (cap, weight) in enumerate(zip(caps, weights)):
        piece = span * weight / total
        s = cursor
        e = cursor + piece
        # 字幕提前一点点出现，结尾留一点余量
        out.append({
            "text": cap,
            "start": round(max(0.0, s - CAP_LEAD), 3),
            "end": round(e - 0.02 if i < len(caps) - 1 else e, 3),
        })
        cursor = e
    return out


async def synth(index, text, path):
    kwargs = {"proxy": PROXY} if PROXY else {}
    await edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH, **kwargs).save(path)
    return path


async def main():
    os.makedirs(VOICE_DIR, exist_ok=True)
    os.makedirs(AUDIO_DIR, exist_ok=True)

    clips = []          # 播放顺序: ("silence", seconds) 或 ("clip", path)
    captions = []
    chapter_rows = []
    lines_out = []
    cursor = LEAD_IN
    counter = 0

    for ci, chapter in enumerate(CHAPTERS):
        if ci > 0:
            clips.append(("silence", CHAPTER_GAP - LINE_GAP))
            cursor += CHAPTER_GAP - LINE_GAP
        chapter_start = cursor
        for li, line in enumerate(chapter["lines"]):
            counter += 1
            raw = os.path.join(VOICE_DIR, "l%03d.mp3" % counter)
            await synth(counter, line["say"], raw)
            trimmed = os.path.join(VOICE_DIR, "l%03d.wav" % counter)
            dur = trim(raw, trimmed)
            clips.append(("clip", trimmed))
            start = cursor
            end = cursor + dur
            rows = split_captions(line["caps"], start, end)
            captions.extend(rows)
            lines_out.append({"chapter": chapter["id"], "i": li, "start": round(start, 3),
                              "end": round(end, 3), "dur": round(dur, 3)})
            print("%s L%d %6.3fs  %s" % (chapter["id"], li + 1, dur, line["say"][:22]),
                  flush=True)
            cursor = end + LINE_GAP
            clips.append(("silence", 0))
            clips.pop()  # 占位避免意外，真实静音在下一句前处理

        chapter_rows.append({
            "id": chapter["id"],
            "no": chapter["no"],
            "start": round(chapter_start, 3),
            "end": round(cursor - LINE_GAP, 3),
        })

    speech_end = chapter_rows[-1]["end"]
    total = round(speech_end + 1.0, 2)

    # 组装音轨
    order = []
    lead = wav(os.path.join(AUDIO_DIR, "_lead.wav"), LEAD_IN)
    order.append(lead)
    gap_line = wav(os.path.join(AUDIO_DIR, "_gap_line.wav"), LINE_GAP)
    gap_chapter = wav(os.path.join(AUDIO_DIR, "_gap_chapter.wav"), CHAPTER_GAP)
    tail = wav(os.path.join(AUDIO_DIR, "_tail.wav"), total - speech_end)

    counter = 0
    for ci, chapter in enumerate(CHAPTERS):
        for li in range(len(chapter["lines"])):
            counter += 1
            order.append(os.path.join(VOICE_DIR, "l%03d.wav" % counter))
            is_last_overall = (ci == len(CHAPTERS) - 1 and li == len(chapter["lines"]) - 1)
            if not is_last_overall:
                order.append(gap_chapter if li == len(chapter["lines"]) - 1 else gap_line)
    order.append(tail)

    listfile = os.path.join(AUDIO_DIR, "_list.txt")
    with open(listfile, "w", encoding="utf-8") as fh:
        for path in order:
            fh.write("file '%s'\n" % path.replace("\\", "/"))

    narration = os.path.join(AUDIO_DIR, "narration.wav")
    subprocess.run(
        [FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0",
         "-i", listfile, "-c", "copy", narration],
        check=True,
    )

    payload = {
        "voice": VOICE,
        "rate": RATE,
        "total": total,
        "speech_end": round(speech_end, 3),
        "audio": "assets/audio/narration.wav",
        "audio_duration": round(duration(narration), 3),
        "chapters": chapter_rows,
        "lines": lines_out,
        "captions": captions,
    }
    with open(os.path.join(AUDIO_DIR, "schedule.json"), "w", encoding="utf-8") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)

    print("--- captions: %d · speech end %.2fs · video %.2fs · audio %.2fs"
          % (len(captions), speech_end, total, payload["audio_duration"]))


if __name__ == "__main__":
    asyncio.run(main())
