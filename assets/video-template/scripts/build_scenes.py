# -*- coding: utf-8 -*-
"""按 schedule.json 生成 index.html（竖屏 1080x1920）、index-16x9.html（横屏 1920x1080）
以及 compositions/ 下的场景子合成与字幕轨。"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import content as content_data  # noqa: E402

CHAPTERS = content_data.CHAPTERS
# 服务线与联系方式统一在 content.py 里维护，避免不同项目串号
# 品牌线索只有顶部那一枚完整 logo：画面里不出现公司名称文字（见 references/layouts.md 第六节）
PHONE = getattr(content_data, "PHONE", "")
RAIL = getattr(content_data, "RAIL", "公司注册 · 年度维护 · 做账审计 · 跨境架构")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMP_V = os.path.join(ROOT, "compositions")
COMP_H = os.path.join(ROOT, "compositions-16x9")
SCHEDULE = json.load(open(os.path.join(ROOT, "assets", "audio", "schedule.json"), encoding="utf-8"))

TOTAL = SCHEDULE["total"]
LEAD = 0.30          # 场景比第一章第一句提前多少秒切换
WIPE = 0.22

BOUNDARY = [0.0] + [round(SCHEDULE["chapters"][i]["start"] - LEAD, 3) for i in range(1, len(CHAPTERS))]
SCENES = []
for i, ch in enumerate(CHAPTERS):
    start = BOUNDARY[i]
    end = BOUNDARY[i + 1] if i + 1 < len(BOUNDARY) else TOTAL
    lines = [ln for ln in SCHEDULE["lines"] if ln["chapter"] == ch["id"]]
    SCENES.append(dict(ch=ch, start=start, end=round(end, 3), dur=round(end - start, 3), lines=lines))


def esc(t):
    return html.escape(t, quote=False)


NUM_RE = re.compile(r"([0-9A-Za-z][0-9A-Za-z$€.,/+\-]*)")


def mark(t):
    """把字幕里的数字与英文串标成强调色。"""
    return NUM_RE.sub(lambda m: "<b>%s</b>" % m.group(1), esc(t))


def fx(v):
    return ("%.3f" % v).rstrip("0").rstrip(".")


# ============================================================ 基础 CSS

TOKENS = """
    :root{
      --navy:#0B1C36; --navy-deep:#061225; --navy-2:#16305A;
      --yellow:#FFD400; --paper:#F8F8F8; --card:#FFFFFF;
      --yellow-hot:#FFD400;   /* 预留的高冲击变体槽位，当前与 --yellow 同值 */
      --ink:#14283B; --ink-soft:#5A6B7C; --muted:#8B98A6;
      --green:#12B981; --red:#E4483B;
      --hair:rgba(11,28,54,.12); --hair-w:rgba(255,255,255,.16);
      /* 底色基调解禁（2026-10-14）：与静态图模板同一套变量。
         默认值即墨蓝，换底色族时在根元素补 --base / --base-2 / --base-deep 三个值即可
         （取值见 references/pairing-library.md 的配对里较暗的一色）。 */
      --base:var(--navy); --base-2:var(--navy-2); --base-deep:var(--navy-deep);
      --accent-2:#3B72CE;
      --num:"Bahnschrift",sans-serif;
    }
"""

FONT_FACE = """
    @font-face{font-family:"HarmonyOS Sans SC";font-style:normal;font-weight:400;
      src:local("HarmonyOS Sans SC Regular"),local("HarmonyOS Sans SC");}
    @font-face{font-family:"HarmonyOS Sans SC";font-style:normal;font-weight:700;
      src:local("HarmonyOS Sans SC Bold"),local("HarmonyOS Sans SC");}
    @font-face{font-family:"Bahnschrift";font-style:normal;font-weight:400;src:local("Bahnschrift");}
"""

BASE = """
    #root{position:absolute;inset:0;}
    .sc{position:absolute;inset:0;overflow:hidden;background:var(--paper);
        font-family:"HarmonyOS Sans SC",sans-serif;
        -webkit-font-smoothing:antialiased;color:var(--navy);}
    .sc.dark{background:var(--navy);color:#fff;}
    .sc.gold{background:var(--yellow);}
    .sc .dotgrid{position:absolute;inset:0;pointer-events:none;opacity:.5;
        background-image:radial-gradient(rgba(11,28,54,.16) 1.4px,rgba(11,28,54,0) 1.5px);
        background-size:34px 34px;}
    .sc.dark .dotgrid{background-image:radial-gradient(rgba(255,255,255,.16) 1.4px,rgba(255,255,255,0) 1.5px);}
    .sc .glow{position:absolute;width:900px;height:700px;right:-240px;top:-200px;pointer-events:none;
        background:radial-gradient(closest-side,rgba(255,212,0,.16),rgba(255,212,0,0));}
    .sc .wrap{position:absolute;inset:0;display:flex;flex-direction:column;padding:64px;}

    /* 顶部行：只放章节药丸。完整 logo 由根层 #brandbar 常驻，
       压在转场遮罩之上，保证每一帧都在（含转场那一帧） */
    .sc .hdr{flex:0 0 auto;height:84px;display:flex;align-items:center;gap:18px;}
    .sc .chap{margin-left:auto;display:flex;align-items:center;gap:12px;border:1px solid var(--hair);
        border-radius:999px;padding:11px 22px;background:rgba(255,255,255,.7);}
    .sc .chap i{width:10px;height:10px;border-radius:50%;background:var(--yellow);}
    .sc .chap b{font-family:var(--num);font-size:19px;font-weight:700;letter-spacing:1.6px;color:var(--navy);}
    .sc.dark .chap{border-color:var(--hair-w);background:rgba(255,255,255,.06);}
    .sc.dark .chap b{color:rgba(255,255,255,.84);}
    .sc.gold .chap{border-color:rgba(11,28,54,.2);background:rgba(255,255,255,.42);}

    /* 内容区 */
    .sc .body{flex:1 1 auto;min-height:0;padding-top:36px;display:flex;flex-direction:column;
        justify-content:center;}
    .sc .capzone{flex:0 0 auto;height:214px;}
    .sc .tag{display:flex;align-items:center;gap:14px;font-size:24px;font-weight:700;letter-spacing:3px;color:var(--navy);}
    .sc .tag .sq{width:16px;height:16px;background:var(--navy);transform:rotate(45deg);}
    .sc .tag .en{font-family:var(--num);font-size:16px;font-weight:600;letter-spacing:2.6px;color:var(--ink-soft);}
    .sc.dark .tag{color:var(--yellow);}
    .sc.dark .tag .sq{background:var(--yellow);}
    .sc.dark .tag .en{color:rgba(255,255,255,.62);}
    .sc.gold .tag .en{color:#3E4C59;}
    .sc h2{margin-top:26px;font-size:100px;line-height:1.16;font-weight:700;letter-spacing:2px;color:var(--navy);}
    .sc.dark h2{color:#fff;}
    .sc h2 .y{color:var(--navy);background:var(--yellow);border-radius:12px;padding:2px 16px 8px;}
    .sc.gold h2 .y{background:none;border-radius:0;padding:0 2px 8px;border-bottom:10px solid var(--navy);}
    .sc h2 .ln{display:block;}
    .sc .lead{margin-top:22px;font-size:30px;line-height:1.6;color:var(--ink-soft);max-width:900px;}
    .sc.dark .lead{color:rgba(255,255,255,.76);}
    .sc.gold .lead{color:rgba(11,28,54,.8);}

    /* 页脚与进度 */
    .sc .rail{margin-top:auto;flex:0 0 auto;height:76px;display:flex;align-items:center;justify-content:space-between;
        border-top:1px solid var(--hair);font-size:22px;font-weight:600;letter-spacing:1.4px;color:rgba(11,28,54,.8);}
    .sc.dark .rail{border-top-color:var(--hair-w);color:rgba(255,255,255,.78);}
    .sc.gold .rail{border-top-color:rgba(11,28,54,.2);color:rgba(11,28,54,.84);}
    .sc .rail .ph{font-family:var(--num);font-size:26px;font-weight:700;color:var(--navy);}
    .sc.dark .rail .ph{color:#fff;}
    .sc .prog{flex:0 0 auto;height:6px;margin:0 -64px;background:rgba(11,28,54,.1);overflow:hidden;}
    .sc.dark .prog{background:rgba(255,255,255,.14);}
    .sc.gold .prog{background:rgba(11,28,54,.16);}
    .sc .prog i{display:block;height:100%;width:100%;transform-origin:0 50%;background:var(--yellow);}
    .sc.gold .prog i{background:var(--navy);}

    /* 卡片 */
    .sc .card{background:var(--card);border-radius:28px;box-shadow:0 6px 24px rgba(11,28,54,.07);}
    .sc.dark .card{background:var(--navy-2);box-shadow:none;}

    /* ---------- 横屏 ---------- */
    @media (min-aspect-ratio: 1/1){
      .sc .wrap{padding:56px 72px;}
      .sc .hdr{height:74px;}
      .sc .body{padding-top:30px;}
      .sc h2{font-size:104px;}
      .sc .capzone{height:128px;}
      .sc .rail{height:64px;font-size:20px;}
      .sc .prog{margin:0 -72px;}
    }
"""


# ============================================================ 各场景类型

def scene_hero(s):
    ch = s["ch"]
    titles = "".join('<span class="ln">%s</span>' % esc(t) for t in ch["title"])
    chips = "".join("<span>%s</span>" % esc(c) for c in ch["chips"])
    phr = ch.get("phr", "")
    phr_html = ('<div class="phr" data-beat="1">%s</div>' % esc(phr)) if phr else ""
    badge_main, badge_sub = ch.get("badge", ("US", "50 STATES"))
    body = """
      <div class="body">
        <div class="hcard">
          <div class="hgrid"></div>
          <div class="hleft">
            <div class="eyebrow" data-beat="0"><span class="dm"></span><span>%s</span><span class="en">%s</span></div>
            <h1 data-beat="0">%s</h1>
            <div class="en2" data-beat="1">%s</div>
            %s
          </div>
          <div class="hright">
            <div class="usbadge" data-beat="2"><b>%s</b><span>%s</span></div>
          </div>
        </div>
        <div class="chips" data-beat="2">%s</div>
      </div>
""" % (esc(ch["kicker"]), esc(ch["en"]), titles, esc(ch["sub"]), phr_html,
       esc(badge_main), esc(badge_sub), chips)
    css = """
    .t-hero .hcard{position:relative;flex:0 0 auto;border-radius:40px;padding:64px 50px;overflow:hidden;
      background:linear-gradient(158deg,#12395c 0%,var(--navy) 52%,var(--navy-deep) 100%);}
    .t-hero .hgrid{position:absolute;inset:0;
      background-image:linear-gradient(rgba(255,255,255,.05) 1px,rgba(255,255,255,0) 1px),
        linear-gradient(90deg,rgba(255,255,255,.05) 1px,rgba(255,255,255,0) 1px);
      background-size:62px 62px;}
    .t-hero .hleft{position:relative;height:100%;display:flex;flex-direction:column;}
    .t-hero .eyebrow{display:flex;align-items:center;gap:16px;}
    .t-hero .eyebrow .dm{width:14px;height:14px;background:var(--yellow);transform:rotate(45deg);}
    .t-hero .eyebrow span{font-size:26px;font-weight:700;letter-spacing:5px;color:var(--yellow);}
    .t-hero .eyebrow .en{margin-left:auto;font-family:var(--num);font-size:16px;font-weight:600;
      letter-spacing:2.6px;color:rgba(255,255,255,.62);}
    .t-hero h1{margin-top:34px;font-size:104px;line-height:1.14;font-weight:700;letter-spacing:4px;color:#fff;}
    .t-hero h1 .ln{display:block;}
    .t-hero .en2{margin-top:26px;font-family:var(--num);font-size:20px;font-weight:600;letter-spacing:3px;
      color:rgba(255,255,255,.66);}
    .t-hero .phr{margin-top:20px;font-size:26px;line-height:1.5;color:rgba(255,255,255,.8);}
    .t-hero .hright{position:absolute;right:44px;bottom:44px;}
    .t-hero .usbadge{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;
      width:180px;height:180px;border-radius:36px;background:var(--yellow);color:var(--navy);}
    .t-hero .usbadge b{font-family:var(--num);font-size:76px;font-weight:700;line-height:1;}
    .t-hero .usbadge span{font-family:var(--num);font-size:15px;font-weight:700;letter-spacing:1.6px;}
    .t-hero .chips{margin-top:24px;display:flex;gap:16px;flex-wrap:wrap;}
    /* hero 永远是深底，标签用浅色描边 + 白字，否则深蓝压深蓝等于隐形 */
    .t-hero .chips span{border:2px solid rgba(255,255,255,.42);border-radius:999px;padding:16px 30px;font-size:26px;
      font-weight:700;letter-spacing:1.4px;color:#fff;}
    @media (min-aspect-ratio: 1/1){
      .t-hero .hcard{padding:48px 54px;display:grid;grid-template-columns:1fr 300px;gap:40px;align-items:center;}
      .t-hero .hleft{height:auto;}
      .t-hero h1{font-size:104px;margin-top:26px;}
      .t-hero .hright{position:static;display:flex;justify-content:center;}
      .t-hero .usbadge{width:250px;height:250px;border-radius:44px;}
      .t-hero .usbadge b{font-size:104px;}
      .t-hero .chips{margin-top:20px;}
    }
"""
    return body, css, ""


def scene_reasons(s):
    ch = s["ch"]
    cards = []
    for i, it in enumerate(ch["items"]):
        cards.append(
            '<div class="rcard" data-beat="%d"><b>%s</b><div class="rt"><h3>%s</h3><p>%s</p></div></div>'
            % (i + 1, esc(it["no"]), esc(it["title"]), esc(it["desc"])))
    body = """
      <div class="body">
        <div class="tag" data-beat="0"><span class="sq"></span><span>%s</span><span class="en">%s</span></div>
        <h2 data-beat="0"><span class="ln">%s</span></h2>
        <div class="rcards">%s</div>
      </div>
""" % (esc(ch["kicker"]), esc(ch["en"]),
       "".join(esc(t) for t in ch["title"]), "".join(cards))
    css = """
    .t-reasons .rcards{margin-top:46px;display:flex;flex-direction:column;gap:20px;}
    .t-reasons .rcard{display:flex;align-items:center;gap:30px;background:var(--card);border-radius:28px;
      padding:34px 38px;box-shadow:0 6px 24px rgba(11,28,54,.07);}
    .t-reasons .rcard b{flex:0 0 auto;width:86px;height:86px;border-radius:26px;background:var(--navy);
      color:var(--yellow);font-family:var(--num);font-size:36px;font-weight:700;
      display:flex;align-items:center;justify-content:center;}
    .t-reasons .rcard h3{font-size:36px;font-weight:700;letter-spacing:1.4px;color:var(--navy);}
    .t-reasons .rcard p{margin-top:10px;font-size:26px;line-height:1.5;color:var(--ink-soft);}
    @media (min-aspect-ratio: 1/1){
      .t-reasons h2{font-size:88px;}
      .t-reasons .rcards{margin-top:38px;flex-direction:row;gap:26px;}
      .t-reasons .rcard{flex:1 1 0;flex-direction:column;align-items:flex-start;gap:24px;padding:34px 32px;}
      .t-reasons .rcard h3{font-size:34px;}
      .t-reasons .rcard p{font-size:24px;}
    }
"""
    return body, css, ""


def scene_compare(s):
    ch = s["ch"]

    def panel(side, beat):
        pts = "".join("<li>%s</li>" % esc(p) for p in side["points"])
        return ('<div class="cpanel%s" data-beat="%d"><div class="ch"><b>%s</b><span>%s</span></div>'
                '<ul>%s</ul></div>'
                % (" hot" if side["label"].startswith("C") else "", beat,
                   esc(side["label"]), esc(side["sub"]), pts))

    body = """
      <div class="body">
        <div class="tag" data-beat="0"><span class="sq"></span><span>%s</span><span class="en">%s</span></div>
        <h2 data-beat="0"><span class="ln">%s</span><span class="ln">%s</span></h2>
        <div class="cgrid">
          %s
          %s
        </div>
        <div class="cnote" data-beat="4">%s</div>
      </div>
""" % (esc(ch["kicker"]), esc(ch["en"]), esc(ch["title"][0]), esc(ch["title"][1]),
       panel(ch["left"], 2), panel(ch["right"], 3), esc(ch["note"]))
    css = """
    .t-compare .cgrid{margin-top:40px;display:grid;grid-template-columns:1fr 1fr;gap:22px;}
    .t-compare .cpanel{background:var(--card);border-radius:28px;padding:34px 30px;box-shadow:0 6px 24px rgba(11,28,54,.07);}
    .t-compare .cpanel.hot{background:var(--navy);}
    .t-compare .cpanel .ch b{display:block;font-family:var(--num);font-size:52px;font-weight:700;color:var(--navy);letter-spacing:1px;}
    .t-compare .cpanel .ch span{display:block;margin-top:10px;font-size:23px;font-weight:600;color:var(--ink-soft);letter-spacing:.6px;}
    .t-compare .cpanel ul{margin-top:26px;list-style:none;display:flex;flex-direction:column;gap:16px;}
    .t-compare .cpanel li{position:relative;padding-left:30px;font-size:27px;line-height:1.45;color:var(--ink);}
    .t-compare .cpanel li::before{content:"";position:absolute;left:0;top:14px;width:12px;height:12px;
      background:var(--yellow);transform:rotate(45deg);}
    .t-compare .cpanel.hot .ch b{color:var(--yellow);}
    .t-compare .cpanel.hot .ch span{color:rgba(255,255,255,.68);}
    .t-compare .cpanel.hot li{color:rgba(255,255,255,.9);}
    .t-compare .cnote{margin-top:34px;background:var(--yellow);color:var(--navy);border-radius:22px;
      padding:24px 30px;font-size:28px;font-weight:700;letter-spacing:1.2px;}
    @media (min-aspect-ratio: 1/1){
      .t-compare h2{font-size:80px;}
      .t-compare .cgrid{margin-top:30px;gap:34px;}
      .t-compare .cpanel{padding:32px 34px;}
      .t-compare .cnote{margin-top:26px;}
    }
"""
    return body, css, ""


def scene_states(s):
    ch = s["ch"]
    cells = "".join('<i class="gc"></i>' for _ in range(50))
    body = """
      <div class="body">
        <div class="tag" data-beat="0"><span class="sq"></span><span>%s</span><span class="en">%s</span></div>
        <h2 data-beat="0"><span class="ln">%s</span><span class="ln">%s</span></h2>
        <div class="sgrid-wrap">
          <div class="sbig" data-beat="1">
            <b>%s</b><span>%s</span>
            <em>%s</em>
          </div>
          <div class="sgrid" data-beat="1">%s</div>
        </div>
        <div class="snote" data-beat="2">%s</div>
      </div>
""" % (esc(ch["kicker"]), esc(ch["en"]), esc(ch["title"][0]), esc(ch["title"][1]),
       esc(ch["big"]), esc(ch["bigunit"]), esc(ch["caption"]), cells, esc(ch["note"]))
    css = """
    .t-states .sgrid-wrap{margin-top:44px;display:flex;flex-direction:column;gap:34px;}
    .t-states .sbig{display:flex;align-items:baseline;gap:20px;flex-wrap:wrap;}
    .t-states .sbig b{font-family:var(--num);font-size:210px;font-weight:700;line-height:.9;color:var(--navy);}
    .t-states .sbig span{font-size:44px;font-weight:700;color:var(--navy);letter-spacing:2px;}
    .t-states .sbig em{font-style:normal;margin-left:auto;font-size:26px;font-weight:700;color:var(--navy);
      background:var(--yellow);border-radius:16px;padding:14px 24px;}
    .t-states .sgrid{display:grid;grid-template-columns:repeat(10,1fr);gap:12px;}
    .t-states .gc{display:block;height:52px;border-radius:10px;background:rgba(11,28,54,.12);}
    .t-states .snote{margin-top:32px;font-size:28px;line-height:1.5;color:var(--ink-soft);}
    @media (min-aspect-ratio: 1/1){
      .t-states .body{display:grid;grid-template-columns:1fr 1fr;gap:56px;align-content:start;}
      .t-states .tag,.t-states h2{grid-column:1;}
      .t-states .sgrid-wrap{grid-column:2;grid-row:1 / span 2;margin-top:8px;justify-content:center;}
      .t-states .sbig b{font-size:190px;}
      .t-states .sbig em{margin-left:0;}
      .t-states .snote{grid-column:1;margin-top:26px;}
      .t-states .gc{height:40px;}
    }
"""
    extras = """
    var cells = document.querySelectorAll('[data-comp="%s"] .gc');
    tl.set(cells, {scale:.4, opacity:0, backgroundColor:"rgba(11,28,54,.12)"}, 0);
    tl.to(cells, {scale:1, opacity:1, duration:.34, ease:"back.out(2)",
      stagger:{each:.014, from:"start"}}, %.2f);
    tl.to(cells, {backgroundColor:"rgba(255,212,0,1)", duration:.5, ease:"power2.out",
      stagger:{each:.014, from:"start"}}, %.2f);
""" % (s["ch"]["id"], s["lines"][1]["start"] - s["start"], s["lines"][1]["start"] - s["start"] + .12)
    return body, css, extras


def scene_materials(s):
    ch = s["ch"]
    rows = "".join(
        '<div class="mrow" data-beat="%d"><span class="mi">%s</span><div><b>%s</b><p>%s</p></div></div>'
        % (min(2 + i, 5), esc(it["k"][:1]), esc(it["k"]), esc(it["v"]))
        for i, it in enumerate(ch["items"]))
    body = """
      <div class="body">
        <div class="tag" data-beat="0"><span class="sq"></span><span>%s</span><span class="en">%s</span></div>
        <h2 data-beat="0"><span class="ln">%s</span><span class="ln">%s</span></h2>
        <div class="mstat" data-beat="1">
          <b>%s</b><span>%s</span><em>%s</em>
        </div>
        <div class="mrows">%s</div>
        <div class="mfoot" data-beat="4">%s</div>
      </div>
""" % (esc(ch["kicker"]), esc(ch["en"]), esc(ch["title"][0]), esc(ch["title"][1]),
       esc(ch["stat"]["value"]), esc(ch["stat"]["unit"]), esc(ch["stat"]["label"]),
       rows, esc(ch["foot"]))
    css = """
    .t-materials .mstat{margin-top:34px;display:flex;align-items:baseline;gap:18px;background:var(--navy);
      border-radius:28px;padding:30px 36px;color:#fff;}
    .t-materials .mstat b{font-family:var(--num);font-size:84px;font-weight:700;line-height:1;color:var(--yellow);}
    .t-materials .mstat span{font-size:32px;font-weight:700;letter-spacing:1.4px;}
    .t-materials .mstat em{font-style:normal;margin-left:auto;font-size:23px;font-weight:600;letter-spacing:2px;
      color:rgba(255,255,255,.7);}
    .t-materials .mrows{margin-top:26px;display:flex;flex-direction:column;gap:16px;}
    .t-materials .mrow{display:flex;align-items:center;gap:26px;background:var(--card);border-radius:24px;
      padding:26px 32px;box-shadow:0 6px 20px rgba(11,28,54,.06);}
    .t-materials .mi{flex:0 0 auto;width:64px;height:64px;border-radius:20px;background:rgba(11,28,54,.07);
      color:var(--navy);font-size:28px;font-weight:700;display:flex;align-items:center;justify-content:center;}
    .t-materials .mrow b{font-size:30px;font-weight:700;color:var(--navy);letter-spacing:1.2px;}
    .t-materials .mrow p{margin-top:6px;font-size:25px;color:var(--ink-soft);}
    .t-materials .mfoot{margin-top:30px;font-size:26px;font-weight:700;letter-spacing:1.4px;color:var(--navy);
      border-top:1px solid var(--hair);padding-top:24px;}
    @media (min-aspect-ratio: 1/1){
      .t-materials h2{font-size:78px;}
      .t-materials .mstat{margin-top:24px;padding:24px 32px;}
      .t-materials .mstat b{font-size:70px;}
      .t-materials .mstat span{font-size:28px;}
      .t-materials .mrows{flex-direction:row;gap:22px;margin-top:22px;}
      .t-materials .mrow{flex:1 1 0;flex-direction:column;align-items:flex-start;gap:18px;padding:26px;}
      .t-materials .mrow p{font-size:23px;}
      .t-materials .mfoot{margin-top:24px;padding-top:20px;}
    }
"""
    return body, css, ""


def scene_bank(s):
    ch = s["ch"]
    rows = "".join(
        '<div class="brow" data-beat="%d"><span class="bk">%s</span><span class="bv">%s</span></div>'
        % (2 + i, esc(r["k"]), esc(r["v"])) for i, r in enumerate(ch["rows"]))
    body = """
      <div class="body">
        <div class="tag" data-beat="0"><span class="sq"></span><span>%s</span><span class="en">%s</span></div>
        <h2 data-beat="0"><span class="ln">%s</span><span class="ln">%s</span></h2>
        <div class="bwarn" data-beat="1">%s</div>
        <div class="brows">%s</div>
      </div>
""" % (esc(ch["kicker"]), esc(ch["en"]), esc(ch["title"][0]), esc(ch["title"][1]),
       esc(ch["warn"]), rows)
    css = """
    .t-bank .bwarn{margin-top:32px;display:inline-block;background:rgba(228,72,59,.1);color:#A32F27;
      border-radius:20px;padding:20px 28px;font-size:28px;font-weight:700;letter-spacing:1.2px;}
    .t-bank .brows{margin-top:30px;display:flex;flex-direction:column;gap:18px;}
    .t-bank .brow{display:flex;align-items:center;gap:26px;background:var(--card);border-radius:26px;
      padding:32px 34px;box-shadow:0 6px 22px rgba(11,28,54,.07);}
    .t-bank .brow .bk{flex:0 0 220px;font-size:28px;font-weight:700;color:var(--navy);letter-spacing:1.2px;}
    .t-bank .brow .bv{font-size:27px;color:var(--ink-soft);}
    @media (min-aspect-ratio: 1/1){
      .t-bank .body{display:grid;grid-template-columns:520px 1fr;gap:60px;align-content:start;}
      .t-bank h2{font-size:80px;}
      .t-bank .bwarn{grid-column:1;margin-top:26px;justify-self:start;}
      .t-bank .brows{grid-column:2;grid-row:1 / span 3;margin-top:12px;}
      .t-bank .brow{padding:28px 32px;}
    }
"""
    return body, css, ""


def scene_ein(s):
    ch = s["ch"]
    chips = "".join('<span data-beat="2">%s</span>' % esc(c) for c in ch["chips"])
    body = """
      <div class="body">
        <div class="tag" data-beat="0"><span class="sq"></span><span>%s</span><span class="en">%s</span></div>
        <h2 data-beat="0"><span class="ln">%s</span><span class="ln">%s</span></h2>
        <div class="ebadge" data-beat="1">
          <b>%s</b>
          <div><span>%s</span><em>报税 · 开户 · 合规 都要用到</em></div>
        </div>
        <div class="echips">%s</div>
        <div class="enote" data-beat="3">%s</div>
      </div>
""" % (esc(ch["kicker"]), esc(ch["en"]), esc(ch["title"][0]), esc(ch["title"][1]),
       esc(ch["big"]), esc(ch["bigsub"]), chips, esc(ch["note"]))
    css = """
    .t-ein .ebadge{margin-top:36px;display:flex;align-items:center;gap:34px;background:var(--navy);
      border-radius:32px;padding:34px 40px;color:#fff;}
    .t-ein .ebadge b{font-family:var(--num);font-size:110px;font-weight:700;line-height:1;color:var(--yellow);
      letter-spacing:2px;}
    .t-ein .ebadge span{display:block;font-size:30px;font-weight:700;letter-spacing:1.4px;}
    .t-ein .ebadge em{display:block;margin-top:12px;font-style:normal;font-size:24px;color:rgba(255,255,255,.7);}
    .t-ein .echips{margin-top:28px;display:flex;flex-wrap:wrap;gap:16px;}
    .t-ein .echips span{border:2px solid var(--navy);border-radius:999px;padding:16px 30px;font-size:26px;
      font-weight:700;color:var(--navy);letter-spacing:1.2px;}
    .t-ein .enote{margin-top:30px;font-size:27px;line-height:1.5;color:var(--ink-soft);max-width:900px;}
    @media (min-aspect-ratio: 1/1){
      .t-ein .body{display:grid;grid-template-columns:560px 1fr;gap:56px;align-content:start;}
      .t-ein h2{font-size:76px;}
      .t-ein .ebadge{grid-column:1;margin-top:26px;padding:28px 32px;}
      .t-ein .ebadge b{font-size:92px;}
      .t-ein .echips{grid-column:2;grid-row:1 / span 2;margin-top:12px;align-content:flex-start;}
      .t-ein .enote{grid-column:1 / span 2;margin-top:26px;}
    }
"""
    return body, css, ""


def scene_cross(s):
    ch = s["ch"]
    keys = ["US", "HK", "SG", "SZ"]
    places = "".join(
        '<div class="pl" data-beat="%d"><b>%s</b><span>%s</span></div>'
        % (1 if i == 0 else 2, keys[i], esc(p)) for i, p in enumerate(ch["places"]))
    body = """
      <div class="body">
        <div class="tag" data-beat="0"><span class="sq"></span><span>%s</span><span class="en">%s</span></div>
        <h2 data-beat="0"><span class="ln">%s</span><span class="ln">%s</span></h2>
        <div class="cplaces">%s</div>
        <div class="cnote2" data-beat="2">%s</div>
      </div>
""" % (esc(ch["kicker"]), esc(ch["en"]), esc(ch["title"][0]), esc(ch["title"][1]),
       places, esc(ch["note"]))
    css = """
    .t-cross .cplaces{margin-top:46px;display:grid;grid-template-columns:1fr 1fr;gap:20px;}
    .t-cross h2{font-size:88px;}
    .t-cross .pl{background:var(--card);border-radius:28px;padding:32px 30px;box-shadow:0 6px 22px rgba(11,28,54,.07);}
    .t-cross .pl b{display:block;font-family:var(--num);font-size:48px;font-weight:700;color:var(--navy);letter-spacing:1px;}
    .t-cross .pl span{display:block;margin-top:10px;font-size:30px;font-weight:700;color:var(--ink-soft);letter-spacing:1.4px;}
    .t-cross .pl:first-child{background:var(--navy);}
    .t-cross .pl:first-child b{color:var(--yellow);}
    .t-cross .pl:first-child span{color:#fff;}
    .t-cross .cnote2{margin-top:34px;font-size:28px;line-height:1.5;color:var(--ink-soft);}
    @media (min-aspect-ratio: 1/1){
      .t-cross .body{display:grid;grid-template-columns:1fr 1fr;gap:56px;align-content:start;}
      .t-cross h2{font-size:78px;}
      .t-cross .cplaces{grid-column:2;grid-row:1 / span 2;margin-top:8px;grid-template-columns:1fr 1fr;}
      .t-cross .cnote2{grid-column:1;margin-top:28px;}
    }
"""
    return body, css, ""


def scene_cta(s):
    ch = s["ch"]
    steps = "".join(
        '<div class="stp" data-beat="0"><b>%s</b><h3>%s</h3><p>%s</p></div>'
        % (esc(st["no"]), esc(st["t"]), esc(st["d"])) for st in ch["steps"])
    body = """
      <div class="body">
        <div class="tag" data-beat="0"><span class="sq"></span><span>%s</span><span class="en">%s</span></div>
        <h2 data-beat="0"><span class="ln">%s</span></h2>
        <div class="csteps">%s</div>
        <div class="cphone">
          <div class="cph-k" data-beat="1">咨询热线 · HOTLINE</div>
          <div class="cph-n" data-beat="3">%s</div>
          <div class="cph-c" data-beat="2">%s</div>
        </div>
      </div>
""" % (esc(ch["kicker"]), esc(ch["en"]), esc(ch["title"][0]), steps,
       esc(ch["phone"]), esc(ch["channels"]))
    css = """
    .t-cta .csteps{margin-top:36px;display:flex;flex-direction:column;gap:18px;}
    .t-cta .stp{display:flex;align-items:center;gap:26px;background:rgba(255,255,255,.55);border-radius:26px;
      padding:26px 32px;}
    .t-cta .stp b{flex:0 0 auto;width:60px;height:60px;border-radius:20px;background:var(--navy);color:var(--yellow);
      font-family:var(--num);font-size:28px;font-weight:700;display:flex;align-items:center;justify-content:center;}
    .t-cta .stp h3{font-size:32px;font-weight:700;color:var(--navy);letter-spacing:1.4px;}
    .t-cta .stp p{margin-left:auto;font-size:25px;color:rgba(11,28,54,.7);}
    .t-cta .cphone{margin-top:36px;background:var(--navy);border-radius:32px;padding:36px 40px;color:#fff;}
    .t-cta .cph-k{font-size:23px;font-weight:700;letter-spacing:3px;color:var(--yellow);}
    .t-cta .cph-n{margin-top:16px;font-family:var(--num);font-size:78px;font-weight:700;line-height:1.05;color:#fff;
      letter-spacing:.5px;font-variant-numeric:tabular-nums;}
    .t-cta .cph-c{margin-top:16px;font-size:24px;color:rgba(255,255,255,.72);letter-spacing:.6px;}
    @media (min-aspect-ratio: 1/1){
      .t-cta .body{display:grid;grid-template-columns:1.1fr 1fr;gap:18px 56px;align-content:start;}
      .t-cta .tag{grid-column:1;grid-row:1;}
      .t-cta h2{grid-column:1;grid-row:2;font-size:78px;margin-top:18px;}
      .t-cta .csteps{grid-column:1;grid-row:3;margin-top:14px;gap:14px;}
      .t-cta .stp{padding:20px 26px;}
      .t-cta .stp b{width:52px;height:52px;border-radius:16px;font-size:24px;}
      .t-cta .stp h3{font-size:29px;}
      .t-cta .stp p{font-size:23px;}
      .t-cta .cphone{grid-column:2;grid-row:1 / span 3;margin-top:0;align-self:start;padding:30px 34px;}
      .t-cta .cph-n{font-size:62px;}
    }
"""
    return body, css, ""


TEMPLATES = {
    "hero": scene_hero, "reasons": scene_reasons, "compare": scene_compare,
    "states": scene_states, "materials": scene_materials, "bank": scene_bank,
    "ein": scene_ein, "cross": scene_cross, "cta": scene_cta,
}

THEME = {"hero": "dark", "reasons": "", "compare": "", "states": "",
         "materials": "", "bank": "", "ein": "", "cross": "", "cta": "gold"}


def build_scene(s, W, H):
    ch = s["ch"]
    body, css, extras = TEMPLATES[ch["scene"]](s)
    cls = "t-%s%s" % (ch["scene"], (" " + THEME[ch["scene"]]) if THEME[ch["scene"]] else "")
    beats = {}
    for ln in s["lines"]:
        beats[ln["i"]] = max(0.0, round(ln["start"] - s["start"] - 0.16, 3))
    # 画面上的 data-beat 数量常常多于台词条数（例如 3 句台词要驱动 4 个 beat）。
    # 多出来的 beat 按剩余时间均分，元素才不会全部堆在 0 秒、顺序也不会乱。
    max_beat = max([int(x) for x in re.findall(r'data-beat="(\d+)"', body)] or [0])
    n_lines = len(s["lines"])
    last_beat = max(beats.values()) if beats else 0.0
    if max_beat >= n_lines:
        span = max(0.6, s["dur"] - 0.4 - last_beat)
        steps = max_beat - n_lines + 2
        for k in range(n_lines, max_beat + 1):
            beats[k] = round(min(last_beat + (k - n_lines + 1) * (span / steps), s["dur"] - 0.4), 3)
    beat_list = [beats.get(i, 0.0) for i in range(max_beat + 1)]
    a, b = s["start"] / TOTAL, s["end"] / TOTAL
    js = """
      var tl = gsap.timeline({ paused: true });
      var BEATS = %s;
      var EASE = ["power3.out", "expo.out", "back.out(1.5)", "power2.out", "power3.out"];
      var groups = {};
      document.querySelectorAll('[data-comp="%s"] [data-beat]').forEach(function (el) {
        var k = parseInt(el.getAttribute("data-beat"), 10) || 0;
        (groups[k] = groups[k] || []).push(el);
      });
      Object.keys(groups).forEach(function (k) {
        var idx = parseInt(k, 10) || 0;
        var at = BEATS[idx] != null ? BEATS[idx] : 0;
        tl.fromTo(groups[k], { y: 46, opacity: 0 },
          { y: 0, opacity: 1, duration: .62, ease: EASE[idx %% EASE.length], stagger: .09 }, at);
      });
      tl.fromTo("#%s-prog", { scaleX: %s }, { scaleX: %s, duration: %s, ease: "none" }, 0);
      %s
      window.__timelines["%s"] = tl;
""" % (json.dumps(beat_list), ch["id"], ch["id"], fx(a), fx(b), fx(s["dur"]), extras, ch["id"])

    markup = """<!DOCTYPE html>
<html lang="zh-CN">
  <head><meta charset="UTF-8" /></head>
  <body>
    <template>
      <style>%(fonts)s%(tokens)s%(base)s%(css)s</style>
      <div id="root" data-comp="%(id)s" data-composition-id="%(id)s" data-width="%(W)d" data-height="%(H)d">
        <div class="sc %(cls)s">
          <div class="dotgrid" data-layout-ignore></div>
          <div class="glow" data-layout-allow-overflow></div>
          <div class="wrap">
            <div class="hdr">
              <span class="chap"><i></i><b>%(no)s / %(tno)s</b></span>
            </div>
            %(body)s
            <div class="capzone"></div>
            <div class="rail">
              <span>%(rail)s</span>
              <span class="ph">%(phone)s</span>
            </div>
            <div class="prog"><i id="%(id)s-prog"></i></div>
          </div>
        </div>
      </div>
      <script>%(js)s</script>
    </template>
  </body>
</html>
"""
    return markup % dict(fonts=FONT_FACE, tokens=TOKENS, base=BASE, css=css, id=ch["id"], cls=cls,
                         W=W, H=H,
                         no=ch["no"], tno="%02d" % len(CHAPTERS), body=body,
                         rail=esc(ch.get("rail", RAIL)),
                         phone=esc(ch.get("phone", PHONE)), js=js)


def build_captions(W, H):
    caps = SCHEDULE["captions"]
    divs = "\n".join(
        '        <div class="cap" id="cap-%d" data-layout-allow-overlap><span class="pill">%s</span></div>'
        % (i, mark(c["text"]))
        for i, c in enumerate(caps))
    tweens = []
    for i, c in enumerate(caps):
        tweens.append(
            '      tl.fromTo("#cap-%d", { y: 30, opacity: 0, scale: .96 },'
            ' { y: 0, opacity: 1, scale: 1, duration: .3, ease: "back.out(1.4)" }, %.3f);' % (i, c["start"] - 0.12))
        tweens.append(
            '      tl.to("#cap-%d", { opacity: 0, scale: .97, duration: .12, ease: "power2.in" }, %.3f);' % (i, c["end"] - 0.12))
        tweens.append('      tl.set("#cap-%d", { opacity: 0 }, %.3f);' % (i, c["end"]))
    css = """%s
    #root{position:absolute;inset:0;}
    .caplayer{position:absolute;left:0;right:0;bottom:300px;height:190px;display:flex;align-items:center;
      justify-content:center;pointer-events:none;
      font-family:"HarmonyOS Sans SC",sans-serif;-webkit-font-smoothing:antialiased;}
    .cap{position:absolute;left:56px;right:56px;height:190px;display:flex;align-items:center;justify-content:center;opacity:0;}
    .cap .pill{display:block;max-width:968px;text-align:center;background:var(--base-deep);
      border:1px solid rgba(255,255,255,.16);border-radius:24px;padding:20px 38px;
      font-size:54px;line-height:1.28;font-weight:700;letter-spacing:1px;color:#fff;}
    .cap .pill b{font-family:"Bahnschrift",sans-serif;font-weight:700;color:var(--yellow);letter-spacing:.5px;}
    @media (min-aspect-ratio: 1/1){
      .caplayer{bottom:120px;height:150px;}
      .cap{left:220px;right:220px;height:150px;}
      .cap .pill{max-width:1480px;font-size:46px;padding:16px 34px;border-radius:20px;}
    }
""" % FONT_FACE
    js = "\n".join(tweens)
    return """<!DOCTYPE html>
<html lang="zh-CN">
  <head><meta charset="UTF-8" /></head>
  <body>
    <template>
      <style>%s</style>
      <div id="root" data-comp="captions" data-composition-id="captions" data-width="%d" data-height="%d">
        <div class="caplayer" data-layout-allow-overlap>
%s
        </div>
      </div>
      <script>
      var tl = gsap.timeline({ paused: true });
%s
      window.__timelines["captions"] = tl;
      </script>
    </template>
  </body>
</html>
""" % (css, W, H, divs, js)


def build_root(landscape):
    W, H = (1920, 1080) if landscape else (1080, 1920)
    folder = "compositions-16x9" if landscape else "compositions"
    # 常驻 logo 与场景内的对齐基准对齐：场景 .wrap 的内边距（横屏 56px/72px，竖屏 64px/64px），
    # 再减去白卡底衬自身的内边距（14px / 18px），让 logo 本身落在和内页同一个位置。
    padx, pady = (72, 56) if landscape else (64, 64)
    bx, by = padx - 18, pady - 14
    hosts = []
    for i, s in enumerate(SCENES):
        hosts.append(
            '      <div id="%s" class="host" data-composition-id="%s" data-composition-src="%s/%s.html"'
            ' data-start="%s" data-duration="%s" data-track-index="1" data-track-kind="graphics"'
            ' data-width="%d" data-height="%d"></div>'
            % (s["ch"]["id"], s["ch"]["id"], folder, s["ch"]["id"], fx(s["start"]), fx(s["dur"]), W, H))
    host_block = "\n".join(hosts)
    wires = []
    for i, s in enumerate(SCENES):
        if i == 0:
            continue
        T = s["start"]
        wires.append(
            '      tl.fromTo("#wipeA", { x: 0 }, { x: %d, duration: %s, ease: "power3.inOut", immediateRender: false }, %s);\n'
            '      tl.fromTo("#wipeB", { x: 0 }, { x: %d, duration: %s, ease: "power3.inOut", immediateRender: false }, %s);\n'
            '      tl.fromTo("#wipeA", { x: %d }, { x: %d, duration: %.2f, ease: "power3.inOut", immediateRender: false }, %s);\n'
            '      tl.fromTo("#wipeB", { x: %d }, { x: %d, duration: %.2f, ease: "power3.inOut", immediateRender: false }, %s);'
            % (W, 0.22, fx(T - 0.24), W, 0.22, fx(T - 0.18),
               W, 2 * W, 0.24, fx(T + 0.02), W, 2 * W, 0.26, fx(T + 0.08)))
    return """<!DOCTYPE html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      *{margin:0;padding:0;box-sizing:border-box;}
      html,body{width:%(W)dpx;height:%(H)dpx;overflow:hidden;background:var(--base-deep);}
      #root{position:relative;width:100%%;height:100%%;overflow:hidden;background:var(--base-deep);}
      .host{position:absolute;top:0;left:0;width:%(W)dpx;height:%(H)dpx;z-index:1;}
      #captions{position:absolute;top:0;left:0;width:%(W)dpx;height:%(H)dpx;z-index:80;pointer-events:none;}
      #wipelayer{position:absolute;top:0;left:0;width:%(W)dpx;height:%(H)dpx;z-index:50;
        overflow:hidden;pointer-events:none;}
      .wipe{position:absolute;top:0;left:-%(W)dpx;width:%(W)dpx;height:%(H)dpx;}
      #wipeA{background:var(--base);}
      #wipeB{background:var(--yellow);}
      /* 常驻品牌层：完整 logo 每一帧都在。z-index 夹在转场(50)与字幕(80)之间，
         所以转场推过来也盖不住它。白卡底衬让同一枚深色 logo 在纸白 / 墨蓝 / 满黄三种底上都看得清。 */
      #brandbar{position:absolute;top:%(by)dpx;left:%(bx)dpx;padding:14px 18px;border-radius:18px;
        background:rgba(255,255,255,.94);box-shadow:0 6px 24px rgba(11,28,54,.14);
        z-index:70;pointer-events:none;}
      #brandbar .brandlogo{display:block;width:329px;height:44px;
        background:url(assets/logo-zaien.png) left center/contain no-repeat;}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="%(total)s"
         data-width="%(W)d" data-height="%(H)d">
%(hosts)s
      <div id="captions" data-composition-id="captions" data-composition-src="%(folder)s/captions.html"
           data-start="0" data-duration="%(total)s" data-track-index="2" data-track-kind="captions"
           data-width="%(W)d" data-height="%(H)d"></div>
      <div id="wipelayer">
        <div class="wipe" id="wipeA" data-layout-allow-overflow></div>
        <div class="wipe" id="wipeB" data-layout-allow-overflow></div>
      </div>
      <div id="brandbar" data-layout-ignore>
        <span class="brandlogo"></span>
      </div>
      <audio id="vo" data-start="0" data-duration="%(total)s" data-track-index="3"
             src="assets/audio/narration.wav" data-volume="1"></audio>
    </div>
    <script>
      var tl = gsap.timeline({ paused: true });
%(wires)s
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
""" % dict(W=W, H=H, total=fx(TOTAL), hosts=host_block, wires="\n".join(wires), folder=folder,
           bx=bx, by=by)


def main():
    orient = "v"
    for i, a in enumerate(sys.argv):
        if a.startswith("--orient="):
            orient = a.split("=", 1)[1]
    if orient not in ("v", "h", "both"):
        raise SystemExit("orient must be v, h or both")
    for folder in (COMP_V, COMP_H):
        os.makedirs(folder, exist_ok=True)
    for s in SCENES:
        for folder, (W, H) in ((COMP_V, (1080, 1920)), (COMP_H, (1920, 1080))):
            with open(os.path.join(folder, s["ch"]["id"] + ".html"), "w", encoding="utf-8") as fh:
                fh.write(build_scene(s, W, H))
    for folder, (W, H) in ((COMP_V, (1080, 1920)), (COMP_H, (1920, 1080))):
        with open(os.path.join(folder, "captions.html"), "w", encoding="utf-8") as fh:
            fh.write(build_captions(W, H))
    if orient in ("v", "both"):
        with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as fh:
            fh.write(build_root(False))
    if orient == "h":
        with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as fh:
            fh.write(build_root(True))
    print("compositions + root written · orient=%s · total %.2fs · captions %d"
          % (orient, TOTAL, len(SCHEDULE["captions"])))


if __name__ == "__main__":
    main()
