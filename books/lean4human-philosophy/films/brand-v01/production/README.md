# Lean4Human 品牌片 v1 · 75 秒 · 制作源码

这是第一版（已被 `../../brand-v02/` 取代），按交付时的代码原样保留，只把素材和模型路径改成相对路径。v2 删掉了第 3 幕的量子物理例子，科技树改成立体镜头，落版换成克莱因—莫比乌斯曲面。仓库只放源码和海报；帧、音频和 MP4 在 `out/`，不入库。

v1 的台词和字卡写在代码里（`tts.py` 的 `LINES`、`post.py`、`timeline.py` 和各场景文件），没有单独的 `script.json`；v2 起剧本统一放在 `script.json`。`../storyboard.html` 是这一版的设计文档和可播放动态分镜。

## 成片由什么组成

```
timeline.py ──(统一时钟：秒 → 帧，24 fps)──┬──> blender/*.py ── Cycles 渲染 ──> out/frames/00000.png … 01799.png
                                          │
tts.py ── 语音模型 af_heart, 0.94x ─────────┼──> out/tts/vo00..12.wav + out/vo.json
                                          │
score.py ── 合成配乐与音效 + 旁白压低背景 ──┴──> out/mix.wav（-14 LUFS，峰值 ≤ -1.3 dBFS）
                                                     │
post.py ── 调色(泛光/暗角/颗粒) + 遮幅 + 字卡/字幕/来源标注 + 转场 ──> ffmpeg ──> 成片 MP4
```

| 幕 | 时间 | Blender 场景 | 内容 |
| --- | --- | --- | --- |
| 1 | 0–9 s | `blender/desk.py` | 夜里书桌，笔记本上的聊天窗口：把 AI 当打字机 |
| 2 | 9–24.4 s | `blender/tree.py` | 科技树生长，AI 节点爆发，镜头扎进“entanglement”前沿环 |
| 3 | 24.4–39 s | `blender/line.py` | 论文原文高亮 → 数值样本都在 2 以下 → 精确值 2.00034… → Lean 冻结声明卡 |
| 4 | 39–53 s | `blender/gate.py` | 百万个 AI 科学家连向一道门；门打开成徽标，彼此连成网 |
| 5 | 53–68 s | `blender/desk.py` | 同一张桌子：删掉“Summarize this paper.”，改问反例；真实产品页面；拉远成一片亮着的桌子 |
| 6 | 68–75 s | `blender/seal.py` | 光点落成金色徽章；“What is your AI doing tonight?”；落版 |

## 重建

环境与 v2 相同（见 `../../brand-v02/production/README.md` 的“准备环境”）：`$BLENDER` 是 Blender 5.3.1，`$PY` 是 `theme/film/setup.sh` 建的 venv 的 Python（另装 `pillow==13.0.0`）。第 1、5 幕桌上的论文纸和第 3 幕的论文页取自 arXiv:2410.15253v1 第 1 页和第 9 页，不入库，按下面的命令生成（PyMuPDF 2.2，300 dpi；与成片所用文件逐字节相同）：

```bash
curl -L -o assets/arxiv-2410.15253v1.pdf https://arxiv.org/pdf/2410.15253v1
```

```bash
echo "a6af1cf6c5f40d687b93289689c131e191e107b9e96a3b5016bab6d419434aac  assets/arxiv-2410.15253v1.pdf" | sha256sum -c
```

```bash
python3 -c "import pymupdf; d = pymupdf.open('assets/arxiv-2410.15253v1.pdf'); d[0].get_pixmap(dpi=300).save('assets/page1.png'); d[8].get_pixmap(dpi=300).save('assets/page9.png')"
```

以下命令都在本目录运行。

```bash
$PY tts.py
```

同样的文本和参数重跑 `tts.py`，音频不逐位相同（2026-12-16 实测：v1、v2 两版旁白文本、起点、音色、语速全部一致，每句时长与成片所用音频相差不超过 10 ms）。所以重建的混音和成片声音与交付版有细微差别；画面不受影响。

```bash
cd blender && $BLENDER -b --factory-startup --python render.py -- --act 1 --pct 100 --samples 16 --out ../out/frames
```

（`--act` 取 1–6；已有帧会跳过，`--force` 重渲；`--times a,b` 只渲指定秒数，用于抽查。）

```bash
$PY score.py
```

```bash
$PY post.py video out/lean4human-film.mp4 --audio out/mix.wav
```

## 9:16 竖版

竖版用同一套镜头原生渲染 1080×1920，不是从横版裁切放大。`vertical.py` 给每个镜头一个取景窗：

```
vertical.py ── 每个时刻的取景窗 (k, cx, cy) ──> render.py --vert ── 同一机位，竖向传感器 + 镜头平移 ──> out/frames-v/
                                                                                                        │
post.py --vert ── 无遮幅；字卡自动折行；字幕在 0.745H；来源/重演标注在左上 ─────────────────────────────┴──> 竖版 MP4
```

- `k`：取景窗高度是横版画面高度的几倍。`k = 1` 等于横版居中裁切；`k = 2` 宽高都放大一倍，横版画面外的部分由 Blender 补渲。
- `cx`、`cy`：窗口中心相对横版画面中心的偏移，单位分别是横版宽度和高度。
- 相邻两个关键点用平滑插值连接；相隔 0.02 s 的两个关键点就是硬切，只放在原片本来就切换的位置。
- 改取景前可以先用横版帧预览：按 `vertical.window(t)` 从横版帧里裁出对应窗口即可，`k ≤ 1` 时与竖版渲染一致。

```bash
cd blender && $BLENDER -b --factory-startup --python render.py -- --act 1 --pct 100 --samples 16 --vert --out ../out/frames-v
```

```bash
$PY post.py --vert video out/lean4human-film-9x16.mp4 --audio out/mix.wav
```

竖版与横版共用旁白、配乐和混音（`out/mix.wav`），字卡文字和出现时间相同。只有第 5 幕铭牌推近（61.3–63.3 s）的位置不同：重演角标加了深色底板，题目页标题滚过时从底板下穿过；“Anyone can try. Only proofs get in.” 放在角标和铭牌卡之间的暗区（0.235H），不压铭牌小字。

## 画面上的诚实边界

- 第 3 幕的论文页是 arXiv:2410.15253v1 第 9 页原图，高亮的是原句（“Further we conjecture that … by numerical results” 与 Conjecture 21）。
- 散点图标注为 “visualization · numerical samples”：点位是示意，不是论文数据。
- Lean 卡片只写锁文件里能核对的事实：声明路径、`theorem result : ¬ claim`、语句摘要与行号。没有写证明内容或公理情况。
- 精确最大值仍未知，画面写明“between 2.00034… and log₂5 ≈ 2.32”。
- 第 5 幕浏览器画面是 lean4human.org 真实页面截图，截掉了含工具厂商名的左栏和助手按钮。终端输出与题目铭牌上的 “@you” 是重演，画面角标写明 “Re-enactment · terminal output and name are illustrative”。
- 片中不出现任何模型或厂商名称，不出现融资或预算数字。
