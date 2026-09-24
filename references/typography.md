# 字体与字号

## 主字体（默认组合）

| 用途 | 字体 | 字重 | 说明 |
| --- | --- | --- | --- |
| 中文标题 / 正文 | `HarmonyOS Sans SC` | 700 / 400 | 几何、现代、年轻；与品牌 logo 的科技感一致 |
| 数字 / 西文 / 电话 | `Bahnschrift` | 700 / 600 | 技术感数字；金额、日期、电话、编号统一用它 |
| 字幕 | `HarmonyOS Sans SC` | 700 | 白字 + 深墨蓝胶囊底 |

两者都是系统字体，写 CSS 时用：

```css
--font-cn:"HarmonyOS Sans SC",sans-serif;
--num:"Bahnschrift",sans-serif;
```

HyperFrames 的 lint 要求每个 `font-family` 都有 `@font-face`。用 `local()` 声明即可通过，且不增加工程体积：

```css
@font-face{font-family:"HarmonyOS Sans SC";font-weight:400;
  src:local("HarmonyOS Sans SC Regular"),local("HarmonyOS Sans SC");}
@font-face{font-family:"HarmonyOS Sans SC";font-weight:700;
  src:local("HarmonyOS Sans SC Bold"),local("HarmonyOS Sans SC");}
@font-face{font-family:"Bahnschrift";font-weight:400;src:local("Bahnschrift");}
```

## 大胆扩展：需要更强性格时

- **超大标题**：`思源黑体 Heavy` / `Noto Sans SC Black`（900）。同一画面里只让它做一件事——标题；正文立刻回到 400，形成极端字重对比。
- **数字特写**：`Bahnschrift SemiBold Condensed`。窄体数字在纵向空间紧张时更狠，适合大金额、倒计时。
- **规则**：一支片子里最多两套字。若两套都是无衬线，必须一个是窄体、一个是常规；否则改成「同一字体两个极端字重」。

## 字号阶梯（1080 宽画布基准）

| 层级 | 竖屏 | 横屏（1920） | 用途 |
| --- | --- | --- | --- |
| 巨型数字 | 190–214px | 150–190px | 月份、州数、金额等核心数字 |
| 主标题 | 96–112px | 78–104px | h1 / h2 |
| 卡片标题 | 32–44px | 29–36px | 卡内小标题 |
| 正文 / 导语 | 30–34px | 23–30px | 段落 |
| 行内标签 | 22–28px | 20–26px | 表格键、说明 |
| 微文案 | 15–21px | 15–20px | 页脚、免责、英文小标 |
| 字幕 | 54px | 46px | 视频字幕 |

底线：**正文不小于 26px，数据标签不小于 21px，任何文字不小于 15px**（按 1080 / 1920 画布渲染后仍然可读）。

## 字距与排版细节

- 中文大标题字距 `+2–5px`；数字 `0–1px`；英文小标签 `+2–3px` 并全大写。
- 数字列加 `font-variant-numeric: tabular-nums`，否则金额对不齐。
- 深底浅字观感更重、更挤：字号不变时 `line-height` 加 0.05–0.1，字距加 `0.01em`。
- 行高：标题 1.1–1.16；正文 1.5–1.66；卡片标题 1.3–1.4。

## 字幕规范（视频）

- 胶囊底固定 `#061225`，`1px` 描边 `rgba(255,255,255,.16)`，圆角 24px，内边距 `20px 38px`。
- 一条字幕不超过 **16 个汉字**；数字与英文串自动换成黄色 `#FFD400` 并保持 Bahnschrift。
- 字幕与语音逐句对齐：按句生成配音、掐掉首尾静音再拼接，字幕时间取真实语音起止，不要按字数估算。

## 不要做

- 描边卡通字、彩虹渐变字、投影发光字。
- 同一屏三套以上字体，或两套形态接近的无衬线字体硬凑。
- 正文 400 字重却和 700 标题放在同一视觉层级——字重对比要一眼看出。
