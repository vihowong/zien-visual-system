---
name: zien-visual-system
description: 载恩国际商务（ZIEN）商务视觉系统——用统一的配色、版式钩子、模块化卡片与动效语言，产出跨境商务服务类的海报、社媒图与短视频（含配音字幕），并查版权与平台敏感词。用于载恩品牌及同类企业服务/跨境商务/财税合规内容的视觉设计与视频制作，需要"正式但年轻、去 AI 感"的商务视觉时也适用。
metadata:
  version: "1.9.0"
  updated: "2026-10-15"
  maintainer: "载恩国际商务（ZIEN）"
---

# 载恩视觉系统 ZIEN Visual System

一套已经落地的商务视觉语言：**深色底（`--base`，默认墨蓝 `#0B1C36`）＋ 品牌黄 ＋ 纸白 `#F8F8F8`**，
编辑部式网格与模块化卡片，数据可视化驱动的信息表达，可选高冲击动效。
色板不是设计出来的，是从账号 47 条作品封面实测推导的（见 [references/design-tokens.md](references/design-tokens.md)）。
一次成品只用 **2–3 个颜色族**（见下方「2–3 色基调」）；**版式由内容定，模板只是起点，不是骨架**。

**2026-10-14 两项解禁**：① 深底不再只能是墨蓝——墨蓝降为 `--base` 的默认值，可按题材换成
[references/pairing-library.md](references/pairing-library.md) 里任一配对的深端锚点；
② **品牌黄是唯一锁定的品牌常量**，三种铺法里都必须有它在场（浅底靠黄块、深底靠黄数字、满黄靠自身）。

## 六条底线

1. **一屏一个重点。** 先定信息层级（谁最重要），再选版式和装饰。装饰永远服务信息。
2. **数字必须来自素材。** 金额、期限、机构名一律取自用户提供的内容或公开来源；不发明数字，不夸大，不做承诺性表述。
3. **品牌黄是唯一锁定的品牌常量。** 三种铺法里都必须有它在场，且不能用别的黄替代它；
   它只用于关键数字、CTA、进度条、眉标方块（**以"块"出现，不撒点**）。绿 / 红只承担"数据安全 / 数据警示"的语义，不做装饰色。
   除品牌黄之外，底色 / 主色 / 次色都可以按 [references/design-tokens.md](references/design-tokens.md) 第八节的按角色配色法换，
   但**有色角色最多 3 个**（1 主色 + 1 次色 + 品牌黄）。
4. **画面与文案不出现联系方式。** 电话、微信、二维码、账号一律不上画面，也不写进平台文案（含封面、页脚、图注、标签）；
   需要留资时改成站内动作（评论区互动、收藏提示）。这条对所有图文与视频成品生效。
5. **每一张图都必须带公司的完整 logo。** 一批内容里的**每一张图片**——包括封面、长图、社媒图，
   以及长图切分、轮播、九宫格的**每一张切片**——都要在**固定的同一个位置**出现完整 logo
   （海报 / 长图 / 社媒图＝页眉左端；封面＝左上角；品牌落版型可以把这一枚居中，但同一批里保持一致）。
   每张只出现一次，不裁剪、不缩小到看不清、不加任何字；**不能只在第一张有、后面几张省掉**。
   视频不同：**每一帧都要有**——logo 放在根层的固定位置**常驻**，必须压在转场遮罩之上，
   连转场那一帧也不能被盖住（实现见 `assets/video-template` 的常驻品牌层）。
   **画面与视频里一律不出现公司名称文字**——「载恩」「载恩国际商务」「ZIEN」「ZIEN INTERNATIONAL BUSINESS」
   以及过去那种"文字品牌条"都不写；页脚、落版、水印、字幕、图注、片尾只放非品牌信息（服务线、日期、免责）。
6. **第一眼要有钩子。** 决定点不点开只有 0.5 秒：封面、每支片子的开场、每一屏纯文字画面，都要有一个占绝对主位的大字 /
   大数字（≤ 16 字、两行以内），与说明文字的字号差 ≥ 2.5 倍，纯文字画面留白 ≥ 35%。
   信息很全但没有钩子的封面，等于没有点击率。

## 路径选择

| 需求 | 走哪条路 | 先读什么 |
| --- | --- | --- |
| 公众号文章（撰写 / 排版 / 封面 / 配图） | 用另一个技能 | `$zien-wechat-article`；本技能只负责海报、社媒图与短视频 |
| 海报 / 长图 / 社媒静态图 | HTML → PNG | [references/production.md](references/production.md)「静态图」+ `assets/poster-template.html`（起点模板，按版式原型重排，不是必须照排） |
| 短视频（竖屏或横屏、带配音与字幕） | HyperFrames 工程 | [references/production.md](references/production.md)「视频」+ `scripts/init_video_project.py` |
| 只调配色 / 字体 / 版式细节 | — | [references/design-tokens.md](references/design-tokens.md)、[references/typography.md](references/typography.md) |
| 不确定内容该怎么排 | — | [references/content-mapping.md](references/content-mapping.md) |
| 需要更强的视觉冲击 | — | [references/design-tokens.md](references/design-tokens.md)「大胆扩展」+ [references/motion.md](references/motion.md)「高冲击选项」 |
| 版式骨架、安全区、场景原型 | — | [references/layouts.md](references/layouts.md) |
| 纯文字画面怎么排才有点击力 | — | [references/typography.md](references/typography.md)「纯文字画面的冲击力」+ [references/layouts.md](references/layouts.md) 第四节「版式原型菜单」 |
| 动手前的方案推演、反模板化自检 | — | [references/aesthetic-direction.md](references/aesthetic-direction.md) |
| 抖音 / 小红书封面、账号内容规划 | — | [references/account-patterns.md](references/account-patterns.md) + `assets/cover-template.html`（示例起点，可自由重排） |
| 网搜素材（照片 / 地图 / 图标 / 纹理）与版权 | — | [references/asset-sourcing.md](references/asset-sourcing.md)（含实测可用源）＋ [`assets/stock/README.md`](assets/stock/README.md)（抓取·去重·台账） |
| **选配色**：43 组配对、按角色配色法、深底锚点换色 | — | [references/pairing-library.md](references/pairing-library.md) |
| **照片怎么用**：图片+底色+文本三层、竖屏动线、对比度门槛、叠色归一 | — | [references/visual-design.md](references/visual-design.md) |
| **选本期素材**：与往期不重复 | — | `python assets/stock/pick_stock.py --report` / `--plan`（说明见 `assets/stock/README.md`） |
| 违规词 / 敏感词自查 | — | [references/compliance.md](references/compliance.md)（含平台差异与替换表） |

## 设计语言骨架

- **起手骨架（八段，一个起点，不是唯一答案）**：① 页眉（固定位置的完整 logo ＋ 右侧主题标签；不写公司名）② 墨蓝主视觉卡（眉标 → 主标题两行 →
  英文小标 → 副标题 → 三条数据）③ 小节标题 ④ 通栏卡（编号方块 ＋ 标题 ＋ 一句说明 ＋ 标签）
  ⑤ 并排卡（左白卡＝支撑信息，右墨蓝卡＝核心结论）⑥ 小节标题 ⑦ 数据阶梯（条宽与数值成比例，峰值标红）
  ⑧ 黄底收尾带（站内动作）＋ 墨蓝页脚（服务线 · 免责）。
  源文件 `assets/poster-template.html`，示意渲染色稿见 `assets/poster-template-preview.png`。
  它是"内容密度中等"的那一档；**动手前先按 [references/layouts.md](references/layouts.md) 第四节的九种版式原型选一个构图**
  （写 2–3 个候选，选最省力看懂的那个），再决定这次用不用八段。
- **版式要轮换**：一个成品只用一个版式原型；同一批内容相邻两条不重复原型、不重复底色。
  相邻封面同构、同色，主页第一屏看起来就是同一张图，点击率会直接掉。
- **每张图都得有完整 logo**：一批内容的每一张（含长图切分、轮播每一屏）都在同一个固定位置带完整 logo，
   每张只一处；logo 是必备元素，纯文字画面也一样，它不占文本块的额度。
- **视频每一帧都得有完整 logo**：放在根层常驻，层级压过转场遮罩（转场那一帧也不消失），
   不参与场景动画、不淡入淡出。
- **2–3 色基调**：一次成品只用 2–3 个颜色族，从 [references/design-tokens.md](references/design-tokens.md) 第七节的
  S1–S5 里选一套（同一色族的不同明度阶不算多一种色）。黄与信号蓝不同时当强调色。
- **什么时候换骨架**：内容确实是纯流程、纯对照、纯长清单、纯结论或纯问句，八段装不下时——换之前先读
  [references/layouts.md](references/layouts.md) 的判断表与原型菜单，换完仍要满足下面所有底线。骨架可换，底线不换。
- **底色三种铺法 ＋ 深底锚点解禁**：纸白浅底 / 深底（`--base`，默认墨蓝 `#0B1C36`）/ 品牌黄满底——一次只用一种，
  靠"深色页与浅色页交替"出节奏。**深底不再只能是墨蓝**：在根元素上写
  `style="--base:#192B36; --base-2:#20363F; --base-deep:#101F2A"` 即换成任一配对的深端锚点
  （取值见 [references/pairing-library.md](references/pairing-library.md)），反白 logo、半透明卡片、白色阶梯会自动跟着走。
- **承载方式**：以卡片为主（白卡 / 墨蓝卡，圆角 20–44px）；骨架之外需要变化时，可用通栏表、中轴对读、时间轴、裸排版加 hairline。
- **同一骨架三种底色**：浅底＝`<div class="poster">`、深底＝`.poster.dark`、满黄＝`.poster.alert`；换 class 即换形态，深底会自动换反白 logo、满黄会自动把收尾带转墨蓝。渲染色稿见 `assets/poster-template-preview*.png / .jpg`。
  **换底色族只写变量、不换 class**：给 `.poster.dark` 补 `--base` / `--base-2` / `--base-deep` 三个值即可，其余细节自动跟随。
- **对齐精度**：所有元素对齐同一条边（竖屏边距 56–64px，横屏 64–72px）；小标签用小字号 + 大字号间距 + 全大写英文。
- **编辑部细节**：章节索引（菱形 / 方形编号）、hairline 分隔线、点阵底纹、全局进度条。
- **数据优先**：能用条、格、计数表达的内容，不要写成一段话。
- **配比纪律**：按角色分配，不按颜色数量分配——底色（场）60–75%、主色 15–25%、次色 ≤8%、**品牌黄 ≤20%（以块出现）**、中性余额。
  深底约三成、浅底约四成是账号历史节奏；信号蓝 `--accent-2`（默认 `#3B72CE`）是次强调，一屏最多一处；红绿只做数据语义。
- **封面固定 3:4**：抖音 / 小红书封面一律 1080 × 1440；9:16 只做正文内页与视频画面，当封面会在网格里被裁掉。
- **配色与成品形态无关**：三种铺法（浅底 / 深底 / 满黄）＋ 配对底色**默认可用于主题封面、海报、宣传图、信息图与视频**；
  一屏一个主张，信息落在白卡、配对色卡片或照片的安静区上。用户指明只做某一种形态时按指名执行。
- **要用照片时**：先读 [references/visual-design.md](references/visual-design.md)（三层结构、竖屏动线、对比度门槛），
  素材从 `assets/stock/` 里选（`pick_stock.py` 保证与往期不重复）。**文字要么整块坐在底色上，要么坐在照片的安静区上，绝不压在高频纹理上。**

## 创作前先判断语境

拿到素材先做一次语境提取，再动手排版：内容属于哪一类（时间提醒 / 费用递增 / 方案对比 / 流程步骤 / 覆盖范围 / 材料清单 / 风险提示 / 转化引导），就选对应的场景原型、强调色与动效。映射表与判断顺序见 [references/content-mapping.md](references/content-mapping.md)。

正式动手前，按 [references/aesthetic-direction.md](references/aesthetic-direction.md) 走一遍「两遍法」：先选一套 2–3 色基调、写清字体角色、
版式草图和唯一记忆点（钩子字），复核一遍"这套方案换个客户还成立吗"，再写代码。
要用外部照片 / 地图 / 图标时，先在 [references/asset-sourcing.md](references/asset-sourcing.md) 里确认来源可商用、记下素材台账。
定稿前跑那一页的自检清单。

## 交付前必须过

- 静态图：检查溢出与文字对比度，正文对比度达 WCAG AA（4.5:1，24px 以上大字 3:1）。
- 排版强度（尤其纯文字画面）：钩子 ≤ 16 字、两行以内、与说明文字字号差 ≥ 2.5 倍，纯文字画面留白 ≥ 35%，没有孤字行，一屏只有一个记忆点。
- 品牌线索：整份成品只有**固定位置的一枚完整 logo**（海报 / 长图＝页眉左端，封面＝左上角，视频＝顶部栏或右下角角标，全片 / 全批同一位）；
  画面与视频内不出现任何公司名称文字（页脚、落版、水印、字幕、图注、片尾都不写），logo 不裁剪、不缩小到看不清。
- 版式轮换：同一批内容相邻成品换原型、换底色；封面确认是 3:4（1080×1440），相邻封面底色不重复。
- 视频：`npx hyperframes check` 必须 0 error / 0 warning，字幕对比度全过，再抽帧肉眼确认（重点看开场帧的钩子）。
- 外部素材：每张都在 `assets/stock/sources.json` 里有来源 / 作者 / 许可记录，无第三方机构 logo、无水印；
  **本期用的图与往期不重复**（`pick_stock.py --report` 确认）；照片做统一处理（`contrast(1.05) saturate(.93)` 或双色调归一），
  **压字前先看实测对比度**：`manifest.json` 的 `recommend.contrast_raw ≥ 4.5` 就直接压字，不够再取 `scrim_alpha_needed` 的最小浓度且只在一侧羽化——不要整块深色遮罩。
- 文案与敏感词：画面文字、字幕、封面标题、简介、标签、配音台本按 [references/compliance.md](references/compliance.md) 全过一遍；
  不用极限词与承诺性表述，不写具体税率结论，涉及规定的表述统一写「以最新规定为准」，不放站外联系方式。

具体命令、门槛与自查步骤见 [references/production.md](references/production.md)。

**改了模板或要换品牌色时**，先跑一次品牌色审计——它保证品牌色只在令牌一处定义，
不会出现"改了海报、视频还是旧色"这种静默不同步：

```bash
python scripts/check_brand_tokens.py --strict
```
