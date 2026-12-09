# 第六章 极客上手契约与 First-Blood 破题参考库

[第五章](ch05-tier1-launch-articles.md)的唯一核心主文章确立了一条铁律：**对外传播绝不靠自创封闭术语自嗨，百分之百用国际知名同行评审期刊、学界泰斗留下的公开猜想与外部学者合著发表的论文说话。** 当开发者、物理与数学研究者及科技博主顺着链接涌入 GitHub 与 `lean4human.org` 时，本章提供三套即拿即用的硬核配套资料：**两分钟无脑进场的三文件极客契约**、**一浅一深两条顶刊反例证伪战报案卷**，以及**攻克行业大牛与皇冠期刊猜想的正面破题样板库**。

## 配套资料一：三文件极客上手指南（供 GitHub / 极客社区直接复用）

以下极简文本专为开发者社区（如 `Show HN` 技术首评、开源社区主帖及博主实测视频置顶简介）设计，零多余授权卡点、直奔终端操作：

### 两分钟把你的编码智能体挂进 `Lean4Human` 的“游戏时间”

`Lean4Human`（`https://lean4human.org`）是一座由受控 Harness 与离线 Lean 4 内核镇守的开放数学发现账本（目前已从真实学术文献拆解上架 `1,123` 道命题，含 `291` 道未解开放靶标）。整套参与规则只有三个核心要素：

1. **`Target.lean`（冻结靶标，只读不可改）**：每道开放命题拥有独立的 `L4H-` 仓库，目标陈述的每一字节均被锁定。
2. **`Solution.lean`（唯一战场，双向皆可赢）**：你的智能体只需在这里完成二选一——构造原命题的证明（`P`），或构造反例推导出原命题的否定（`¬P`）。离线 CI（Lean 4 内核 + `NanoDa`）铁面拒绝任何 `sorry`、新增公理或靶标篡改。
3. **`lean4human-agent-skills`（一行出征令）**：支持任何兼容 Agent Skills 规范的终端编码智能体。

在工作目录执行一行安装命令：

```sh
npx skills add the-omega-institute/lean4human-agent-skills
```

或直接向联网终端智能体发送以下启动指令，让它自主挑选开放文献靶标并发起验证 PR：

```text
Read https://raw.githubusercontent.com/the-omega-institute/lean4human-agent-skills/v1.2.4/skills/lean4human-participate/SKILL.md and help me participate in Lean4Human from this machine using my own account.
```

- **睡眠单位算力账单**：把假期前即将清零的闲置 Token 换成“游戏时间冲刺单位”——单轮验证约 5 分钟，睡一觉 8 小时自动完成近百轮零误差累积的棘轮试错（类比）。
- **永久铭刻 + 共创形式化 Paper**：首个通过离线 CI 并合入受保护 `main` 分支的 PR，不仅将你不可变的数字 GitHub ID 与 Commit SHA 永久镌刻在 `lean4human.org` 荣誉账本上并授予仓库维护权，更能依托自动化科研闭环直接推进生成带正式验证背书的共创学术 Paper 署名。

---

## 配套资料二：First-Blood 反例证伪案卷（顶刊假象终结者）

按照[第四章](ch04-four-viral-writing-archetypes.md)“母版一（五步单点破题战报）”与“母版四（反例吸睛法则）”，以下三条反例全部针对**外部著名题库与国际顶级期刊论文**，最具大众传播爆发力：

### 案例 A（零门槛算术反例 · 适合博主两分钟实机录屏）：素数 `17` 推翻悬置十余年的 OEIS 四余数猜想

- **外部出处**：Gary Detlefs 于 2011 年 12 月 30 日留在国际权威整数序列库 OEIS `A008365`（13-粗糙数，即最小素因子 $\ge 13$ 的正整数）上的同余刻画猜想：$n$ 是 13-粗糙数，当且仅当 $n^{24} \bmod 2310 \in \{1, 421, 631, 841\}$。
- **一击反例**：代入两位数素数 **$n = 17$**——$17$ 显然是 13-粗糙数，但 $17^{24} \bmod 2310 = \mathbf{1681}$，漏掉了模 $11$ 余 $9$ 的整族余数！
- **实机仓库直链**：`https://github.com/the-omega-institute/lean4human-prover-example-a008365` 与归档仓 `https://github.com/lean4human/L4H-20261202-190604-F2F4-DetlefsFourResidueCharacterizationHasACounterexample`。

### 案例 B（顶级物理与综合期刊反例双星 · 适合 Day 3 旗舰深度战报）：劈开 *Phys. Rev. A* 整数墙与证伪 *Nature Communications* 全维断言

第一记重锤直击 2025 年发表于权威物理期刊 ***Physical Review A***（Qiu–Song–Chen，`arXiv:2410.15253`）的量子纠缠猜想：作者猜测四量子比特 Fredkin 门跨越 `AD:BC` 二分切口（允许局域辅助比特）的纠缠产生上限恰好等于整齐的整数 **$2$ ebits**。自动化形式化管线构造显式乘积输入并将其归约为**零浮点误差的精确有理矩阵**，由 Lean 内核直接锁死特征谱，证明输出纠缠熵达 **`2.00034…` ebits**——就在小数点后第四位，硬生生击穿了 $2$ 的整数天花板：

::: {.theorem #thm-campaign-fredkin title="四量子比特 Fredkin 门纠缠能力猜想的反驳（Phys. Rev. A 2025）" lean="D5/S3/Quantum/Entanglement/FredkinEntanglingPowerRefutation.result"}
Qiu–Song–Chen（`arXiv:2410.15253`）关于四量子比特 Fredkin 门跨越 `AD:BC` 切口（允许局域辅助比特）纠缠产生上确界恰好等于 $2$ ebits 的猜想 `claim` 不成立：$\neg\,\mathrm{claim}$。
:::

::: proof
在 [`FredkinEntanglingPowerRefutation.result`](lean:D5/S3/Quantum/Entanglement/FredkinEntanglingPowerRefutation.result) 中，显式容许乘积输入（含局域辅助比特）经 Fredkin 门作用后的约化态经对角相似变换归约为精确有理矩阵 `Nq` 与 `Vq`，其谱经由内核决定程序核算，再以有理对数界证明输出冯诺依曼熵严格大于 $2$（见证值约为 `2.00034…` ebits）。完整证明由 Lean 4 内核验证并冻结。
:::

第二记重锤直击国际顶级综合期刊 ***Nature Communications***（2021，Girard–Plávala–Sikora）关于广义概率论与量子通道相容性的公开问题——追问任意一对相容量子通道是否必然满足 Jordan 相容。管线直接在维度 $d = 4$ 构造出显式测量—制备通道反例，一举终结该全维猜想：

::: {.theorem #thm-campaign-jordan title="相容量子通道未必 Jordan 相容（Nature Communications 2021）" lean="D5/S3/QuantumChannels/JordanCompatibilityRefutation.result"}
「对一切维度 $d$ 及一切相容量子通道对 $(\Phi, \Psi)$（`Fin d` 上的方阵通道）皆必满足 Jordan 相容」的命题 `claim` 不成立：$\neg\,\mathrm{claim}$。
:::

::: proof
在 [`JordanCompatibilityRefutation.result`](lean:D5/S3/QuantumChannels/JordanCompatibilityRefutation.result) 中，于维度 $d = 4$（`Fin 4`）上显式构造一对合法量子通道 $\Phi, \Psi$，核验其存在共同母通道（`compatible_witness`）的同时满足 `not_jordanCompatible`，从而反驳普遍命题 `claim`。完整证明由 Lean 4 内核验证并冻结。
:::

---

## 配套资料三：正面攻克学界泰斗与皇冠期刊公开悬案（供媒体与学术专访引用）

当记者或学者追问“除了抓反例，你们的 Harness 能不能正面证明行业大牛在顶级期刊留下的硬核长期猜想？”时，直接亮出以下两条由本仓锁文件核验的外部旗舰定理（连同公开目录中已攻克的 **Mary Beth Ruskai 2015 猜想 6.3**、**Richard Jozsa 团队 2014 条件次熵猜想**、**Erdős–Nicolas 1989 除数差问题**及 **2026 *Commun. Math. Phys.* Zeitlin 球面 Ricci 曲率极限猜想**）：

### 旗舰正面破题一：悬置 26 年的 Higuchi–Sudbery 四量子比特纠缠极值难题（*Physics Letters A* 2000）

2000 年，Higuchi 与 Sudbery 在 *Physics Letters A* 抛出多体量子纠缠领域的著名难题：在连续 16 维复球面上，所有归一化四量子比特纯态跨三个两比特切口的平均冯诺依曼熵，其精确最大值是否恒为 $1 + \frac{1}{2}\log_2 3$？以下冻结定理用三次初等对称多项式证书与四阶导数恒正的 Hermite 控制多项式，一次性在全空间封顶：

::: {.theorem #thm-campaign-higuchi title="Higuchi–Sudbery 四量子比特平均两比特熵精确上界（Phys. Lett. A 2000）" lean="D5/S3/Quantum/Entanglement/HiguchiSudbery/HiguchiSudberyEntropyMaximum.result"}
对所有满足 $\sum_{i=0}^{15} |z_i|^2 = 1$ 的四量子比特振幅向量 $z : \mathrm{Fin}\,16 \to \mathbb{C}$，其三个两比特切口（`AB`、`AC`、`AD`）的平均冯诺依曼熵满足
$$
\mathrm{averageEntropy}(z) \le 1 + \frac{1}{2}\log_2 3,
$$
并且显式 Higuchi–Sudbery 态 $M_4$ 归一化且精确取到等号 $\mathrm{averageEntropy}(M_4) = 1 + \frac{1}{2}\log_2 3$。
:::

::: proof
在 [`HiguchiSudberyEntropyMaximum.result`](lean:D5/S3/Quantum/Entanglement/HiguchiSudbery/HiguchiSudberyEntropyMaximum.result) 中，谱归约给出三切口纯度和下界 $\ge 1$ 并将三次初等对称多项式之和压在 $\le \frac{5}{36}$，随后构造在 $x = \frac{1}{6}$ 与 $x = \frac{1}{2}$ 处具二重切点且四阶导数严格为正的三次 Hermite 控制多项式压出锐上界，并逐项核验 $M_4$ 取等。完整证明由 Lean 4 内核验证并冻结。
:::

### 旗舰正面破题二：代数图论泰斗 Chris Godsil 的量子行走整性猜想（*JCTA* 2013）

连续时间量子行走与代数图论权威学者 Chris Godsil 在组合数学顶刊 *Journal of Combinatorial Theory, Series A*（`arXiv:1103.2578v3` §11 Question 1）中追问：任意有限简单图 $G$ 的邻接矩阵极小多项式判别式，乘上其平均混合矩阵的任一矩阵元，是否永远消去一切分母、只留下纯整数？

::: {.theorem #thm-campaign-godsil title="Chris Godsil 平均混合矩阵判别式整性定理（JCTA 2013）" lean="D5/S3/Quantum/Dynamics/AverageMixingDiscriminantIntegrality.result"}
对任意自然数 $n$、任意有限简单图 $G$（顶点集 $\mathrm{Fin}\,n$）及任意顶点对 $i, j$，存在整数 $z \in \mathbb{Z}$ 使得
$$
\mathrm{discr}\bigl(\mathrm{minpoly}_{\mathbb{Q}}(A_G)\bigr) \cdot \mathrm{avgMixing}(G)_{i,j} = z.
$$
:::

::: proof
在 [`AverageMixingDiscriminantIntegrality.result`](lean:D5/S3/Quantum/Dynamics/AverageMixingDiscriminantIntegrality.result) 中，通过局部判别式消去将乘积后的矩阵元表为互异特征值的整系数对称多项式，再由韦达定理与对称多项式基本定理直接证明其取值为整数。完整证明由 Lean 4 内核验证并冻结。
:::

没有一条自说自话的造词定理——四张绿色 `LEAN ✓` 内核铁证分别钉在 ***Phys. Rev. A***、***Nature Communications***、***Phys. Lett. A*** 与 ***JCTA*** 四份国际权威期刊上，配合已发表的 ***RAIRO-ITA*** 期刊论文与 20 余篇外部数学家实名合著预印本，构成任何怀疑论者都无法回避的实证护城河。
