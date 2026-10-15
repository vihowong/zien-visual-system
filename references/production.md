# 生产流程 · 从素材到成片

## 环境事实（本机）

| 依赖 | 位置 / 用法 |
| --- | --- |
| Chrome | `C:\Program Files\Google\Chrome\Application\chrome.exe` |
| FFmpeg / FFprobe | `F:\全局工具箱\工具\ffmpeg\ffmpeg.exe`、`ffprobe.exe` |
| HyperFrames CLI | `npx hyperframes@latest …`（工程内 pin 版本，渲染前可 `upgrade --project . --check`） |
| 渲染浏览器 | 渲染前设置 `$env:HYPERFRAMES_BROWSER_PATH="C:\Program Files\Google\Chrome\Application\chrome.exe"`，否则会尝试联网下载 headless shell |
| TTS | `edge-tts`（Python）。本机需走代理：`$env:HTTPS_PROXY="http://127.0.0.1:7897"`；脚本会把该变量显式传给 edge-tts（也可单独用 `ZIEN_TTS_PROXY`）。若报 `getaddrinfo failed`，说明代理没生效，检查代理端口 |
| 配音音色 | `zh-CN-XiaoxiaoNeural`，`rate` 用 `+2%`（讲解）到 `+15%`（快节奏广告） |

模板自检状态（2026-10-08 复核）：

- `assets/poster-template.html`：1080×1920 渲染后 `compressedBlocks` / `hookIssues` 为空、无溢出。
- `assets/cover-template.html`：1080×1440 下五种原型的六个 class（`cover` / `cover conceptcard` / `cover alert` / `cover brand` / `cover hook` / `cover darkhook`）分别渲染，溢出均为 0，`hookIssues` 为空。
- `assets/video-template` 生成的工程可以直接跑通 `build_voice.py → build_scenes.py → hyperframes check`（0 error / 0 warning，对比度 81/81）。
- 2026-10-09 移除公司名文字后复检：竖屏 / 横屏两套 composition 均重新生成成功；用一份合成 schedule + 静音音轨跑
  `hyperframes check`，Lint / Runtime / Motion 0 error 0 warning、Layout 0 error 0 warning（仅字幕交叠的 info）、
  Contrast 83/83 全过；抽帧确认顶部只剩一枚完整 logo，画面内无公司名。
- 2026-10-09 logo 改为"每一帧都在"后复检：logo 从场景头部移到根层 `#brandbar`（`z-index:70`，夹在转场 50 与字幕 80 之间），
  横屏 `top:42px / left:54px`、竖屏 `top:50px / left:46px`；`hyperframes check` 仍为 0 error 0 warning、Contrast 83/83；
  在 0.2s（首帧）、12.9s 与 29.6s（**转场进行中**）、40s（纸白底）抽帧，四种情况下 logo 都完整可见。
- 2026-10-14 品牌色令牌化复检：三个模板 / 生成器（`poster-template.html`、`cover-template.html`、
  `video-template/scripts/build_scenes.py`）此前各自写死了品牌色——审计出 6 处绕过令牌的字面量
  （视频模板里 3 处 `#061225`、1 处 `#0B1C36`、2 处 `#FFD400`）。已全部改成 `var(--token)`，
  并给三处都补上 `--base` / `--base-2` / `--base-deep` / `--accent-2` 变量层。
  复检：默认深底渲染色值仍是 `#0B1C36`（向后兼容）、封面仍是纸白 `#F8F8F8`、
  视频模板令牌在真实渲染里解析为 `(6,18,37)` / `(255,212,0)` / `(11,28,54)`，全部正确。
- 2026-10-14 品牌黄统一到 `#E8D91B`：原先本技能用 `#FFD400`，与文章技能不一致，
  且与账号实测黄系均值 `#E9D21A` 相差 34–36（`#E8D91B` 只差 7.1）。
  三个声明点（poster-template / cover-template / build_scenes）改为 `#E8D91B`，
  原值 `#FFD400` 保留为 `--yellow-hot` 高冲击变体。（该决定已于 2026-10-15 被品牌方推翻，见下条。）
  令牌化之后这次改动**只需动三个值**，审计确认没有第二处漏网。

**品牌色审计（每次改模板或换品牌色前必跑）**：

```bash
python scripts/check_brand_tokens.py            # 报告所有绕过令牌的品牌色字面量
python scripts/check_brand_tokens.py --strict   # 有违规时退出码 1
```

品牌色**只允许出现在 `--token:值` 的声明行上**。换品牌黄 / 换底色族时，应当只动令牌一处就全局生效；
这个脚本就是用来保证"只动一处"真的成立的——不同步的地方它会直接点出来。

改动模板、`scripts/render_poster.js` 或视频生成器后请重跑这几条自检。

## 静态图（海报 / 社媒图）

封面（抖音 / 小红书 3:4）用同一套命令，只改画布尺寸：

```bash
node scripts/render_poster.js --html=cover.html --out=cover.png --w=1080 --h=1440 --scale=2
```

1. 从 `assets/poster-template.html` 起手（示例起点，内含 token 与注释）。**它是起点不是骨架**：
   按当次内容重排结构，删掉用不上的分区，不必为了套它而改动内容层级。
   动手前先做两个选择：从 [design-tokens.md](design-tokens.md) 第七节挑一套 **2–3 色基调**，
   再从 [layouts.md](layouts.md) 第四节的**版式原型菜单**挑一个构图（写 2–3 个候选，选最省力看懂的那个）。
   同一批内容相邻两条不要用同一个原型、同一种底色。
2. 渲染：

```bash
node scripts/render_poster.js --html=poster.html --out=poster.png --w=1080 --h=1920 --scale=2
node scripts/render_poster.js --html=poster.html --out=poster.png --measure   # 只量尺寸不截图
```

3. `--measure` 会输出每个区块的自然高度、实际高度、溢出元素，以及钩子审计。**先修溢出，再看美观**：
   正常输出里 `overflow` 为空、`summary.compressedBlocks` 为空、`summary.hookIssues` 为空（钩子折成三行或超过 16 字会在这里报出来）。
4. 对比度用眼睛过一遍清单：浅底小字是否够深、黄字是否出现在浅底、深底小字透明度是否 ≥0.64。
5. 需要微信 / 抖音用时，同时导一张 JPG：`quality=93, subsampling=0`。

## 视频（HyperFrames 工程）

```bash
python scripts/init_video_project.py <project-name> --dest <工作目录>   # 生成工程骨架
# 编辑 <project>/scripts/content.py —— 唯一内容源（台词 + 字幕 + 画面数据）
python <project>/scripts/build_voice.py zh-CN-XiaoxiaoNeural +2%        # 配音 + 去静音 + 拼接 + 字幕排期
python <project>/scripts/build_scenes.py --orient=v                     # 生成竖屏 compositions/ + index.html
python <project>/scripts/build_scenes.py --orient=h                     # 生成横屏 compositions-16x9/ + index.html
npx hyperframes check                                                    # 必须 0 error / 0 warning
npx hyperframes snapshot --at 0.5,1.5,8,45,90,140                        # 抽帧肉眼确认（0.5/1.5 是开场钩子帧）
# 再补一次「转场帧」：把每一章切点前 0.1–0.2s 的时间点也传进去，确认常驻 logo 没被转场色块盖住
npx hyperframes snapshot --at 12.9,29.6,50.4
npx hyperframes render --quality looks --fps 30 --output renders/final.mp4
```

关键约定：

- 2026-10-15 品牌黄定稿为 `#FFD400`：品牌方指定值，取代 2026-10-14 的 `#E8D91B`。
  仍只需改三个声明点（poster-template / cover-template / build_scenes），
  `--yellow-hot` 因此与 `--yellow` 同值（保留结构，不删）。
  另同步了 `stocklib.BRAND_YELLOW`、`analyze_stock.py` 的封面框色、
  `compare_brand_yellow.py` 的候选表，以及两个技能的全部文档口径。

- `scripts/content.py` 是唯一内容源：每个章节 = 一个场景（`scene` 字段决定原型），每条 `line` = 一句配音 + 一到多条字幕；改文案只改这里。
- 场景文件由 `build_scenes.py` 生成，不要手改生成物；改版式就改生成器里的模板函数。
- 一个工程只有一个 `index.html`。竖屏 / 横屏通过 `--orient` 切换生成，不要同时留两个根文件（lint 会报 `multiple_root_compositions`）。
- 配音时长决定节拍：先跑 `build_voice.py` 拿到 `assets/audio/schedule.json`，场景切点取「下一章第一句起点 - 0.3s」。
- 字幕轨是**一个**子合成（`data-track-kind="captions"`），场景各占一条 graphics 轨，音频单独一轨；转场覆盖层与字幕层用 CSS `z-index` 分层（转场 50、字幕 80）。

### 配音台本写法

- 一条配音对应一句字幕；口语化、短句、不用书面语。
- 单条 ≤ 26 个汉字；整片字数 ≈ 目标秒数 × 4.5（例如 170s ≈ 760 字）。
- 数字写成读法：「三千四百八十」而不是「3480」；但 `EIN`、`BOI`、`LLC` 这类缩写写成字母间隔（`E I N`）更稳。
- 电话号写成 `加八六，一七三，二四零三，六六七一` 这类读法，避免机器念错。
- 台本同样要过 [compliance.md](compliance.md)：极限词、承诺性表述、站外引流词出现在**口播里**一样会被判违规。

### 字幕与音轨

- 逐句生成 → `silenceremove` 掐掉首尾静音 → 按固定间隔拼接（句间 0.26s、章间 0.70s、片头留白 0.40s）。
- 字幕时间 = 该句在音轨中的真实起止；一句里有多条字幕时，按字数比例切分并提前 0.06s 显示。
- 每条字幕结束必须硬切：`tl.to(...{opacity:0})` + `tl.set(..., {opacity:0})`，并在构建时自检（结束时不得仍然可见）。

## 交付门槛

| 检查 | 通过标准 |
| --- | --- |
| `hyperframes lint` | 0 error；`composition_file_too_large` 之类 warning 可接受但要说明 |
| `hyperframes check` | Lint / Runtime / Layout / Motion 全 0，Contrast 全过 |
| 布局审计报错 | 溢出与遮挡要么修，要么用 `data-layout-allow-overflow` / `data-layout-allow-occlusion` 明确标注为有意设计 |
| 抽帧 | 0.5s / 1.5s 开场帧必须是钩子帧（≤16 字、两行、字号差 ≥2.5 倍）；**每个转场区间也要抽一帧**，确认 logo 没被转场遮罩盖住；每一场的 hero frame（元素最多那一帧）都要看一眼：标题不折行成孤字、字幕不压内容、深底卡片里的文字不是同色 |
| 成片 | 用 `ffprobe` 确认分辨率、帧率、时长、音轨，并用 `volumedetect` 确认旁白有声（mean 约 -22dB） |
| 排版强度（尤其纯文字画面） | 钩子 ≤16 字且两行内，与说明文字字号差 ≥ 2.5 倍，纯文字画面留白 ≥ 35%，没有孤字行；一屏只有一个记忆点（[typography.md](typography.md)） |
| 版式轮换 | 同一批内容相邻成品不用同一个版式原型、不用同一种底色；封面一律 3:4 |
| 外部素材 | 每张素材都有台账（来源 URL / 作者 / 许可 / 是否署名）；无第三方 logo、无水印；照片做过墨蓝叠色 / 去饱和统一处理（[asset-sourcing.md](asset-sourcing.md)） |
| 文案与敏感词 | 画面文字、字幕、封面标题、简介、标签、配音台本全部过一遍 [compliance.md](compliance.md)；命中项已替换；发布平台差异项单独确认 |
| 品牌线索（图） | **每一张图都要带完整 logo**（海报 / 长图 / 社媒图＝页眉左端，封面＝左上角，品牌落版型可居中但同一批一致），每张只出现一次；长图切分、轮播、九宫格的每一张切片都要有。画面内不出现任何公司名称文字（页脚、落版、水印、图注都不写）；logo 不裁剪、不缩小到看不清 |
| 品牌线索（视频） | **每一帧都要有完整 logo**：根层常驻、层级压过转场遮罩，转场那一帧也不被盖住；logo 不进场景动画、不淡入淡出；画面与字幕不出现公司名称文字 |

## 常见坑

- **子合成根节点**：`data-width/height` 必须写；根节点只用 `#root` 声明定位，其余样式写成 `.sc .xxx` 后代选择器，避免多个子合成互相污染。
- **资源路径**：子合成里的图片 / 字体路径要写**项目根相对路径**（`assets/...`），不能写 `../assets/...`。
- **字体**：每个用到的 `font-family` 都要有 `@font-face`（用 `src: local(...)`），否则 lint 报 `font_family_without_font_face`。
- **场景留白**：长视频单场 15–25s，务必给字幕留固定保留带，并把内容在剩余空间里垂直居中，否则画面下半部会空一大块。
- **深色卡片文字**：浅色场景里的深底卡片必须显式写文字颜色（例：`.phone{color:#fff}`），否则继承场景文字色导致"字看不见"。
- **长图切分 / 轮播漏 logo**：长图切成多张、或做成轮播、九宫格时，logo 只留在第一张。
  切完逐张过一遍——**每一张都要有完整 logo**（见 [layouts.md](layouts.md) 第六节）。
