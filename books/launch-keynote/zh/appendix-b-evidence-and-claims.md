# 附录 B 数据口径、证据边界与对外红线总账

本附录把四卷发布会出版物引用的全部核心数字、精确统计日期、源仓库提交、诚实限制与对外披露红线收束进一张可逐行审计的总账。任何记者、合作方或执锤怀疑论者，都可以按行直接回溯原始仓库。

## 核心指标与精确统计口径总表（截至 2026-11-28 核验）

| 领域 | 指标项 | 精确数值与边界说明 | 来源仓库 / 接口 | 统计日期 |
| ------------ | ---------------- | ---------------------------------------------------- | ---------------------- | ---------- |
| 生态版图 | 六大 GitHub 组织总仓数 | **`539`** 仓（11-27 六组织统一口径，商业与科研严格分立：ChronoAI 商业与工程 `243` 仓——`ChronoAIProject` `150`、`chrono-harness` `25`、`getheca` `7`、`aevatarAI` `61`；独立科研品牌 **The Omega Institute** `296` 仓——`the-omega-institute` `59`、`mathesis-papers` **`237`（`236` 公开 + `1` 私有）**） | GitHub API 分页实测 & `catalog@293dc68c37` | 2026-11-27 |
| 研发节奏 | 近 60 天 / 30 天与 14 天续航 | `141,624`（`09-20..11-19` 60d）/ `90,295`（后 30d），覆盖 `74` 仓（~15 核心人类工程师 + 智能体；`11-19` 后本地仓已续增 >`13,700` 提交）；近 14 日实测续航：`CMA` **`723`** PR、`NyxID` **`170`** PR、`chrono-metaverse` **`276`** PR、`trureturing-live` 5 日 **`109`** PR | `chrono-company-slides`（`product-line-commits.csv`）& GitHub PR 日志 | 2026-11-19 / 11-27 |
| 研发身份 | 显式机器/Agent 账号占比 | `35%`（精确 `34.9%`，`36,819 / 105,363`，`09-08..11-07` 69 仓下界；不含人签本地多代理） | `chrono-company-slides`（`team-structure.csv`） | 2026-11-07 |
| `NyxID` | 线上版本与连接面 | 生产版 `v0.78.0`（`898fdf245d`，`126` 标签、`63` 次版本/8 周）：`55` 内置服务、**`42` OpenAPI→MCP 规范**、`7` LLM 网关、`9` 渠道类型（`10` 适配器）+ `5` 语音配置；公开免邀请注册、`1 credit = 1 USD` + BYOK、`0` 明文进上下文；`dev 0.79.0`（`6784b6dd36`）扩至 **`11` 渠道（`12` 适配器）** 增 Meta Messenger & Instagram | `ChronoAIProject/NyxID` & `api.nyxid.ai` | 2026-11-23 / 11-27 |
| `NyxBot` & SDK | 专项网格、限额与语音 SDK | 默认 `8` / 上限 `32` 专项代理、群组上限 `8`、`50` 条记忆（`500` 字）、`16` 钉选 Ornn 技能；触发**默认 `30/时` 与 `300/日`**（可配硬上限 **`300/时` 与 `3,000/日`**）；**`nyx-assistant-sdk v0.2.4`**（`v0.1.0` GA `11-27`，驱动语音向导 Alexandra） | `ChronoAIProject/NyxID` & `nyx-assistant-sdk` | 2026-11-27 / 11-28 |
| `Ornn` & 技能 | 技能生命周期与公共目录 | `v0.18.0` Alpha（`28` 标签）、`134` OpenAPI 操作（`109` 路径，含 `58` 管理 / `3` 健康）、`186,526`（~`187k`）LOC、`286` 测试文件、TS SDK `0.4.0` / Python SDK `0.2.0`；`nyx-skills@25ef75934d` **`163` 公开技能**（`164` 插件、`1` 技能集），AgentSeal 扫描 | `ChronoAIProject/Ornn` & `nyx-skills@25ef75934d` | 2026-11-27 |
| `CMA` / `heca` | 云端托管与本地画布编排 | `CMA` **`v0.12.0`**（`11-24`；`develop 3fa2aaf1fb`）、**`Apache-2.0`** 开源、`2` 核心服务（`cma-agent-manager`、`cmaeg`）+ K8s `agent-sandbox`、约 `2.1 s` 热凭证重载（**当前仍仅单主编码运行时**）；`heca` `27` 代理（`6` 主 + `21` ACP）、**`360` 夜间构建**（最新 `0.1.0-nightly-20261121-1`）、`6` 平台、`4` 可用运行时（**源码仍为私有/内部**） | `ChronoAIProject/cma` & `getheca/heca` | 2026-11-24 / 11-27 |
| `chrono-harness` | 可执行判官与 `sshx` | 活跃主家已迁至 **[`github.com/chrono-harness`](https://github.com/chrono-harness/)**（**`25` 公开仓**，取代 `11-22` 归档旧仓）；`20` 组件仓（**`v0.1.3`–`v0.1.22`**，含 `chrono-harness-runner v0.1.22`；估算 `27.6 万` 行 Rust LOC，跨 `25` 仓沉淀 **`540`** 份 `verus!`-校验 Rust 源文件）产出双平台各 **`21` 个预编译二进制**（`42` 产物）、Copier **`v0.1.52`**、**`29` 条原子规则**；根 `LICENSE` 补齐中（派生 Apache-2.0），活体 crate 仍硬编码 **`completeness_proven: false`**；`sshx v1.0.0-beta.58`（`MIT`） | `github.com/chrono-harness` & `consensus-rnd` | 2026-11-25 / 11-27 |
| 虚拟会场与物理边 | `chrono-metaverse`、`chrono-cd`、`Living with AI` | `street-corner`（`chronoai-lobby` v40）：**四看台 × 八级台阶 = `1,108` 席**（北 `248` / 南 `248` / 东 `306` / 西 `306`；1–8 级 `144, 144, 144, 140, 136, 136, 132, 132`）+ **2 × 9 花篮垫（`basket-01..18`）**；四级延伸转播管线（办公室 → 星潮体育场 → 金沙 `252.8 m × 142.2 m` → 地球轨道 `5,307 km × 2,985 km`）；`chrono-cd` 私有；`nyx-homeassistant-node v1.1.1-alpha.52` + `nyxid-esp-panel v1.0.0`（`Apache-2.0`） | `ChronoAIProject/chrono-metaverse@21e1f93` & `nyxid-esp-panel` | 2026-11-27 |
| `trureturing` | 冻结 Lean 4 定理库 | **`223,231` 条冻结定理**（`400,377` 总声明）、**`17,968` 冻结模块**、**`20,223` `.lean` 文件**、**`6.02M`（`6,024,982`）LOC**，Lean `4.35.0`（`StrataLint` 迁至 `trureturing-tools`：`27` 注册 / `23` 启用） | `the-omega-institute/trureturing@548388cd` | 2026-11-27 |
| `trureturing` | 24/7 小时级连续节律 | **`720 / 720` UTC 小时（`100.0%`）**（`10-28..11-26`），中位数 **`63` 提交/时**，完整 7 日日均 **`217` PR**（`1,517` 个） | Git 历史 + GitHub Search API | 2026-11-27 |
| `trureturing` | 文献开放题解决统计 | **`2,278` 道去重题解**（**`2,276` 道带日期 + `2` 道未标日期**：**`1,512` 证 / `766` 反**；**`81` 天 `2026-09-08` 至 `2026-11-27`**，~`28`/日；`2,305` 卷宗含 `27` 未决）；量子/物理 **`598`**（`314`/`284`）；悬置 `>=10` 年 **`127`**（最久 `47` 年） | `the-omega-institute/trureturing@548388cd` | 2026-11-27 |
| 专著三部曲与观测站 | `trureturing-books` & `live.trureturing.org` | **3 部双语专著**（`main b83ae321`，`2,284` 提交、`1,169` PR）：约 **`1.99M` 中文汉字 / `1.59M` 英文词**、每语种 **`344` 双语页（`688` 总页）**、**`918` 条 Lean 定理块 / `2,043` 独立冻结 GID**（含 **`132` 条裸 CIC 零公理 `strict_omega`** 与 **`22` 条官方 `axioms: []`**）、`135` 实验室（`847` `.viz` 卡）、`83` 短片（`3` 部 >120MB 长片）、`283` 绘图脚本、`93` 读者预览产物；`omega-unification` 题记 **`"4/4 model-internal · 0/4 zero-fit"`**；另 `1,461` 卷源理论；`live.trureturing.org` 追踪 **`19,022` 真值节点**（总 `36,865` 节点 / `28,774` 边）、`8` 星系、`17` 公开仓、**`8` 功能部门** + 语音向导 **Alexandra** | `trureturing-books@b83ae321` & `live.trureturing.org` | 2026-11-27 / 11-28 |
| 学术外联与出版 | 学者通信、Mathesis 与 OEIS | 联络 **`1,049`** / 回复 **`485`（`46.2%`**；非系统过滤 `1,034`/`478`，~`299` 机构域名 / `47` 国）、**`316` 正面（`697` 引语）**、**`223` 协作（`44` 合著）**、**`70` 致谢署名**、**`66` 婉拒 / 停联请求即刻遵从**、`1` 期刊发表（*RAIRO-ITA* 60, 29）、**`17` 篇身份核验协作 arXiv 预印本（`16` 篇外部合著）**、**`21` OEIS 条目**；`mathesis-papers` **`237` 仓（`236` 公开 + `1` 私有）** / **`225` 篇公开论文**（`224` 钉选 Lean 链接、`218` Zenodo DOI、**`1,534` 注册陈述**、`60` 双语阅读版、`43` 幻灯片、`42` 视频、**`756` 共享形式化请求 / `138` PR**），**双重归零诚实：Mathesis 审稿录用 `0` 篇且独立验证器回执 `0 / 1,534`** | `trureturing-outreach@d22e63c8` & `mathesis-papers/catalog@293dc68c37` | 2026-11-27 |
| 方法论实证 | 人机协同研究 `v1.0` 基准与闸门审计 | **`N = 30` 三独立前沿模型家族盲评**（`90` 评审、Kendall `W = 0.828`）：人机协同以 **`260 / 300`（`86.7%`）** 胜出全自动 AI（`p = 0.0012, 0.0149, 3.2×10⁻⁵`），较未验证人类预印本压缩评分 SD **`2.3–4.2×`**，**`10/10`** 具形式化/核验支撑（对比人类 `1/10`、全自动 `0/10`；`165` vs `119` vs `1` 定理块）；**`20` 命题消融**：跨模型家族共识仍留 **`20%`** 审稿注水，加入**可执行反例义务闸门**将 FPR 从 **`30%` 压至 `0.0%`**（精度 `100%`、F1 `94.7%`、准确率 `95.0%`、Fisher `p = 0.000119`）；**`24,925`-PR 审计**：`8.0%`（`1,995`）准入前关闭，近千合并 PR 中 **`59.6%`**（`557/935`）需多提交修复（中位 `31.9 min`）；`33` 小时轨迹：`31` 条短指令（~`1,730` 中文字）引导 `6` 个 Lean 4 单元并保留 `52` 条早期反驳 | `mathesis-papers/human-in-the-loop-automated-research@812c64de9e` | 2026-11-27 |
| 黎曼猜想归属边界 | 古典 RH 归属、分片重放与红区 | `2026-11-20` **Levent Alpöge** 发布 Lean `4.33.1` 5 定理证明（`175,187` 模块、`1,737 万`行，`leanprover-community/riemann-hypothesis`）；`11-21` Lean/Mathlib 社区联合认证古典 `RiemannHypothesis`，独立五定理核查覆盖狄利克雷 GRH；**`the-omega-institute/riemann-hypothesis@c2dabc97`** 构建 **`8,490` 分片 CI & `./verify` 重放**（`8,558` `.tar.zst`）；`riemann-hypothesis-book@ebd24a4d` 为双语导读伴书；`trureturing` 本仓仅证整系数 Hankel 等价桥；**Extended RH、Grand RH、零点单重性与对关联仍为 `OPEN`** | `the-omega-institute/riemann-hypothesis@c2dabc97` & `riemann-hypothesis-book@ebd24a4d` | 2026-11-27 |
| AI 员工运营 | 九岗覆盖、11-27 彩排与商业阶段 | **6 核心岗 `82 / 99`（`82.8%`**，周环比 `+27 pp`）：Donna `14/15`（`@chronoai_frontdesk_bot` / `@flowerassis_bot`）、财务 `24/28`（`34 min` 干净装机、`17` 项永久人工）、社媒 `12/14`（`11-25` 首条 LinkedIn 实发、`11-26` `55 min` 零人工视频）、社群 `10/12`、**HR `14/20`（由 `15/20` 严审下调）**、行政 `8/10`；**+ 3 独立监看岗**（#7 舆情 `6/7`、#8 知识库 `3/3`、#9 周一复盘分析员 `11/11`）= **9 岗 `102 / 120`（`85.0%`）**；全量审计 `15` 代理 / `89` 定时任务 / `931` 通过测试；`11-27` 全流程彩排 **`11/12`**（`4` 人类动作、Donna `29 s` 中位 / `0` 丢单、Lark `65–70 min` 卡顿 `NyxID#2534` 经 `3.0 min` 一次性任务绕行）；**外部付费商户仍为 `0`** | `nyxid-nyxbot-trials@df5ef47` & `chrono-goals@35d7cfd` | 2026-11-27 |

## 公开数据更新

这里汇总公开来源的后续读数。每项使用自己的采集日期和统计范围。

<!-- research-sync:ecosystem:begin -->
截至 **2026 年 12 月 10 日 10:57 UTC**，GitHub 报告下列组织共有 **3,118 个公开仓库**。

| GitHub 组织 | 公开仓库数 |
| --- | ---: |
| `ChronoAIProject` | 57 |
| `chrono-harness` | 26 |
| `getheca` | 3 |
| `aevatarAI` | 26 |
| `the-omega-institute` | 60 |
| `mathesis-papers` | 290 |
| `lean4human` | 2,656 |

| 核心仓库 | 最新公开稳定版标签 | 提交 |
| --- | --- | --- |
| `ChronoAIProject/NyxID` | `v0.79.0` | `976a8c137b713be16973e4b78268e1a634361b83` |
| `ChronoAIProject/Ornn` | `v0.18.0` | `c93036d6be7cb19c7ca3294da930594978714fd6` |
| `ChronoAIProject/cma` | `v0.12.0` | `8f5ba69408321dce6be7ab5cd1de87f1f1b2b395` |
| `chrono-harness/chrono-harness-runner` | `v0.1.41` | `65a1ae478798e0fd4057c9cc0d8b282bcdd37d61` |
<!-- research-sync:evidence {"observed_at": "2026-12-10T10:57:50Z"} -->
<!-- research-sync:ecosystem:end -->

<!-- research-sync:lean4human:begin -->
Lean4Human 在 **2026 年 12 月 10 日 10:56 UTC** 更新的公开总览收录 **1,706 个问题**，其中 **433 个待证明**、**778 个已证明**、**495 个已反驳**。平台登记了 **7 位入铭发现者**。
<!-- research-sync:evidence {"observed_at": "2026-12-10T10:57:50Z", "updatedAt": "2026-12-10T10:56:25.669Z"} -->
<!-- research-sync:lean4human:end -->

<!-- research-sync:monographs:begin -->
下表记录 **2026 年 12 月 10 日 10:57 UTC** 读取的专著仓库修订和各自锁定的 Lean 修订。声明数按锁文件中的唯一标识统计，定理数是其中的定理条目数。

| 专著仓库 | 书稿提交 | Lean 源仓与锁定提交 | 冻结声明 | 其中定理 |
| --- | --- | --- | ---: | ---: |
| `the-omega-institute/trureturing-books` | `19409d953240245a8564563cdc5e613214330697` | `the-omega-institute/trureturing@6aa43be79671d2c0030c0ab205e0313aabeb6d16` | 4,063 | 3,821 |
| `the-omega-institute/mmm-books` | `0bd7a3ec3f81039f863f9996bbcc65bad3709bb9` | `the-omega-institute/trureturing@9edc8c95a8ca61c47febf9807c2cb4b1da6ba202` | 464 | 464 |
<!-- research-sync:evidence {"observed_at": "2026-12-10T10:57:50Z"} -->
<!-- research-sync:monographs:end -->

<!-- research-sync:pages:begin -->
Pages 的公开成果目录在源提交 `a1d32b5d` 的发布快照中展示了 **2,723 项数学题解**，其中 **1,829 项证明**、**894 项反驳**。每项结果对应一个问题及其精确陈述和证明材料。
<!-- research-sync:evidence {"observed_at": "2026-12-10T10:57:50Z", "sha": "a1d32b5d070bb55525b43c169cf95a3546cf72f4"} -->
<!-- research-sync:pages:end -->

<!-- research-sync:mathesis:begin -->
Mathesis 的 **2026 年 12 月 10 日 07:44 UTC** 目录快照收录 **281 篇公开论文**，其中 **280 篇有 DOI、275 篇关联 Lean 源码**，登记 **1,765 条结构化数学陈述**。读者可以从论文定位到具体命题、源文和证明材料。
<!-- research-sync:evidence {"observed_at": "2026-12-10T10:57:50Z", "sha": "1d497ff8cd848817205a92e5d586254922c6f558", "snapshot_time": "2026-12-10T07:44:13.657832105Z"} -->
<!-- research-sync:mathesis:end -->

<!-- research-sync:publications:begin -->
公开出版索引已把 **276 份研究短文**关联到 **368 个不同的研究问题**，每份短文都链接到 Mathesis 的确切版本。一个新读者可以从论文进入问题，从问题找到证据，再把它用到自己的研究中。
<!-- research-sync:evidence {"observed_at": "2026-12-10T10:57:50Z", "at": "2026-12-10T07:48:32.995505+00:00"} -->
<!-- research-sync:publications:end -->

<!-- research-sync:activity:begin -->
**持续运行的研究记录。** 从 **2026 年 10 月 28 日 00:00 UTC** 起，到 **2026 年 12 月 10 日 10:00 UTC**，这条研究记录已延续 **43 天 10 小时**，其中 **1,042 / 1,042 个完整 UTC 小时有提交记录（100.0%）**。按 `the-omega-institute/trureturing` 的 `dev` 主线快照 `a275974e`，以 UTC 提交时间统计，同期累计 **48,638 次提交**，每小时提交数中位数为 **45 次**；GitHub 记录 **10,136 个 PR 合入 `dev`**，日均约 **233 个**。
<!-- research-sync:evidence {"observed_at": "2026-12-10T10:57:50Z", "sha": "a275974ef9366855d03efb0bc9545cca8446d5a2", "start": "2026-10-28T00:00:00Z", "end": "2026-12-10T10:00:00Z"} -->
<!-- research-sync:activity:end -->

## 不可逾越的对外红线（供全员、Donna 与媒体对照）

1. **零融资与零预算披露**：本仓库及所有演讲、书稿、图件、幻灯片与短片均不披露任何融资金额、预算数字或可反推资本规模的口径。
2. **品牌严格隔离**：商业基础设施归属 **`ChronoAI`**（`ChronoAI Pte. Ltd.`，新加坡）；基础科研归属独立品牌 **`The Omega Institute`**（始终保留英文原名，绝不写作商业联合商标）。
3. **禁止夸大、抢功与伪造验证**：绝不将社区外部突破据为己有，绝不把预印本或未决红区伪装成已通过同行评审或已解决；绝不在正文手写伪造绿色内核徽章；所有非形式化立场与隐喻必须明标 **（立场）** 或 **（类比）**。
4. **禁止模型标识泄漏**：遵循出版守则，所有书稿正文与文档中绝不出现任何具体 AI 模型厂商或型号名称。
5. **唯一对外联络口**：全站统一使用 `contact@chrono-ai.fun` 与 `https://chrono-ai.fun/`。

## 本卷 Lean 4 声明索引

全套四卷发布会出版物在所钉提交 `548388cd`（[{commit}](trureturing:)）下共锚定 **`25` 条冻结 Lean 4 定理**（其中本卷锚定 **`3` 条**，含 `1` 枚蓝色零公理定理；第三卷合计锚定 **`25` 条**）。下方的本卷声明索引由构建系统直接从锁文件按需生成，提供每一条冻结定理到 Lean 源码精确行号的永久链接：

::: {.stats src="declarations" display="link" group="theorems" format="html"}
查看本卷冻结 Lean 4 定理声明索引
:::
