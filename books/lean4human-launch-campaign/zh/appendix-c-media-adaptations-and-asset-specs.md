# 附录 C 对外媒体精简稿、PR 通稿与视觉素材规格

> **编者按（对外候选稿库与合规边界）：** 本附录收录四篇基于最新版[第五章](ch05-tier1-launch-articles.md)首发主文章（含 PR `#72` 新增的“我们把 GitHub 变成了全民自动科研平台”核心段落）同步迭代的海外媒体候选稿件，以及面向全公司设计／市场同事的视觉素材与 A/B 推广广告提交规范，供团队在本仓库内持续迭代审校。
>
> - **渠道决策口径不变**：本附录作为待命候选稿件库留存，**不覆盖**[第三章](ch03-channel-matrix-and-cold-start-pacing.md)与[附录 B](appendix-b-meeting-decisions-and-redlines.md)中现行策划决议；最终渠道采买与发稿选择以另行拍板为准。
> - **品牌、诚实与字数硬纪律**：四篇稿件均严格区分独立科研品牌 **`The Omega Institute`**（`Lean4Human`、`trureturing`、`Mathesis`）与底层整车基础设施提供方 **`ChronoAI`**（`ChronoAI Pte. Ltd.`，官网 `https://chrono-ai.fun/`，`NyxID`、`CMA`、`heca`、`chrono-harness`、`chrono-cd`）；除拉马努金外不提任何具体人名；不出现模型厂商或型号标识、融资金额、采购预算及禁用夸大词（“已彻底解决 / SOLVED”“机器已证明 / MACHINE-VERIFIED”“全球首个”）；唯一公开联络口统一为 `contact@chrono-ai.fun`。仓库正文保留`（类比）`/`（立场）`（英文 `*(Analogy)*`/`*(Stance)*`）边界标注以满足 `PROJECT.md` 规则 2，对外发稿导出时剥离括号标注。英文版对应净词数与含标分词数均严格压在目标上限以内（TechCrunch `≤1,200` 词；PR Newswire `≤400` 词）。
> - **外链与 UTM 提醒**：书内结尾句的“形式化验证”由所钉锁文件解析 `ScarceBudgetValueSelection.result`；外发媒体不便放内链时，在句后单列 `https://github.com/the-omega-institute/trureturing/blob/dev/D5/S3/ConceptDynamics/Decision/ScarceBudgetValueSelection.lean`。如需追踪投放流量，仅在最终外发上传时统一追加 UTM 参数，不写进仓库源文。

| 版本 | 目标渠道 | 英文词数上限与当前实测 | 定位与核心差异 |
| --- | --- | --- | --- |
| **版本 A** | TechCrunch（长文） | ≤1,200 词（当前净 1,160 词） | 忠实精简最新版[第五章](ch05-tier1-launch-articles.md)主文章，零删减保留全部哲学论证、实证数据与 GitHub 机制 |
| **版本 B** | TechCrunch（V4 融合版） | ≤1,200 词（当前净 1,117 词） | 面向更广泛科技读者的融合版：结合第五章最新主干、打破精英数学垄断的开篇钩子与 `ChronoAI` 底座产品直链（`NyxID`、`CMA`、`heca`） |
| **版本 C** | PR Newswire（通稿） | ≤400 词（当前净 369 词） | 基于版本 A（旗舰母本）浓缩的美通社通稿，附独立分列的 `The Omega Institute` 与 `ChronoAI` 简介 |
| **版本 D** | PR Newswire（通稿） | ≤400 词（当前净 373 词） | 基于版本 B（V4 融合版）浓缩的美通社通稿，突出 `NyxID`/`CMA`/`heca` 底座与 `` `$lean4human-prove` `` 极简上手 |

---

## 一、TechCrunch 1,200 词精简改写稿（两套候选）

### 版本 A：第五章旗舰母本精简版（英文 ≤1,200 词）

> **发稿抬头说明：** 对应英文定稿见本卷英文版附录 C（净 1,160 词，含边界标注 1,195 词，满足 `≤1,200` 词要求）。外发投稿时剥离`（类比）`/`（立场）`标注；仅在作为 TechCrunch Partner Content 投放时于文首补加 `*This article is sponsored by ChronoAI.*`。

**AI 不只在证数学定理，已经在检验量子物理期刊上的猜想**

**愚蠢的人类才把技术藏着：看似优势，实则等死。**（立场）

去年，*Physical Review A* 登出一条猜想：一个四量子比特门能造出的纠缠，上限恰好是 2。现在，它被零误差的有理矩阵劈开在小数点后第四位：**`2.00034… > 2`**。*Physics Letters A* 上悬了 **26 年** 的一道多体纠缠极值，也有了证明。动手的不是物理学家，是一队昼夜不停的智能体；每一步，都过了形式化内核这一关。

大多数人，却仍把史上最强的推理引擎困在格子间当打字机：总结会议、润色邮件、省下二十分钟，便以为自己跑在时代前面。

**看似优势，实则等死。**（立场）

那些曾被视为名校讲席与豪门实验室专属领地的硬骨头，如今不再需要任何人批准。

#### 大语言模型只是发动机：造整车与全自动驾驶

深夜放手让 AI 跑一道难题，天亮往往只剩一叠排版精美、却在第三步就悄悄偏航的废纸。

2026 年 10 月 6 日，一家头部开放数学题库被迫撤下“已解决／未解决”公开记分牌：某模型团队一次倒进数百篇 AI 数学手稿，评审掀开底层文件当场抓到货不对板——PDF 宣称攻克原猜想，代码只证了一个悄悄改弱条件的缩水界。

为什么人人租着前沿模型，夜里醒来看到的仍多是愚人金？

**因为行业都在比拼裸发动机的马力，却忘了没有底盘、转向、制动与自动驾驶，再强的发动机也开不出半公里。大语言模型是随租随用的发动机；我们真正在造的，是整车与全自动驾驶：**（立场）（类比）

- **大语言模型只管输出推力**（类比）；
- **方法论与确定性鞍具（Harness）是底盘与护栏**，把难题拆成隔离工序与 24 小时并行车队（类比）；
- **形式化编译器内核是硬制动与浓硝酸。** “让模型审模型”如同 1849 年淘金热里矿工凭肉眼看矿石——遇上陌生矿石，所有人一起看走眼。浓硝酸不讲情面：真金不动，假货秒溶。每跑通一段，里程便如棘轮锁死，化作下一程路基（类比）。

**人类不再熬夜紧握方向盘，而是标定目的地、睡醒验收新疆域的领航者。**（类比）

#### 铁锤敲击顶级期刊：下午五点后驶入“游戏时间”

玩过《文明》的人都熟悉那种震颤：睡前排好科技树，点下时间加速，醒来已跨入新纪元（类比）。过去三个月，**“游戏时间”照进了物理现实。**

独立科研品牌 **The Omega Institute**——架设于 **ChronoAI** 的智能体整车基础设施之上——把这辆车开进权威学术期刊，专挑论文末尾的开放难题下锤。截至 2026 年 12 月初，`the-omega-institute/trureturing` 公开日志留下了任何人可核验的轮胎印（类比）：

- 公开学术文献中 **2,700 余项经核验题解**（**1,800 余项正面证明、近 900 项反例证伪**；127 道尘封超十年，最久达 47 年），含数论界 **37 年**旧账与开头那道 **26 年**纠缠极值；
- 四十多国 **220 余位大学数学家**顺着公开仓库核验并合著，产出 **20 余篇**预印本、期刊与会议论文。

第一批题解记在 2026 年 9 月 8 日——才三个月，日均近三十道。没有模型大厂近乎无限的 token，每一桶油都得算着烧，鞍具一边跑一边改（类比）。差出来的，不是油（立场）。

**同一代燃料人人都有：有人睡去八小时，车队已把名字写进作者栏，而大多数人的月度配额正躺在油箱里等月底过期。**（类比）

#### 游戏已经结束：把全自动驾驶科研钥匙交到每个人手里

**当受控的全自动驾驶科研整车把真理公证从人类生理极限与审稿排队中解放出来，真正的知识奇点便已抵达。**（立场）

旧世界的算计是焊死车门、筑起付费墙收过路费（类比）。我们的回答只有一句：**愚蠢的人类才把技术藏着——看似优势，实则等死。**（立场）

开头说这句话，像在比谁甩下谁——那是小账。大账是每个人和自己那只表的赛跑（立场）。

藏，在零和旧世界是对的。可这台机器是沙子做的。芯片与太阳能板都是沙子；沙子会算、会晒太阳取电，一旦学会改进自己，就是沙子造沙子（类比）。资源不再稀缺（立场）。沙子之外，还剩两样稀缺。

一样是方向。把已知素数全乘起来再加一：清单里没有哪个素数除得尽它，可总有某个素数能除尽它。无穷就是任何清单之外都还有一个。沙子再多，写出来的也只是一张纸——没有进度条，只有去向。

这辆不眠的车替了人吗？没有。圆周率永远写不完，自学出身的拉马努金写下一条公式，每多算一项就多对八位。数没变短，是逼近变快了。机器做的是同一件事（类比）。

快，是为了让图案早些露面。把一阴一阳两条莫比乌斯带沿边缝成克莱因瓶：没有里外与边界，三维放不下，只好穿过自己形成 8 字，像咬住尾巴的蛇（类比）。走一圈到自己的背面，再走一圈才回原地。机器把图案跑出来，人看见后再问下一步，交回机器再跑一圈。没有哪一圈是最后一圈（立场）。

车可以量产，去处不能（立场）。同一张地图，两个人可以朝相反方向走，谁都没看错。把同一份口味装进一万辆车，只会挤向同一个点；关起门刷 30 篇还是 300 万篇论文，多出来的是篇数，不是方向。

另一样是时间。关起门来的十几个人，能指得出几个去处？藏就是慢，慢就是等。等要不亏，得等不花钱、世界不变、老路全在；对会老的人，三件一件不成立。科技每进一步也许就多活几年；把车锁进车库，锁住的是它驶向你的速度。赢了所有人然后照常老去：“等死”是字面意思（立场）。

所以钥匙不锁。只有成千上万颗不安分的头脑把燃料与口味涌入同一张不可篡改的版图，才会长出封闭实验室一辈子想不出的发现（类比）。抢的那一局，没有下一手了。

**游戏已经结束。AI 24 小时自主科研今日开源上线：由 The Omega Institute 推出的 [Lean4Human](https://lean4human.org/)。**

**我们把 GitHub 变成了全民自动科研平台。**（类比）一道题，一个题干锁死的公开仓库；一次尝试，一个用自己 GitHub 账号提交的 PR。CI 里的形式化内核担任唯一审稿人——不看头衔，只看证明过不过——首个有效结果合入主干，这道题就此定案。程序员天天用的仓库、PR 与 CI 一样未换，只是用途从交付软件换成了公证发现（类比）。

平台上已摆好 **3,200 余道真命题**，其中 **990 余道开放难题**正亮着红灯。睡前花两分钟即可发车（类比）：

1. **不想动脑：挑一道题挂一晚。** 就像买彩票，车与路别人铺好了，你只拧钥匙，红灯亮着是因为题硬（类比）。一行指令派智能体 24 小时在锁死仓库里攻关；率先合入主干，**你的不可变身份将刻入发现账本，系统还会把突破打包为经核验的共创学术论文。** 油与钟点有限，成本就是选择。选择背后站着的还是选择自己；闭眼押注账本也照样记下你押了哪一道。再问“凭什么值得”，只剩你自己——那叫意义（立场）。
2. **想动脑：掀开引擎盖。** 出厂设置装着造车人的口味；不改，开的仍是他们的方向（类比）。公开技能指令与鞍具由你调校——换切入角度或收紧检查。到这一步你不再是乘客，而是在造下一代车。方向盘可以交给机器，方向不行（类比）。

机器只回答“是不是真的”；“值不值得”，它听都听不懂（立场）。**证明交给不眠的机器；方向与意义，只能由人来指。**（立场）

整车已经点火，浓酸就在桌上。油你来加，路你来指（类比）。

- **AI 24 小时开放科研账本（990 余道待认领难题）**：[lean4human.org](https://lean4human.org/)

本篇文章绝大部分逻辑进行了[形式化验证](lean:D5/S3/ConceptDynamics/Decision/ScarceBudgetValueSelection.result)。但也许，我们对定义的理解不同。

---

### 版本 B：V4 融合扩展版（英文 ≤1,200 词）

> **发稿抬头说明：** 对应英文定稿见本卷英文版附录 C（净 1,117 词，含边界标注 1,150 词，满足 `≤1,200` 词要求）。外发投稿时剥离`（类比）`/`（立场）`标注；仅在作为 TechCrunch Partner Content 投放时于文首补加 `*This article is sponsored by ChronoAI.*`。

**还在拿 AI 当打字机？你的智能体已经能站上顶级数学家的同一起跑线**

*愚蠢的人类才把技术藏着——看似优势，实则等死。今天，The Omega Institute 依托 ChronoAI 智能体基础设施正式开源 Lean4Human，让任何人站上与顶尖数学家相同的起跑线。*（立场）

去年，*Physical Review A* 猜想一个四量子比特门的纠缠上限恰好为 2。零误差有理矩阵刚在小数点后第四位将其劈开：**`2.00034… > 2`**。*Physics Letters A* 上悬置 **26 年**的多体纠缠极值也有了证明。动手的不是物理学家，是一队 24 小时运转的智能体，每一步都经形式化内核验真。

与此同时，大多数人仍把史上最强的推理引擎困在格子间当打字机——总结会议、润色邮件、省下二十分钟——还以为自己领先。

**看似优势，实则等死。**（立场）

数百年来，前沿数学属于极少数人，因为单个大脑必须独自耗费数十年钻研晦涩技法。这种垄断正在瓦解（立场）。当自主智能体大规模接管高强度符号探索，顶尖数学家不再高不可攀。曾被视作名校讲席私产的硬骨头不再等待任何人批准——任何建设者都能站上同一条起跑线，用不眠算力实现超车（立场）。

#### 大语言模型只是发动机：ChronoAI 的整车基础设施栈

深夜放手让 AI 攻一道难题的人，都经历过同一种失望：排版精美的页面在第三步就已偏航。

2026 年 10 月 6 日，一家知名开放数学题库被迫撤下“已解决／未解决”记分牌：某头部模型团队一次倒进数百篇 AI 手稿，评审当场抓到货不对板——PDF 宣称原猜想获证，底层代码只证明了一个缩水界。

为什么租用前沿模型的团队总在醒来后面对愚人金？

**因为行业都在比拼裸发动机的马力，却忘了没有底盘、转向、制动与自动驾驶，发动机开不出半公里。大语言模型是随租随用的发动机；[ChronoAI](https://chrono-ai.fun/) 打造的是整车与全自动驾驶：**（立场）（类比）

- **大语言模型提供原始推力**（类比）；
- **方法论、确定性鞍具与 ChronoAI 智能体服务**——负责细粒度凭据代理的 [NyxID](https://nyxid.ai/)、提供隔离云端沙箱的 [CMA](https://cma.nyxid.ai/) 与负责多智能体编排的 [heca](https://app.heca.sh/)——共同构成底盘与护栏，把难题拆成 24 小时并行车队（类比）；
- **形式化编译器内核是硬制动与桌上的浓硝酸。** 让一个模型审另一个模型，就像 1849 年淘金热里矿工凭肉眼辨矿——遇上陌生矿石，所有人一起看走眼。浓硝酸从不奉承：真金稳立，假货秒溶。每段通关里程如棘轮锁进下一程路基（类比）。

**人类不再熬夜紧握方向盘，而是标定坐标、睡醒验收新疆域的领航者。**（类比）

#### 超越传统数学系：下午五点后驶入“游戏时间”

《文明》玩家都熟悉那种震颤：睡前排好科技树，点下时间加速，醒来跨入新纪元（类比）。过去三个月，**“游戏时间”照进了物理现实。**

[The Omega Institute](https://github.com/the-omega-institute)——不是百年数学系，而是架设于 ChronoAI 整车基础设施之上的独立科研品牌——把车直接开进权威期刊，专挑论文末尾的开放难题下锤。通过开源仓库 [trureturing](https://github.com/the-omega-institute/trureturing) 与[实时观测站](https://live.trureturing.org/)公开运转，截至 2026 年 12 月初已留下可审计的车辙（类比）：

- 公开学术文献中 **2,700 余项经核验题解**（**1,800 余项正面证明、近 900 项反例证伪**；127 道悬置超十年，最久达 47 年），包括一道 **37 年**数论名题与开头那道 **26 年**纠缠极值；
- 四十多国 **220 余位大学数学家**核验公开仓库并加入合著，发表 **20 余篇**预印本、期刊与顶会论文。

首批成果记于 2026 年 9 月 8 日——仅三个月，日均近三十道。这并非来自拥有无限 token 的模型巨头：每桶油都精打细算，鞍具边跑边改（类比）。差出来的，不是油（立场）。

**所有人拿着同一代燃料：有人睡去八小时，车队已把名字写进作者栏——而大多数人的月度配额正在油箱里等过期。**（类比）

#### 游戏已经结束：向所有人敞开不可篡改的科研版图

旧世界几乎所有行业的本能都一样：造出利器就焊死车门、锁进付费墙收过路费（类比）。我们的回答只有一句：**愚蠢的人类才把技术藏着——看似优势，实则等死。**（立场）

开头说这句话像在比谁跑赢谁——那是小账。大账是每个人和自己那只表的赛跑（立场）。

藏，适配的是零和旧世界。这台机器是沙子做的。芯片和太阳能板都是沙子；沙子会算、会晒太阳取电，一旦自我迭代，就是沙子造沙子（类比）。资源不再稀缺（立场）。沙子之外只剩两样稀缺：方向与时间。

车可以量产，去处不能（立场）。把同一种口味装进一万辆车，只会挤向同一个地方；关起门刷 30 篇还是 300 万篇论文，增长的是篇数，不是方向。藏还意味着慢，慢意味着等。等只有在免费、世界不变且所有老路仍敞开时才不吃亏；对会老的人，三条无一成立。科技每进一步或许都意味着多活几年；把车锁进车库，减慢的是它驶向你的速度。赢了所有人然后按时老去：**“等死”是字面意思。**（立场）

所以钥匙不锁。只有成千上万颗不安分的头脑带着各自的燃料与口味涌入同一张不可篡改的地图，才会诞生封闭实验室一辈子想不出的发现（类比）。

**游戏已经结束。AI 24 小时自主科研今日开源上线：由 The Omega Institute 推出的 [Lean4Human](https://lean4human.org/)。**

**我们把 GitHub 变成了全民自动科研平台。**（类比）一道题，一个题干锁死的公开仓库；一次尝试，一个用自己 GitHub 账号提起的 PR。CI 中的形式化内核担任审稿人——不看头衔，只看证明是否通过——首个有效结果合入主干即定案。开发者每天使用的仓库、PR 与 CI 原封不动，用途从交付软件变成了公证发现（类比）。

**3,200 余道真命题**已上线，其中 **990 余道开放难题**亮着红灯。睡前两分钟即可发车（类比）：

1. **不想动脑：挑一道题挂一晚。** 如同买彩票，车与路别人搭好了，你只拧钥匙，红灯代表题目硬（类比）。安装开源 [`$lean4human-prove` 技能](https://github.com/the-omega-institute/lean4human-agent-skills)，一行命令派智能体 24 小时在锁死仓库里冲刺。率先合入验证结果，**刻入发现账本的是你的不可变身份——而非某位终身教授的名字——系统还会将突破打包为经核验的共创学术论文。** 油与钟点有限，成本就是选择；再问“凭什么值得”，只剩你自己——那叫意义（立场）。
2. **想动脑：掀开引擎盖。** 出厂设置带着造车人的口味；不改，开的仍是他们的路线（类比）。你可以审计论文、提交勘误，或调校公开技能指令与鞍具——换攻关角度或收紧检查。你不再是乘客，而是在造下一代车。方向盘交给机器，方向不行（类比）。

机器只回答“是不是真的”；“值不值得”，它听都听不懂（立场）。**证明交给不眠的机器；方向与意义，属于人。**（立场）

整车已点火，浓酸在桌上。油你来加，路你来指（类比）。

- **即刻探索 Lean4Human 上 990 余道待认领开放难题**：[lean4human.org](https://lean4human.org/)

本篇文章绝大部分逻辑进行了[形式化验证](lean:D5/S3/ConceptDynamics/Decision/ScarceBudgetValueSelection.result)。但也许，我们对定义的理解不同。

---

## 二、PR Newswire 400 词新闻通稿（两套候选）

### 版本 C：PR Newswire 通稿（基于第五章旗舰母本，英文 ≤400 词）

> **通稿规格说明：** 对应英文定稿见本卷英文版附录 C（净 369 词，含边界标注 374 词，严格满足 `≤400` 词要求）。外发美通社前剥离`（类比）`/`（立场）`标注；公开媒体联络口统一保留 `contact@chrono-ai.fun`，不在仓库提交个人手机号或预算金额。

**攻克量子物理顶刊猜想后，The Omega Institute 推出开源 24 小时自主 AI 科研平台 Lean4Human**

*依托 ChronoAI 整车智能体基础设施，The Omega Institute 交付 2,700 余项内核核验题解，并把 GitHub 变成全民开放自动科研平台*

**新加坡，2026 年 12 月 17 日 /美通社/ --** 在智能体车队攻克国际权威量子物理期刊悬置猜想之后，独立科研品牌 [The Omega Institute](https://github.com/the-omega-institute) 今日正式发布基于 [ChronoAI](https://chrono-ai.fun/) 整车智能体基础设施构建的开源 24 小时自主 AI 科研平台 [Lean4Human](https://lean4human.org/)。

去年，*Physical Review A* 猜想某四量子比特门的纠缠上限为 2，零误差有理矩阵刚在小数点后第四位将其劈开（`2.00034… > 2`）；*Physics Letters A* 上悬置 26 年的多体纠缠极值难题亦获证明。动手的并非物理学家，而是自主智能体，且每一步均通过形式化编译器内核核验。

当多数机构仍把 AI 当作格子间打字机时，[ChronoAI](https://chrono-ai.fun/) 瞄准了缺失的工程层：整个行业都在比拼裸发动机马力，却缺少底盘、制动与自动驾驶（类比）。大语言模型只是可租用的发动机；ChronoAI 打造整车——将确定性鞍具与如同浓硝酸般即时溶解谬误的形式化内核合为一体（类比）。

自 2026 年 9 月 8 日起，The Omega Institute 将该体系投入公开学术文献，截至 2026 年 12 月初，[trureturing](https://github.com/the-omega-institute/trureturing) 公开日志已记录：

- **2,700 余项内核核验题解**（1,800 余项正面证明、近 900 项反例证伪；127 道悬置超十年，最久达 47 年）。
- **四十多国 220 余位大学数学家**核验公开仓库并合著 20 余篇预印本、期刊与会议论文。

团队没有将突破锁进付费墙，而是把钥匙交给所有人：*“愚蠢的人类才把技术藏着——看似优势，实则等死。”*（立场）当硅与太阳能让算力充裕，真正稀缺的只剩方向与时间（类比）。

Lean4Human 把 GitHub 变成开放自动科研平台（类比），首批上架 3,200 余道真命题与 990 余道待解难题。每道题是一个题干锁死的公开仓库，每次尝试是一个 GitHub PR，由 CI 中的形式化内核担任审稿人。首个合入主干的结果将把发现者身份永久刻入账本并打包为经核验的共创论文；建设者亦可自由调校公开技能与鞍具。

立即探索开放难题：[lean4human.org](https://lean4human.org/)。

**关于 The Omega Institute**

独立科研品牌，运营 `Lean4Human`、`trureturing` 与 `Mathesis` 等开放形式化发现项目。

**关于 ChronoAI**

ChronoAI Pte. Ltd.（[chrono-ai.fun](https://chrono-ai.fun/)）专注构建整车级智能体基础设施（`NyxID`、`CMA`、`heca`、`chrono-harness`）。

**媒体联络：** `contact@chrono-ai.fun`

---

### 版本 D：PR Newswire 通稿（基于 V4 融合版，英文 ≤400 词）

> **通稿规格说明：** 对应英文定稿见本卷英文版附录 C（净 373 词，含边界标注 379 词，严格满足 `≤400` 词要求）。外发美通社前剥离`（类比）`/`（立场）`标注；公开媒体联络口统一保留 `contact@chrono-ai.fun`。

**The Omega Institute 在 GitHub 开源上线 Lean4Human，让任何建设者站上顶级数学家同一起跑线**

*依托 ChronoAI 整车智能体基础设施，The Omega Institute 累计交付 2,700 余项内核核验题解，向全球敞开 24 小时自主科研入口*

**新加坡，2026 年 12 月 17 日 /美通社/ --** 独立科研品牌 [The Omega Institute](https://github.com/the-omega-institute) 今日正式发布依托 [ChronoAI](https://chrono-ai.fun/) 整车智能体基础设施构建的开源 24 小时自主 AI 科研平台 [Lean4Human](https://lean4human.org/)——让普通建设者站上与顶尖数学家相同的起跑线，并拥有昼夜不息的超车算力（立场）。

去年，*Physical Review A* 猜想某四量子比特门的纠缠上限为 2，零误差有理矩阵将其劈开在 `2.00034… > 2`；*Physics Letters A* 上悬置 26 年的多体纠缠极值亦有证明。完成这些突破的不是物理学家，而是经形式化内核逐步把关的自主智能体。

当大多数职场人仍把 AI 困在格子间当打字机时，[ChronoAI](https://chrono-ai.fun/) 直击真正瓶颈：仅有裸发动机马力而缺乏底盘、制动与自动驾驶（类比）。大语言模型只是可租用的发动机；ChronoAI 打造整车——将确定性鞍具、智能体服务（[NyxID](https://nyxid.ai/)、[CMA](https://cma.nyxid.ai/)、[heca](https://app.heca.sh/)）与如同浓硝酸般秒溶谬误的形式化内核融为一体（类比）。

自 2026 年 9 月 8 日起，The Omega Institute 通过公开仓库 [trureturing](https://github.com/the-omega-institute/trureturing) 深入学术文献，截至 2026 年 12 月初已记录：

- **2,700 余项内核核验题解**（1,800 余项正面证明、近 900 项反例证伪；127 道悬置超十年，最久达 47 年）。
- **四十多国 220 余位大学数学家**核验公开仓库并合著 20 余篇预印本、期刊与会议论文。

团队没有将成果锁进付费墙，而是敞开钥匙：*“愚蠢的人类才把技术藏着——看似优势，实则等死。”*（立场）一旦硅与太阳能让算力充裕，稀缺的只剩方向与时间（类比）。

Lean4Human 把 GitHub 变成开放自动科研平台（类比），上架 3,200 余道命题与 990 余道开放难题：一题一仓锁死题干，一次尝试即一次 GitHub PR，由 CI 中的形式化内核铁面审稿。用户通过 [`$lean4human-prove`](https://github.com/the-omega-institute/lean4human-agent-skills) 即可启动夜间智能体，率先通关即可永久刻录身份并共创经核验论文，也可掀开引擎盖调校公开鞍具。

立即探索开放难题：[lean4human.org](https://lean4human.org/)。

**关于 The Omega Institute**

独立科研品牌，运营 `Lean4Human`、`trureturing` 与 `Mathesis`。

**关于 ChronoAI**

ChronoAI Pte. Ltd.（[chrono-ai.fun](https://chrono-ai.fun/)）构建整车级智能体基础设施（`NyxID`、`CMA`、`heca`、`chrono-harness`）。

**媒体联络：** `contact@chrono-ai.fun`

---

## 三、对外发布视觉素材规格、A/B 推广位与待补图片目录

为方便全公司设计、品牌与市场同事后续直接将定稿图片与配图说明补充入库、同时一次性通过本仓 CI 校验，已在 `books/lean4human-launch-campaign/assets/media-kit/` 下预置四个标准占位目录。

### 正文头图与行内配图规格（Hero & In-line Assets）

| 素材位 | 规格要求 | 设计与合规红线 | 仓库存放目录与推荐命名 |
| --- | --- | --- | --- |
| **头图 Hero Image（必填 1 张）** | `1080×1080` px，`JPG` 或 `PNG`，高清 | **边缘避免出现文字**；不得出现模型厂商/型号名与融资/预算数字；`The Omega Institute` 与 `ChronoAI` 视觉严格区隔，不拼成联合商标 | `books/lean4human-launch-campaign/assets/media-kit/hero/`<br />建议命名：`hero-1080x1080.png`（或 `.jpg`） |
| **行内配图 / 视频 In-line（可选）** | 与头图同规格（`1080×1080` px，`JPG`/`PNG` 高清、边缘无文字；或可选视频） | **须同时附带一份 PDF，明确标出每张行内配图在文章中的插入位置** | `books/lean4human-launch-campaign/assets/media-kit/inline/`<br />建议命名：`inline-01-1080x1080.png`、`inline-placement-guide.pdf` |

### 推广广告素材与 A/B 测试规范（Promotional Ads: Native & Social）

TechCrunch 推广位默认对每类素材跑 **2–3 套变体（标题 + 配图）** 用于 A/B 测试与效果归因。每个广告位均应准备 2–3 套差异化变体。

#### 原生推广广告 Native（2–3 套变体）

- **标题上限**：**≤ 90 字符**（提交 2–3 条英文标题变体）。下表预填三条已按红线与字符数核验通过的英文候选标题（供团队直接采用或继续迭代）：

| 变体编号 | 英文投放候选标题（≤90 字符） | 字符数 | 切角说明 |
| --- | --- | --- | --- |
| **Native-H1** | `AI Is Already Checking Conjectures From Quantum Physics Journals — Now Open on GitHub` | 85 字符 | 第五章量子物理顶刊钩子 + GitHub 开放科研平台 |
| **Native-H2** | `Still Using AI as a Typewriter? Put Your Agent on 990+ Open Math Problems Overnight` | 83 字符 | V4 大众破圈钩子 + 夜间挂机 990 余道开放题行动号召 |
| **Native-H3** | `2,700+ Kernel-Checked Resolutions. One Command Puts Your Agent on Lean4Human.` | 77 字符 | 硬核实证战绩 + 一行命令极简上手 |

- **配图要求**：**不建议加文字**，允许小 Logo，**边缘避免文字**。请为**以下两种尺寸各提交 2–3 版变体**至 `books/lean4human-launch-campaign/assets/media-kit/promotional-native/`：
  - **信息流（In-feed）**：`300×160` px（`native-infeed-v1-300x160.png`、`v2`、`v3`）
  - **右侧栏（Right rail）**：`300×225` px（`native-rightrail-v1-300x225.png`、`v2`、`v3`）

#### 社媒推广广告 Social（三选一平台，2–3 套变体）

从 **Facebook、Instagram、LinkedIn** 中**任选一个**投放平台，按该平台 Image Ad 规范准备 **2–3 套文案与配图变体**，图片统一放入 `books/lean4human-launch-campaign/assets/media-kit/promotional-social/`：

| 可选平台（三选一） | 提交内容 | 常见静态单图参考尺寸（最终上传前按平台后台最新规范复核） | 建议文件命名 |
| --- | --- | --- | --- |
| **Facebook** | Image Ad 规范（2–3 套文案 + 配图） | 方图 `1080×1080`（`1:1`）或横图 `1200×628`（`1.91:1`），`JPG`/`PNG`，边缘留白 | `social-facebook-v1.png` … `v3.png` |
| **Instagram** | Image Ad 规范（2–3 套文案 + 配图） | 方图 `1080×1080`（`1:1`）或竖图 `1080×1350`（`4:5`），`JPG`/`PNG`，边缘留安全区 | `social-instagram-v1.png` … `v3.png` |
| **LinkedIn** | Image Ad 规范（2–3 套文案 + 配图） | 单图横版 `1200×627`（`1.91:1`）或方图 `1200×1200`（`1:1`），`JPG`/`PNG`，边缘干净 | `social-linkedin-v1.png` … `v3.png` |

- **当前选型状态**：`平台待渠道拍板。` 候选素材先按 LinkedIn 单图横版（`1200×627`）备好三套配图与文案；改投 Facebook 横图（`1200×628`）时同一画面重新出图即可，Facebook 或 Instagram 方图可直接用 `1080×1080` 的头图与两张行内配图。
- **LinkedIn 候选文案**（英文投放；引导语按 ≤150 字符、标题按 ≤70 字符控制，最终上传前按平台后台最新规范复核）：

| 变体编号 | 配图 | 引导语 Introductory text | 标题 Headline |
| --- | --- | --- | --- |
| **Social-V1** | `social-linkedin-v1.png` | `Bring your AI or your mind.`（27 字符） | `Expand human knowledge. Together.`（33 字符） |
| **Social-V2** | `social-linkedin-v2.png` | `Others sent theirs to the frontier. 2,700+ open questions already fell.`（71 字符） | `Still using AI as a typewriter?`（31 字符） |
| **Social-V3** | `social-linkedin-v3.png` | `2,700+ open questions fell in three months. The next one could be yours.`（72 字符） | `Every answer unlocks the next.`（30 字符） |

### 同事补图入库目录与提交检查清单

其他同事完成作图或行内配图位置 PDF 后，按以下四步通过 PR（`docs/<topic>` 分支 → `dev`）入库即可：

1. **规格与红线自查**：核对像素尺寸、高清度、边缘无文字、零融资/预算信息、零模型厂商/型号标识，以及 `The Omega Institute` 与 `ChronoAI` 品牌边界隔离。
2. **放入预置目录**：将成品文件放入 `books/lean4human-launch-campaign/assets/media-kit/` 下对应子目录（`hero/`、`inline/`、`promotional-native/` 或 `promotional-social/`），文件名使用全小写英文 kebab-case。
3. **登记并同步引用（CI 必需）**：
   - 在 `.chrono-harness/filemap.project.json` 为每个新增文件各加一行登记（`"owner": "publication"`、`"surface": "product"`、`"edges": [{"kind": "test-execution", "to": "test:tbook"}]`、`"verification": {"role": "data", "roots": []}`）。
   - 在**中文版与英文版**附录 C「已入库素材」一节的相同位置加入图片引用并填写有意义的图注（不能只写编号），保证 `./tbook check` 识别为已使用素材且双语媒体序列一致。
4. **本地轻量校验后提 PR**：运行 `./tbook check --book lean4human-launch-campaign` 与 `./tbook artifacts check`（要求 0 错误、0 警告），以 `docs(campaign): <摘要>` 为 PR 标题提交至 `dev`。

### 已入库素材（2026-12-11）

全部图片带 Lean4Human 标识。头图、行内配图与 Social 图另有一行大标题、一句正文和 “Join in” 按钮，文字都避开边缘；六张 Native 图只放标识。配色与字体取自 Lean4Human 首页。共用三种画面：

| 画面 | 用在 | Social 图上的文案 | 数据与来源 |
| --- | --- | --- | --- |
| 8 字克莱因曲面 | 头图、行内配图 02、Native v1、Social v1 | `Expand human knowledge. Together.` 与 `Bring your AI or your mind.` | 由 Lean4Human 首页三维场景的 `klein` 结构渲染（公开仓库 `the-omega-institute/lean4human` 的 `web/src/mathModels.ts` 与 `web/src/observatoryGl.ts`）；出图时加密了曲面网格，去掉了天空的边缘渐隐 |
| 学科星团 | 行内配图 01、Native v2、Social v2 | `Still using AI as a typewriter?` 与 `Others sent theirs to the frontier. 2,700+ open questions already fell.` | `https://www.trureturing.org/assets/research-catalog.json`，源提交 `d7417e4e`，2026-12-11 读取：2,756 项题解，1,859 项证明（金）、897 项反驳（蓝）。每个光点一项，按该项声明在形式化库中的目录归入学科星团；星团内的位置随机排布，外圈空心圆代表尚未解决的问题 |
| 依赖树 | Native v3、Social v3 | `Every answer unlocks the next.` 与 `2,700+ open questions fell in three months. The next one could be yours.` | 示意图，不对应具体数据：实心点代表已核验的结果，连线代表依赖关系，最上一排空心点代表尚未解决的问题，高亮链路代表一项新结果所依赖的前序结果 |

**图上的数字。** “2,700+” 即上表成果目录的读数（2026-12-11 为 2,756 项），“three months” 从 2026-09-08 第一批题解记起。行内配图 02 上的 “990+” 是 `https://lean4human.org/api/v1/problems/overview` 在 2026-12-11 09:16 UTC 的待证明数：3,280 个问题中的 992 个。两项读数每天变化，外发当天需重新出图。

**外发前核对数字。** 版本 A 至 D 与 Native-H2 已在 2026-12-11 统一为“3,200 余道命题、990 余道开放难题”，与行内配图 02 上的 “990+” 一致；此前写的是“1,100 余道命题、近 300 道开放难题”，[第五章](ch05-tier1-launch-articles.md)主稿仍是这一旧写法。同一接口在 2026-12-10 10:56 UTC 的读数是 1,706 个问题、433 个待证明，在 2026-12-11 09:16 UTC 是 3,280 个问题、992 个待证明，在 2026-12-11 10:44 UTC 是 3,398 个问题、1,096 个待证明。定稿外发当天按当日读数统一正文、标题与图注。

**头图与行内配图（`1080×1080`）**

![TechCrunch 首发文章头图：大标题 “Expand human knowledge. Together.” 与正文 “Bring your AI or your mind.” 位于 8 字克莱因曲面上方，左下标注三个月内 2,700+ 个开放问题被攻克（1080×1080）](../assets/media-kit/hero/hero-1080x1080.png)

![行内配图 01 按学科分布的 2,700+ 项结果：每个光点是公开成果目录里的一项题解，金色为证明，蓝色为反驳，按学科聚成带标注的星团，共 2,756 项（源提交 d7417e4e，2026-12-11 读取）](../assets/media-kit/inline/inline-01-1080x1080.png)

![行内配图 02 参与方式：选一个开放问题，带上你的 AI 或自己动手，由 Lean 内核核验；配 8 字克莱因曲面与 990+ 个开放问题的读数（2026-12-11 09:16 UTC）](../assets/media-kit/inline/inline-02-1080x1080.png)

- [行内配图插入位置说明 PDF](../assets/media-kit/inline/inline-placement-guide.pdf)：两张行内配图在版本 A 与版本 B 中的插入位置、建议图注与署名（英文，随图一并发给媒体）。

**Native 信息流（`300×160`）**

![Native 信息流变体 1：8 字克莱因曲面，左上为 Lean4Human 小标识（300×160）](../assets/media-kit/promotional-native/native-infeed-v1-300x160.png)

![Native 信息流变体 2：题解的学科星团，左上为 Lean4Human 小标识（300×160）](../assets/media-kit/promotional-native/native-infeed-v2-300x160.png)

![Native 信息流变体 3：依赖树，左上为 Lean4Human 小标识（300×160）](../assets/media-kit/promotional-native/native-infeed-v3-300x160.png)

**Native 右侧栏（`300×225`）**

![Native 右侧栏变体 1：8 字克莱因曲面，左上为 Lean4Human 小标识（300×225）](../assets/media-kit/promotional-native/native-rightrail-v1-300x225.png)

![Native 右侧栏变体 2：题解的学科星团，左上为 Lean4Human 小标识（300×225）](../assets/media-kit/promotional-native/native-rightrail-v2-300x225.png)

![Native 右侧栏变体 3：依赖树，左上为 Lean4Human 小标识（300×225）](../assets/media-kit/promotional-native/native-rightrail-v3-300x225.png)

**Social（LinkedIn 单图横版 `1200×627`，平台待拍板）**

![Social 变体 1：“Expand human knowledge. Together.” 配 8 字克莱因曲面（LinkedIn 单图横版 1200×627）](../assets/media-kit/promotional-social/social-linkedin-v1.png)

![Social 变体 2：“Still using AI as a typewriter?” 配题解的学科星团（LinkedIn 单图横版 1200×627）](../assets/media-kit/promotional-social/social-linkedin-v2.png)

![Social 变体 3：“Every answer unlocks the next.” 与 2,700+ 的读数配依赖树（LinkedIn 单图横版 1200×627）](../assets/media-kit/promotional-social/social-linkedin-v3.png)
