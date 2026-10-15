#!/usr/bin/env python3
"""品牌黄取值对照：把候选黄渲成满黄色稿，并算出客观差异与对比度。

用途：品牌黄令牌由品牌方定稿为 #FFD400（2026-10-15）。这个脚本把
【现用值 / 账号历史实测均值 / 上一版曾用值】三者的差异与后果算清楚，
供复核；**它不改任何令牌**。

  · 现用令牌          #FFD400 —— 品牌方定稿值
  · 账号实测黄系均值  #E9D21A —— 47 条封面量出来的（仅为参考，非现用值）
  · 上一版曾用值      #E8D91B —— 2026-10-14 短暂使用，已被取代

现用值比账号历史用色更饱和更亮（S/V 都是 1.000）。这是刻意的：满黄形态要更强冲击力。
墨蓝 #0B1C36 在三种黄上对比度分别是 11.89 / 11.10 / 11.65:1，都远超 4.5:1 门槛。

用法
  python scripts/compare_brand_yellow.py            # 只出数字
  python scripts/compare_brand_yellow.py --render   # 另出 assets/brand-yellow-comparison.jpg

渲染需要 node + puppeteer-core；用 ZIEN_NODE_MODULES 指向已安装的 node_modules。
"""
import argparse
import colorsys
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "assets" / "poster-template.html"
OUT_JPG = ROOT / "assets" / "brand-yellow-comparison.jpg"

CANDIDATES = [
    ("现用令牌", "#FFD400", "品牌方 2026-10-15 定稿"),
    ("账号实测黄系均值", "#E9D21A", "47 条封面量出来的均值（仅参考）"),
    ("2026-10-14 曾用值", "#E8D91B", "已被 #FFD400 取代"),
]
TEXTS = [("墨蓝 #0B1C36", "#0B1C36"), ("正文墨 #14283B", "#14283B"),
         ("墨蓝深端 #061225", "#061225"), ("白 #FFFFFF", "#FFFFFF")]


def hx(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def srgb_to_lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rel_luma(rgb):
    r, g, b = (srgb_to_lin(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    l1, l2 = rel_luma(a), rel_luma(b)
    if l1 < l2:
        l1, l2 = l2, l1
    return (l1 + 0.05) / (l2 + 0.05)


def numbers():
    print("一、候选色本身的色相 / 饱和度 / 明度")
    for name, h, _ in CANDIDATES:
        hh, ss, vv = colorsys.rgb_to_hsv(*(v / 255 for v in hx(h)))
        print(f"   {name:22s} {h}   H={hh*360:6.1f}°  S={ss:.3f}  V={vv:.3f}")

    print("\n二、两两差异（欧氏距离越大越看得出来）")
    for i in range(len(CANDIDATES)):
        for j in range(i + 1, len(CANDIDATES)):
            a, b = hx(CANDIDATES[i][1]), hx(CANDIDATES[j][1])
            d = sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5
            print(f"   {CANDIDATES[i][1]} vs {CANDIDATES[j][1]} : "
                  f"距离 {d:6.1f}   通道差 {tuple(x-y for x, y in zip(a, b))}")

    print("\n三、黄底上的文字对比度（WCAG：正文 ≥4.5、大字 ≥3.0）")
    print(f"   {'文字色':18s}" + "".join(f"{c[1]:>12s}" for c in CANDIDATES))
    for tname, th in TEXTS:
        row = f"   {tname:18s}"
        for _, yh, _ in CANDIDATES:
            row += f"{contrast(hx(th), hx(yh)):11.2f}:"
        print(row)
    print("\n   注：白色在黄底上三种都不达标（1.4–1.5:1），满黄形态本来就必须用墨蓝字。")


def render():
    if not TEMPLATE.exists():
        sys.exit(f"missing {TEMPLATE}")
    tpl = TEMPLATE.read_text(encoding="utf-8")
    node_modules = os.environ.get("ZIEN_NODE_MODULES", "")
    env = dict(os.environ, ZIEN_NODE_MODULES=node_modules)
    # 不写死被替换的值——否则令牌一改这个脚本就静默失效（它曾经写成 #FFD400）
    decl = re.compile(r"--yellow:\s*#[0-9A-Fa-f]{6}")
    if not decl.search(tpl):
        sys.exit("模板里找不到 --yellow 声明，无法比对")
    shots = []
    for name, yellow, note in CANDIDATES:
        html = decl.sub(f"--yellow:{yellow}", tpl, count=1)
        html = html.replace('<div class="poster">', '<div class="poster alert">')
        hp = ROOT / f"_yellow-{yellow.lstrip('#')}.html"
        pp = ROOT / f"_yellow-{yellow.lstrip('#')}.png"
        hp.write_text(html, encoding="utf-8")
        r = subprocess.run(["node", str(ROOT / "scripts" / "render_poster.js"),
                            f"--html={hp.name}", f"--out={pp.name}",
                            "--w=1080", "--h=1920", "--scale=1"],
                           cwd=str(ROOT), env=env, capture_output=True, text=True)
        if pp.exists():
            shots.append((name, note, pp))
        else:
            print(f"  渲染失败 {yellow}: {r.stderr[-200:]}", file=sys.stderr)
    for p in ROOT.glob("_yellow-*.html"):
        p.unlink(missing_ok=True)

    if not shots:
        print("没有渲出任何图，跳过对照图")
        return
    from PIL import Image, ImageDraw
    tw, th, pad = 340, 604, 118
    sheet = Image.new("RGB", (len(shots) * tw + 16, th + pad + 16), (22, 22, 24))
    dr = ImageDraw.Draw(sheet)
    dr.text((14, 12), "品牌黄取值对照 — 满黄形态（.poster.alert）", fill=(240, 240, 240))
    dr.text((14, 34), "同一份内容，只改 --yellow 一个变量", fill=(150, 200, 255))
    for i, (name, note, pp) in enumerate(shots):
        im = Image.open(pp).convert("RGB")
        rgb = im.getpixel((540, 40))
        x = 14 + i * 300
        dr.rectangle([x, 58, x + 280, 86], fill=rgb)
        dr.text((x, 90), f"{name}  #%02X%02X%02X" % rgb, fill=(235, 235, 235))
        t = im.copy()
        t.thumbnail((tw - 16, th - 16), Image.LANCZOS)
        px, py = i * tw + 10, pad + 8
        sheet.paste(t, (px, py))
        dr.text((px, py + t.size[1] + 4), note, fill=(180, 180, 180))
    sheet.save(OUT_JPG, quality=90, optimize=True)
    print(f"\n对照图已写入 {OUT_JPG.relative_to(ROOT)}  ({sheet.size[0]}x{sheet.size[1]})")
    for _, _, p in shots:
        p.unlink(missing_ok=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--render", action="store_true", help="同时渲染对照图")
    args = ap.parse_args()
    numbers()
    if args.render:
        render()
