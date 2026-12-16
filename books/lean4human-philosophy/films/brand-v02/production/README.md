# Lean4Human 品牌片 v2 · 制作源码

57.75 秒，Blender Cycles 实渲 + 本地语音合成旁白，横版 1920×1080 和竖版 1080×1920 两个版本，24 fps。仓库只放源码、剧本和海报；帧、音频和 MP4 都在 `out/`，不入库（`.gitignore`）。

v2 相对 v1（`../../brand-v01/`，75 秒）：删掉第 3 幕的具体研究例子；科技树改成立体结构，和“一百万个 AI 科学家”合成同一个 3D 空间里的连续镜头；落版 logo 换成主站的黑金克莱因—莫比乌斯曲面。

## 成片由什么组成

```
../script.json ── 中英文剧本：旁白、字卡、聊天、终端、里程碑、前沿题名及其时间（唯一来源）
      │
      ▼
timeline.py ── 读剧本 + 不带文字的动画节拍；统一时钟：秒 → 帧，24 fps
      │
      ├──> blender/render.py ── desk / cosmos / klein ── Cycles ──> out/frames2/00000.png … 01385.png
      │                          （--vert：同一机位按 vertical.py 取景）──> out/frames-v2/
      ├──> tts.py ── 语音模型 af_heart，0.94x ──> out/tts/vo00..09.wav + out/vo.json（每句实测时长）
      ├──> score.py ── 合成配乐与音效，旁白压低背景 ──> out/mix.wav（-14 LUFS，峰值 ≤ -1.3 dBFS）
      └──> post.py ── 调色（泛光/暗角/颗粒）+ 遮幅 + 字卡/字幕/标注 + 转场 ── ffmpeg ──> out/*.mp4
                 └── post.py timing ──> ../timing.tsv（逐条起止时间，旁白按实测时长）
```

改台词或字卡：只改 `../script.json`，再重跑受影响的步骤（改旁白要重跑 `tts.py`、`score.py`；改字卡只需 `post.py`；改聊天、终端、题名、里程碑要重渲对应的幕），最后 `post.py timing ../timing.tsv` 更新时间表。中文是剧本译文，成片只烧英文字幕。

| 幕 | 时间 | Blender 场景 | 内容 |
| --- | --- | --- | --- |
| 1 | 0–9 s | `blender/desk.py` | 夜里书桌，笔记本上的聊天窗口：把 AI 当打字机 |
| 2 | 9–35.75 s | `blender/cosmos.py` | 一个连续的 3D 镜头：古代根系 → 科技树向上生长（镜头随生长前沿盘旋上升）→ AI 节点后树冠爆开，外圈是没人到过的前沿 → 周围亮起成千上万个 AI 科学家 → 所有连线挤过一道门、只通向 4 个问题，其余问题熄灭 → 门被冲开，网络铺满整个前沿 |
| 5 | 35.75–50.75 s | `blender/desk.py` | 同一张桌子：删掉 “Summarize this paper.”，改问反例；真实产品页面；拉远成一片亮着的桌子 |
| 6 | 50.75–57.75 s | `blender/klein.py` | 光点落成黑金克莱因—莫比乌斯曲面并旋转；“What is your AI doing tonight?”；落版 |

幕号沿用 v1（v1 的第 3、4 幕在 v2 并入第 2 幕），帧号 = round(秒 × 24)。第 5 幕的时间都写成 `TL.A5 + 偏移`，和 v1 第 5 幕的画面一致（v1 时间减 17.25 秒，即 414 帧）。

落版 logo 用主站 `web/src/mathModels.ts` 里 `buildKlein` 的同一个曲面 F₈(u, v)：中心两条窄带（莫比乌斯核心）为金色，表皮按 8 段交替两种黑色，经线 1/6、1/4、3/4、5/6 处和 8 个截面画金线；表皮边缘加金色轮廓光，在黑底上看得清轮廓。

## 准备环境

- Blender 5.3.1（Linux x64，来自 download.blender.org，按官方 `blender-5.3.1.sha256` 核对摘要）。下文记作 `$BLENDER`。
- 语音模型和 Python 环境：在仓库根目录运行 `theme/film/setup.sh`，装到 `.cache/film/`（`FILM_CACHE` 可改位置，`KOKORO_MODEL_DIR` 可单独指定模型目录）。`post.py` 另需 Pillow：`.cache/film/venv/bin/pip install pillow==13.0.0`。下文记作 `$PY`。
- ffmpeg（带 libx264），字体 Inter / Inter Display（`/usr/share/fonts/opentype/inter/`）和 JetBrains Mono（`/usr/share/fonts/truetype/jetbrains-mono/`）。
- 第 1、5 幕桌上那张论文纸是 arXiv:2410.15253v1 第 1 页。论文不入库，按下面的命令生成 `assets/page1.png`（PyMuPDF 2.2，300 dpi；按此法生成的图与成片所用文件逐字节相同）：

```bash
curl -L -o assets/arxiv-2410.15253v1.pdf https://arxiv.org/pdf/2410.15253v1
```

```bash
echo "a6af1cf6c5f40d687b93289689c131e191e107b9e96a3b5016bab6d419434aac  assets/arxiv-2410.15253v1.pdf" | sha256sum -c
```

```bash
python3 -c "import pymupdf; pymupdf.open('assets/arxiv-2410.15253v1.pdf')[0].get_pixmap(dpi=300).save('assets/page1.png')"
```

`assets/tex-*.png` 是 lean4human.org 的页面截图，入库（见文末“画面上的诚实边界”）。

## 重建横版

以下命令都在本目录（`books/lean4human-philosophy/films/brand-v02/production/`）运行。

```bash
$PY tts.py
```

同样的文本和参数重跑 `tts.py`，音频不逐位相同（2026-12-16 实测：v1、v2 两版旁白文本、起点、音色、语速全部一致，每句时长与成片所用音频相差不超过 10 ms）。所以重建的混音和成片声音与交付版有细微差别；画面不受影响。

```bash
cd blender && $BLENDER -b --factory-startup --python render.py -- --act 1 --pct 100 --samples 16 --out ../out/frames2
```

（`--act` 依次取 1、2、5、6；已有帧会跳过，`--force` 重渲；`--times a,b` 只渲指定秒数，`--range t0:t1[:步长]` 只渲一段，用于抽查。2026-12-16 实测：4 核 CPU、16 采样，横版第 2 幕 642 帧用了 2 小时 25 分，约 14 秒一帧。）

```bash
$PY score.py
```

```bash
$PY post.py video out/lean4human-film-v2.mp4 --audio out/mix.wav
```

抽查单帧：`$PY post.py stills out/check 20.5,44.6,56.5`。

分享版（体积约为母版的三分之一）：

```bash
ffmpeg -y -i out/lean4human-film-v2.mp4 -c:v libx264 -preset slow -tune film -b:v 10M -maxrate 14M -bufsize 20M -pass 1 -an -f null /dev/null
```

```bash
ffmpeg -y -i out/lean4human-film-v2.mp4 -c:v libx264 -preset slow -tune film -b:v 10M -maxrate 14M -bufsize 20M -pass 2 -c:a aac -b:a 192k -movflags +faststart out/lean4human-film-v2-share.mp4
```

## 9:16 竖版

竖版用同一套镜头原生渲染 1080×1920，不是从横版裁切放大。`vertical.py` 给每个镜头一个取景窗：

```
vertical.py ── 每个时刻的取景窗 (k, cx, cy) ──> render.py --vert ── 同一机位，竖向传感器 + 镜头平移 ──> out/frames-v2/
                                                                                                        │
post.py --vert ── 无遮幅；字卡自动折行；字幕在 0.745H；来源/重演标注在左上 ─────────────────────────────┴──> 竖版 MP4
```

- `k`：取景窗高度是横版画面高度的几倍。`k = 1` 等于横版居中裁切；`k = 2` 宽高都放大一倍，横版画面外的部分由 Blender 补渲。
- `cx`、`cy`：窗口中心相对横版画面中心的偏移，单位分别是横版宽度和高度。
- 相邻两个关键点用平滑插值连接；相隔 0.02 s 的两个关键点就是硬切，只放在原片本来就切换的位置。
- 改取景前可以先用横版帧预览：按 `vertical.window(t)` 从横版帧里裁出对应窗口即可，`k ≤ 1` 时与竖版渲染一致。
- 第 2 幕：科技树上升时 `k = 1.8`、窗口下移（`cy = -0.2`），竖屏里能同时看到生长尖端和下面的树干；前沿和标签期间 `k = 2.0`、窗口上移（`cy = 0.15`），树冠居中；之后放宽到 `k = 2.1` 看光点、连线和门。
- 前沿标签：竖版窗口和横版不同，横版选的标签有一半落在竖屏外，所以 `--vert` 时 `pick_labels` 按竖版窗口另选节点，规则不变（互不重叠、不压枝干、不压年份和字卡），字号放大到 0.31（横版 0.25），以便手机上看清。竖版因此是 5 个标签，题材仍取自剧本的 `topics`。
- 交付的竖版里，第 1 幕和第 5 幕前段（35.75–44.04 s）复用了 v1 竖版帧（第 5 幕帧号减 414）；这两段的代码与 v1 相同，按本目录重渲得到同样的画面。

```bash
cd blender && $BLENDER -b --factory-startup --python render.py -- --act 1 --pct 100 --samples 16 --vert --out ../out/frames-v2
```

```bash
$PY post.py --vert video out/lean4human-film-v2-9x16.mp4 --audio out/mix.wav
```

竖版与横版共用旁白、配乐和混音（`out/mix.wav`），字卡文字和出现时间相同。只有第 5 幕铭牌推近（44.05–46.05 s）的位置不同：重演角标在左上，题目页标题滚过时从深色底板下穿过；“Anyone can try. Only proofs get in.” 放在角标和铭牌卡之间的暗区（0.235H），不压铭牌小字。

## 画面上的诚实边界

- v2 不再展示具体的研究例子；第 2 幕的科技树、前沿节点和光点都是示意。前沿节点上的标签只用数学和计算机方向的题材名（剧本 `topics`），由 `pick_labels` 在标签出现期间取 5 个时刻，按镜头的投影位置挑选，使标签互不重叠、不压枝干、不压年份和字卡；横版 6 个，竖版按竖屏窗口另选 5 个。
- 里程碑年份按公认的大致年代标注（印刷术约 1440、蒸汽机 1712、电网 1882、电子计算机 1945、互联网 1983、AI 2010 年代）。
- 第 5 幕浏览器画面是 lean4human.org 真实页面截图。技能页（`tex-agent-*.png`）截掉了含工具厂商名的左栏和助手按钮。题目页（`tex-problem.png`，2026-12-16 截取）是一道不需要物理背景的数论题：Erdős 与 Graham 提出的 “Must a consecutive pair of powerful numbers contain a square?”，在站上已被 Lean 否证。这道题的反例文献里早有（Golomb 1970：12167 = 23³ 与 12168 = 2³·3²·13²），题目页的参考文献也列了先前解答；铭牌原文写的是“本站首个验证通过的解答”，并注明是否更早被证明以文献为准，片中不说它是新发现。
- 终端输出与铭牌上的 “@you” 是重演：截图时把真实解题者的账号替换成 you，隐藏了验证日期、GitHub ID 和提交号。画面角标写明 “Re-enactment · terminal output and name are illustrative”，横竖版都垫了深色底板，不和网页文字叠在一起。
- 第 5 幕拉远镜头里，其他桌子屏幕上打字的小问题取自剧本 `desk_questions`，与 v1 相同。
- 片中不出现任何模型或厂商名称，不出现融资或预算数字。
