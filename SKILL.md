---
name: zien-visual-system
description: 载恩国际商务（ZIEN）商务视觉系统——用统一的配色、排版、模块化卡片与动效语言，产出跨境商务服务类的海报、社媒图与短视频（含配音字幕）。用于载恩品牌及同类企业服务/跨境商务/财税合规内容的视觉设计与视频制作，需要"正式但年轻、去 AI 感"的商务视觉时也适用。
---

# 载恩视觉系统 ZIEN Visual System

一套已经落地的商务视觉语言：**墨蓝 `#0B1C36` + 品牌黄 `#FFD400` + 纸白 `#F8F8F8`**，
编辑部式网格与模块化卡片，数据可视化驱动的信息表达，可选高冲击动效。
色板不是设计出来的，是从账号 47 条作品封面实测推导的（见 [references/design-tokens.md](references/design-tokens.md)）。

## 四条底线

1. **一屏一个重点。** 先定信息层级（谁最重要），再选版式和装饰。装饰永远服务信息。
2. **数字必须来自素材。** 金额、期限、机构名一律取自用户提供的内容或公开来源；不发明数字，不夸大，不做承诺性表述。
3. **黄只给重点。** 品牌黄只用于关键数字、CTA、进度条；绿 / 红只承担"数据安全 / 数据警示"的语义，不做装饰色。
4. **画面与文案不出现联系方式。** 电话、微信、二维码、账号一律不上画面，也不写进平台文案（含封面、页脚、图注、标签）；
   需要留资时改成站内动作（评论区互动、收藏提示）。这条对所有图文与视频成品生效。

## 路径选择

| 需求 | 走哪条路 | 先读什么 |
| --- | --- | --- |
| 海报 / 长图 / 社媒静态图 | HTML → PNG | [references/production.md](references/production.md)「静态图」+ `assets/poster-template.html`（示例起点，可自由重排） |
| 短视频（竖屏或横屏、带配音与字幕） | HyperFrames 工程 | [references/production.md](references/production.md)「视频」+ `scripts/init_video_project.py` |
| 只调配色 / 字体 / 版式细节 | — | [references/design-tokens.md](references/design-tokens.md)、[references/typography.md](references/typography.md) |
| 不确定内容该怎么排 | — | [references/content-mapping.md](references/content-mapping.md) |
| 需要更强的视觉冲击 | — | [references/design-tokens.md](references/design-tokens.md)「大胆扩展」+ [references/motion.md](references/motion.md)「高冲击选项」 |
| 版式骨架、安全区、场景原型 | — | [references/layouts.md](references/layouts.md) |
| 动手前的方案推演、反模板化自检 | — | [references/aesthetic-direction.md](references/aesthetic-direction.md) |
| 抖音 / 小红书封面、账号内容规划 | — | [references/account-patterns.md](references/account-patterns.md) + `assets/cover-template.html`（示例起点，可自由重排） |

## 设计语言骨架

- **底色四种形态**：纸白 `#F8F8F8` 浅底 / 墨蓝 `#0B1C36` 深底 / 品牌黄满底 / **紫粉坡道**（深紫→紫→紫粉→粉）——一次只用一种，靠"深色页与浅色页交替"出节奏。
- **霓虹发光字与玻璃拟态可用，但要按工艺**：发光只在深底、只给一个元素、两层 text-shadow；玻璃必须背后真有背景、一屏最多一层。参数与红线见 [references/design-tokens.md](references/design-tokens.md) 第七节。
- **版式不预设模板**：页眉多高、主视觉多宽、有没有卡片、先放什么后放什么，都按当次内容重新判断——只保留平台硬约束与可读性底线，见 [references/layouts.md](references/layouts.md)。
- **承载方式可选**：卡片（白卡 / 藏青卡，圆角 20–44px）只是语汇之一，也可以用通栏表、中轴对读、时间轴、裸排版加 hairline。
- **对齐精度**：所有元素对齐同一条边（竖屏边距 56–64px，横屏 64–72px）；小标签用小字号 + 大字号间距 + 全大写英文。
- **编辑部细节**：章节索引（菱形 / 方形编号）、hairline 分隔线、点阵底纹、全局进度条。
- **数据优先**：能用条、格、计数表达的内容，不要写成一段话。
- **配比纪律**：深底约三成、浅底约四成、黄不超过两成（且必须以**色块**出现，不撒点），信号蓝 `#3B72CE` 是唯一的次强调，红绿只做数据语义。
- **封面固定 3:4**：抖音 / 小红书封面一律 1080 × 1440；9:16 只做正文内页与视频画面，当封面会在网格里被裁掉。
- **配色与成品形态无关**：四种底色形态（浅底 / 深底 / 满黄 / 紫粉坡道）**默认可用于主题封面、海报、宣传图、信息图与视频**；一屏一个主张，信息落在白卡或 scrim 上。用户指明只做某一种形态时按指名执行。

## 创作前先判断语境

拿到素材先做一次语境提取，再动手排版：内容属于哪一类（时间提醒 / 费用递增 / 方案对比 / 流程步骤 / 覆盖范围 / 材料清单 / 风险提示 / 转化引导），就选对应的场景原型、强调色与动效。映射表与判断顺序见 [references/content-mapping.md](references/content-mapping.md)。

正式动手前，按 [references/aesthetic-direction.md](references/aesthetic-direction.md) 走一遍「两遍法」：先写 4–6 个色的 token 计划、字体角色、版式草图和唯一记忆点，复核一遍"这套方案换个客户还成立吗"，再写代码。定稿前跑那一页的自检清单。

## 交付前必须过

- 静态图：检查溢出与文字对比度，正文对比度达 WCAG AA（4.5:1，24px 以上大字 3:1）。
- 封面：确认画布是 3:4；同一批内容里相邻封面底色不重复。
- 视频：`npx hyperframes check` 必须 0 error / 0 warning，字幕对比度全过，再抽帧肉眼确认。
- 文案合规：不用极限词与承诺性表述，不写具体税率结论，涉及规定的表述统一写「以最新规定为准」。

具体命令与门槛见 [references/production.md](references/production.md)。
