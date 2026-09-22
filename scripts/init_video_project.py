# -*- coding: utf-8 -*-
"""从载恩视觉系统的视频模板生成一个新工程。

用法:
    python init_video_project.py <project-name> [--dest <目录>]

生成后依次执行:
    1. 编辑 <project>/scripts/content.py   —— 唯一内容源（章节 / 台词 / 字幕 / 画面数据）
    2. python <project>/scripts/build_voice.py        —— 生成配音与字幕排期
    3. python <project>/scripts/build_scenes.py --orient=v   （或 --orient=h 出横屏）
    4. npx hyperframes check && npx hyperframes render
"""
import argparse
import os
import shutil
import sys

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE = os.path.join(SKILL_DIR, "assets", "video-template")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name", help="工程目录名，例如 zaien-us-3min")
    ap.add_argument("--dest", default=os.getcwd(), help="工程落地目录（默认当前目录）")
    args = ap.parse_args()

    dest = os.path.join(os.path.abspath(args.dest), args.name)
    if os.path.exists(dest):
        sys.exit("目标目录已存在: %s" % dest)

    shutil.copytree(TEMPLATE, dest)

    pkg = os.path.join(dest, "package.json")
    if os.path.exists(pkg):
        with open(pkg, encoding="utf-8") as fh:
            text = fh.read()
        text = text.replace("zien-video-project", args.name)
        with open(pkg, "w", encoding="utf-8") as fh:
            fh.write(text)
    else:
        text = None

    print("工程已生成: %s" % dest)
    print("")
    print("下一步:")
    print("  1) 改内容      %s\\scripts\\content.py" % dest)
    print("  2) 生成配音    python \"%s\\scripts\\build_voice.py\" zh-CN-XiaoxiaoNeural +2%%" % dest)
    print("  3) 生成场景    python \"%s\\scripts\\build_scenes.py\" --orient=v   # 或 --orient=h" % dest)
    print("  4) 检查        cd \"%s\" && npx hyperframes check" % dest)
    print("  5) 渲染        npx hyperframes render --quality looks --fps 30 --output renders/final.mp4")
    print("")
    print("提示: 配音需要联网并走本机代理（$env:HTTPS_PROXY=\"http://127.0.0.1:7897\"）；")
    print("      渲染前设置 $env:HYPERFRAMES_BROWSER_PATH 指向本机 Chrome。")


if __name__ == "__main__":
    main()
