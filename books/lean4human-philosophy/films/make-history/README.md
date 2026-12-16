# Lean4Human 宣传片《Make History · 创造历史》

76 秒，英文旁白，中英字幕。本目录只放源码和数据；视频、音频和中间产物由 `./make.sh` 在本地生成到 `out/`、`vo/` 等被忽略的目录，不入库。

全片由 three.js 场景逐帧确定性渲染：同一帧号、同一输入，画面逐像素相同。

| 时间 | 段落 | 画面 | 源码 |
| --- | --- | --- | --- |
| 0–15 s | legacy | 神殿里的石刻数学；1742 年哥德巴赫的信；问题之塔 | `src/s_temple.js`、`src/s_legacy8.js` |
| 15–28 s | now | 智能体群读论文、试路径 | `src/s_agents8.js` |
| 28–41 s | kernel | Lean 内核裁决：每一步成立，或者全不算 | `src/s_kernel8.js` |
| 41–57 s | graph | 一道题冻结为精确目标；6,025 道题组成的晶体地貌 | `src/s_graph8.js` |
| 57–69 s | call | “带上你的 agent，认领一个节点，创造历史” | `src/s_graph8.js` |
| 69–76 s | end | Lean4Human 标志与网址 | `src/s_end.js` |

## 文件

```
make.sh              唯一入口：setup / assets / bundle / tts / score / stills / render / finish / all
film.html            1920×1080 舞台、字幕与片尾卡的样式
src/core.js          渲染器、后期链（景深、泛光、调色）、材质与工具函数
src/main.js          节拍表（由 timeline.json 推出）与镜头顺序，导出 window.renderAt(t)
src/s_*.js           各段镜头
script.json          旁白（英文）、字幕（中文）、读音替换，以及每段的配乐模式与音效点
timeline.json        旁白时间轴：成片实际使用的版本，画面节拍以它为准
audio/film.json      配乐与混音设置，供仓库的 theme/film/music.py、mix.py 读取
data/nodes.json      lean4human.org 公开题库快照（2026-12-15，6,025 题）
tools/fonts.mjs      把系统字体转成 three.js 字形 → fonts.js
tools/prepare.mjs    timeline.json → tl.js，data/nodes.json → nodes.js
tools/nodes.py       重新抓取题库，覆盖 data/nodes.json
tools/tts.py         Kokoro 合成旁白 → vo/*.wav、timeline.json
tools/epic.py        在配乐底轨上加低频冲击与铜管式长音
tools/capture.js     Playwright 打开 film.html，按帧截图并送入 ffmpeg
poster.jpg           片尾卡静帧
```

## 复现

需要：

- Node ≥ 22，以及能 `require('playwright')` 的 Playwright 与 Chromium。默认用 `npm root -g`，也可设 `NODE_PATH`。
- 仓库的影片 Python 环境和 Kokoro 模型：`theme/film/setup.sh`，默认装在 `.cache/film`。
- `ffmpeg`、`pdftoppm`（poppler）、ImageMagick、`shasum`、`bc`、`curl`。
- 字体：DejaVu Serif、JetBrains Mono、Inter Display、Noto Sans CJK SC。Debian/Ubuntu 上对应 `fonts-dejavu-core fonts-jetbrains-mono fonts-inter fonts-noto-cjk`。
- 一份 `the-omega-institute/lean4human` 检出，含 `make.sh` 里 `LOGO_REF` 指向的提交。

```sh
./make.sh setup
LEAN4HUMAN=~/src/lean4human ./make.sh assets
./make.sh bundle
./make.sh stills 3 30 63 74      # 抽帧预览，输出到 out/stills/
./make.sh tts                    # 可选，见下文“旁白不可逐字节复现”
./make.sh score
./make.sh render
./make.sh finish
```

`finish` 输出到 `out/`：

- `lean4human-make-history-1080p.mp4`：完整版；
- `-720p.mp4`：720p 版；
- `-short-1080p.mp4`：约 52 秒短版，剪自 7.3–40.75 s 和 57.15–76.3 s 两段。

`finish` 同时打印响度。2026-12-15 成片测得：完整版 −14.3 LUFS，峰值 −1.6 dBFS。

渲染成本以 2026-12-15 那次为准：4 核、无 GPU，Chromium 用 SwiftShader 软件渲染，三段并行，2,290 帧用时约 38 分钟。

## 输入来源

- **题库**：`data/nodes.json` 由 `tools/nodes.py` 从 `https://lean4human.org/api/v1/problems?status=all` 分页抓取并压缩而成，每题一行，字段含义写在文件头。片中“6,025”即这份快照的题数。重新抓取会改变地貌和数字，需重新渲染并更新本说明的日期与题数。
- **信纸**：哥德巴赫 1742 年 6 月 7 日致欧拉的信。底本是 Fuss 编《Correspondance mathématique et physique》（1843）第 127 页，属公有领域，扫描件取自 Euler Archive。`assets` 下载 PDF 后先校验 SHA-256，再裁切、调色，生成 `tex/page.jpg`。
- **片尾标志**：`assets` 从 lean4human 仓库 `LOGO_REF` 提交中取出站点渲染器 `web/src/observatoryGl.ts` 和 `web/src/mathModels.ts`，打包成 `logo.js`，片中显示 Klein 标本。
- **配乐与混音**：`score` 依次运行三步：
  1. 用本仓库的 `theme/film/music.py` 按 `script.json` 的配乐设置生成底轨；
  2. 用 `tools/epic.py` 加冲击音；
  3. 用 `theme/film/mix.py` 混入旁白并做母带处理。

  `theme/film` 只认 `books/<书>/films/<片>` 结构，所以 `score` 在 `out/score-book/` 里临时搭一本书来运行。

## 可复现到什么程度

以下结果于 2026-12-16 用本目录从零重建得出，对照的是成片所用的文件：

- `fonts.js`、`bundle.js`：逐字节相同。`logo.js` 除路径注释外相同。
- 画面：3、30、50、63、72.8、74、75.8 s 的帧与原片逐像素相同。9.5 s 的信纸帧只差纸面颗粒，PSNR 63.8 dB，因为原纹理的噪点没有固定种子，现在固定为 `-seed 1742`。
- 配乐与混音：输入同一份旁白时，`mix_voice.wav` 逐字节相同。
- **旁白不可逐字节复现**：Kokoro 的声码器带随机噪声，重跑 `tts` 每句时长会差几毫秒，最多一句差 80 毫秒，并会改写 `timeline.json`。画面节拍读的也是 `timeline.json`，所以重跑 `tts` 后要接着跑 `score`、`render`、`finish`，不要把旧画面和新旁白混用。只想复刻成片节奏时，保留已提交的 `timeline.json`。

本目录没有 `film.json`，书库的 `./tbook build films` 不会把它当作站点影片构建。
