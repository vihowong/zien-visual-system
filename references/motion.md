# 动效系统

所有动效走一条原则：**入场有力、节奏跟语音、转场统一、绝不为了动而动。**

## 开场 3 秒（钩子帧）

留存是在第一秒决定的，不是在中段。

- **0–1.5s 必须出现这一屏唯一的钩子**：巨型数字、大问句或结论句。不要用 logo 动画、空白淡入或品牌落版占掉这 1.5 秒。
- 钩子帧按 [typography.md](typography.md)「纯文字画面的冲击力」排：≤16 字、两行以内、与说明文字字号差 ≥2.5 倍。
- 开场 3 秒内除了字幕，最多再有一个文字块（眉标或说明）。
- 钩子的入场用最短的那一档动作：`fromTo(scale:1.24→1, opacity:0→1, duration:.35, ease:"back.out(2)")`，不要等语音说完才出。
- 抽帧自检从 0.5s 就开始：`npx hyperframes snapshot --at 0.5,1.5,8,45,90,140`，第一张就是钩子帧。

## 入场规律

- 元素从 `y:46, opacity:0` 进入，`duration:.62`，字距与位置不变。
- 缓动轮换使用：`power3.out` / `expo.out` / `back.out(1.5)` / `power2.out`，同一场景内不要重复用同一条。
- 成组元素用 `stagger:.09`；一屏 3–5 个入场点最舒服。
- 入场时间锚在**配音句子的起点**（`line.start - scene.start - 0.16`），而不是按秒数平铺。

```js
var tl = gsap.timeline({ paused: true });
var BEATS = [0.25, 2.1, 4.0];               // 每句话的场景内起点
var EASE = ["power3.out", "expo.out", "back.out(1.5)", "power2.out"];
document.querySelectorAll('[data-comp="s03"] [data-beat]').forEach(function (el) {
  var k = parseInt(el.getAttribute("data-beat"), 10) || 0;
  // 同 beat 的元素集中处理，见下
});
```

成组写法（推荐）：

```js
var groups = {};
document.querySelectorAll('[data-comp="s03"] [data-beat]').forEach(function (el) {
  var k = parseInt(el.getAttribute("data-beat"), 10) || 0;
  (groups[k] = groups[k] || []).push(el);
});
Object.keys(groups).forEach(function (k) {
  var i = parseInt(k, 10) || 0;
  tl.fromTo(groups[k], { y: 46, opacity: 0 },
    { y: 0, opacity: 1, duration: .62, ease: EASE[i % EASE.length], stagger: .09 }, BEATS[i]);
});
```

## 场景转场（统一用这一种）

整屏色块覆盖：一块墨蓝 + 一块品牌黄，先后推入盖满画面，在完全盖住的那一帧切场景，再推出去。

```js
// W = 画布宽度；T = 切点（下一场第一句前 0.3s）
tl.fromTo("#wipeA", { x: 0 }, { x: W, duration: .22, ease: "power3.inOut", immediateRender: false }, T - 0.24);
tl.fromTo("#wipeB", { x: 0 }, { x: W, duration: .22, ease: "power3.inOut", immediateRender: false }, T - 0.18);
tl.fromTo("#wipeA", { x: W }, { x: 2 * W, duration: .24, ease: "power3.inOut", immediateRender: false }, T + 0.02);
tl.fromTo("#wipeB", { x: W }, { x: 2 * W, duration: .26, ease: "power3.inOut", immediateRender: false }, T + 0.08);
```

色块用 `left:-W` 定位（不用 CSS `transform`），偏移全部交给 GSAP 的 `x`，避免 `gsap_css_transform_conflict`。字幕轨的层级要高于转场层，转场期间字幕继续可读。

**常驻 logo 的层级排在转场之上。** 视频里完整 logo 要每一帧都在，所以它必须和转场层、字幕层排在同一条 z-index 序列里：
转场层 50 → 常驻品牌层 70 → 字幕层 80。品牌层放根层、不进任何场景的入场动画，转场色块推过来也盖不住它。
（`assets/video-template/scripts/build_scenes.py` 的 `#brandbar` 就是这么落的。）

## 数据动效

| 需求 | 做法 |
| --- | --- |
| 条形增长 | 容器 `overflow:hidden`，填充条 `transform-origin:0 50%`，`fromTo(scaleX:0→1, duration:.55, ease:"power2.inOut", stagger:.12)` |
| 金额滚动 | 代理对象 + `onUpdate` 写 `textContent`，`toLocaleString("en-US")`，`duration:.7, ease:"power2.out"` |
| 网格点亮 | 单元格 `set` 初始态（缩放 0.4、透明、灰底），再 `to` 缩放 1 + `stagger:{each:.014}`，随后 `to` 底色变黄 |
| 全局进度 | 每场一条进度条，`fromTo(scaleX: 场起点/总时长 → 场终点/总时长, duration: 本场时长, ease:"none")`，跨场视觉连续 |
| 数字出现 | 巨型数字用 `back.out(1.5)` + `stagger:.07`，比统一淡入更有打击感 |

计数示例：

```js
var el = document.querySelector("#v4"), p = { v: 0 };
tl.to(p, { v: 3480, duration: .7, ease: "power2.out",
  onUpdate: function () { el.textContent = "HK$ " + Math.round(p.v).toLocaleString("en-US"); } }, at);
```

## 环境层（让画面"活着"）

- 黄色柔光呼吸：`fromTo(scale:.94→1.06, opacity:.7→1, duration:3.4, ease:"sine.inOut", yoyo:true, repeat:1)`。
- 点阵底纹静止即可，不要动——动了会抢主体。
- 转场色块、点阵、柔光这些装饰统一加 `data-layout-ignore` 或 `data-layout-allow-overflow`，否则布局审计会报溢出。

## 高冲击选项（按内容性格挑选，不要全用）

| 手法 | 实现 | 用在 |
| --- | --- | --- |
| 数字砸入 | `fromTo(scale:1.24→1, opacity:0→1, duration:.35, ease:"back.out(2)")` | 开场巨型数字、关键金额 |
| 高亮扫过 | 文字下方色块 `transform-origin:0 50%`，`scaleX:0→1`，`duration:.4` | 标题里的核心词、结论句 |
| 字幕弹入 | 胶囊 `y:28, scale:.96 → 1`，`back.out(1.4)`，`duration:.3` | 每条字幕 |
| 网格波 | 单元格 `stagger:{each:.014, from:"start"}` | 覆盖范围、清单 |
| 色彩对撞 | 转场用"深蓝推入 + 黄块后到"，出场顺序差 0.06s | 章节切换 |
| 故障/色散 | 仅在科技、加密、风控主题上用，且只做 0.15–0.2s | 慎用 |

## 硬规则

- 不用 `repeat:-1`；无限循环会让渲染引擎卡住，需要循环就用有限次数。
- 不给 `.clip` 元素做 `visibility` / `display` / `autoAlpha` 动画；框架自己管剪辑可见性。
- 同一元素不要同时有 CSS `transform` 和 GSAP 位移补间（用 `fromTo` 声明两端）。
- 子合成内部一律用 `fromTo`（`from` 在多次 seek 后会失同步）。
- 同一元素上重复 `fromTo` 时，后续补间加 `immediateRender:false`，或先 `tl.set` 一个基准态。
- 转场前**不要**给上一场做退出动画（转场本身就是退出）；只有最后一场允许淡出。
- 一个场景只注册一条时间线：`window.__timelines["<composition-id>"] = tl`。

## 节奏模板

| 时长 | 结构 |
| --- | --- |
| 15s 竖屏广告 | 4 场：主视觉（0–4s，含 3 个数据点）→ 核心利益（4–7s）→ 数据阶梯（7–10s）→ 行动 + 落版（10–15s），每场之间一次色块转场 |
| 2–3 分钟讲解片 | 9 场：开场 → 为什么 → 选型对比 → 关键选择 → 流程与材料 → 难点 → 概念/合规 → 生态 → 流程 + 转化。每场 15–25s，内部按配音句子分 3–6 个入场 beat；同一场景超过 20s 时务必安排 ≥3 个 beat，否则画面会"死" |
