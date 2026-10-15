#!/usr/bin/env python3
"""品牌色审计：找出所有绕过令牌、直接写死的品牌色值。

为什么需要它
------------
品牌黄在这套技能里出现在三个模板 / 脚本中，每个都有自己的 `:root` 令牌块：

  assets/poster-template.html           静态图骨架
  assets/cover-template.html            社媒封面
  assets/video-template/scripts/build_scenes.py   视频（CSS 嵌在 Python 字符串里）

只改其中一个，另外两个会静默保持旧值——2026-10-14 审计发现视频模板里还有两处
直接写死 `#FFD400`（`.cap .pill b` 与 `#wipeB`），以及一处写死的 `#0B1C36`（`#wipeA`）。
这类值不随令牌走，正是"改一个地方漏三个地方"的根源。

规则
----
品牌色**只允许出现在 `--token:值` 的声明行上**。其余任何位置出现品牌色字面量都算违规，
应当改成 `var(--token)`。

用法
  python scripts/check_brand_tokens.py            # 报告
  python scripts/check_brand_tokens.py --strict   # 有违规时退出码 1（可挂进交付前检查）
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 品牌色 → 应该使用的令牌名
BRAND = {
    "#0B1C36": "--base（原 --navy）",
    "#061225": "--base-deep（原 --navy-deep）",
    "#16305A": "--base-2（原 --navy-2）",
    "#FFD400": "--yellow",
    "#FFD400": "--yellow",
    "#E9D21A": "--yellow",
    "#3B72CE": "--accent-2",
    "#F8F8F8": "--paper",
}
BRAND_HEXES = "|".join(h.lstrip("#") for h in BRAND)

# 允许写死的位置：
#   1. `--token:#HEX` 令牌声明行
#   2. 纯文档（.md）——文档里必须能写出色值
DECL = re.compile(r"--[a-z0-9-]+\s*:\s*#(?:" + BRAND_HEXES + r")\b", re.I)
SCAN_EXT = {".html", ".js", ".ps1", ".py"}

# 有意保留字面量的文件：它的职责就是"持有并比较几个候选黄"，不能换成令牌
ALLOWLIST = {
    "scripts/compare_brand_yellow.py",
}
# 注释行不算违规——文档与注释里必须能写出色值
COMMENT = re.compile(r"^\s*(/\*|\*|//|#|<!--)")


def scan():
    hits = []
    for p in sorted(ROOT.rglob("*")):
        if p.suffix.lower() not in SCAN_EXT or not p.is_file():
            continue
        rel = p.relative_to(ROOT).as_posix()
        if any(s in rel for s in ("assets/stock/", "assets/inspiration/",
                                  "node_modules/", "__pycache__/")):
            continue
        if p.name == "check_brand_tokens.py" or rel in ALLOWLIST:
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        in_block_comment = False
        for n, line in enumerate(text.splitlines(), 1):
            stripped = line.strip()
            # 跟踪 /* ... */ 块注释（CSS / JS），块内一律放过
            if in_block_comment:
                if "*/" in line:
                    in_block_comment = False
                continue
            if "/*" in line and "*/" not in line.split("/*", 1)[1]:
                in_block_comment = True
                line = line.split("/*")[0]
            if DECL.search(line) or COMMENT.match(stripped):
                continue                      # 令牌声明行 / 注释行，合法
            code = line.split("/*")[0].split("//")[0]
            for m in re.finditer(r"#(" + BRAND_HEXES + r")\b", code, re.I):
                hits.append((rel, n, "#" + m.group(1).upper(), stripped))
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()

    hits = scan()
    if not hits:
        print("✓ 没有绕过令牌的品牌色字面量；所有品牌色都走 var(--token)")
        return 0

    print(f"发现 {len(hits)} 处绕过令牌的品牌色字面量：\n")
    by_file = {}
    for rel, n, hexv, line in hits:
        by_file.setdefault(rel, []).append((n, hexv, line))
    for rel, items in sorted(by_file.items()):
        print(f"  {rel}  ({len(items)} 处)")
        for n, hexv, line in items:
            token = BRAND.get(hexv, "?")
            print(f"    L{n:<5} {hexv}  → 应改用 {token}")
            print(f"           {line[:104]}")
        print()
    print("改法：把这些字面量换成 var(--token)，这样换品牌黄 / 换底色族时只动令牌一处。")
    print("一次性替换示例（PowerShell，先看再跑）：")
    print('  (Get-Content <file> -Raw) -replace "#FFD400","var(--yellow)" | Set-Content <file>')
    return 1 if args.strict else 0


if __name__ == "__main__":
    sys.exit(main())
