# 第五章数据与视频的维护关系

第五章是科研内容的长文介绍；第六章是计划中的 75 分钟发布会主讲稿。现有 16:18 成片使用 `books/launch-keynote/films/virtual-launch-2026/script.json` 配音，`scenes.js` 编排浏览器画面，`clips.json` 对应 M01–M10 独立模块。它们是相关的三份编辑内容，目前没有从第五章或第六章自动生成现有成片的链路。修改正文不会改变已发布 MP4。

科研内容更新后，编辑应分别检查 M07 观测站、M08 Four Original Honors 和 M09 Living Monographs。需要改动的独立模块沿用模板 TTS 与制作流程重新生成；现有镜头、配音和字幕不能仅靠抓取新数字刷新。视频发布时固定所用事实快照，后续统计增长也不改写旧视频的历史画面。

## 同步目标章节

`.chrono-harness/research-sync.json` 的 `targets` 登记每个接收统计的章节和它使用的区块，中英文版本同时更新。

| 书 | 章节 | 区块 |
| --- | --- | --- |
| 第一卷 `launch-keynote` | 第五章 | `live`、`activity`、`pages`、`mathesis`、`publications` |
| 第一卷 `launch-keynote` | 附录 B | `ecosystem`、`lean4human`、`monographs`、`pages`、`mathesis`、`publications`、`activity` |
| 第二卷 `agent-infrastructure` | 附录 A | `ecosystem` |
| 第三卷 `research-truth-engine` | 第四章 | `pages` |
| 第三卷 `research-truth-engine` | 第五章 | `live`、`activity` |
| 第三卷 `research-truth-engine` | 第六章 | `mathesis`、`publications` |

同一区块在各卷使用同一段统计文字。第三卷原有的 11 月 27 日冻结快照读数保持原文和原日期，同步区块紧随其后给出当前读数，并用一句衔接文字说明两者的日期和统计规则。给新章节接入统计时，在正文放入一对 `research-sync:<区块>:begin/end` 注释，再把章节登记到 `targets`。

## 同步入口与运行状态

在仓库根目录安装 Python 3.11 以上、curl 和已登录的 GitHub CLI，并准备 [书库检查所需环境](../../.chrono-harness/USAGE.md)。来源与目标由 `.chrono-harness/research-sync.json` 登记。

```sh
./refresh-data            # 抓取数据，更新登记区块，再运行 ./tbook check
./refresh-data --dry-run  # 抓取并校验数据，输出 JSON 和正文差异预览
./refresh-data --test     # 执行 Python 单元测试
```

采集程序把 JSON 写到标准输出，预览差异和诊断写到标准错误。来源或标记校验失败时，程序退出 1，正文保留原样。书库检查退出非零时，命令传回检查的退出码，工作树保留本次更新供检查。正文中的证据注释记录采集时间以及对应的来源修订或快照时间。

`.github/workflows/research-sync.yml` 每日 03:23 UTC 及手动触发时，从 `dev` 采集并向当前仓库的 `dev` 提统计更新 PR，不自动合并。它复用 `chore/research-statistics` 分支及一个未结 PR；上一次的统计 PR 合入后分支仍在时直接复用，分支中出现人工提交时保留原分支并报错。工作流进入默认分支、脚本及标记进入 `dev`，且仓库启用 Actions 后，定时运行才会生效；仅提交到个人功能分支不等于已经启用。创建 PR 需要仓库管理员二选一：在 Settings → Actions → General 开启 “Allow GitHub Actions to create and approve pull requests”，或配置 `BOT_TOKEN` secret（细粒度令牌，Contents 与 Pull requests 读写，与 `trureturing-bump.yml` 共用）。两者都没有时，工作流保留已推送的分支并明确报错，不把失败说成采集失败；这时可由维护者从该分支手动创建 PR。用默认 GITHUB_TOKEN 创建的 PR 不会触发其他工作流，合并前须确认实际检查状态，必要时由维护者触发现有 CI；配置了 `BOT_TOKEN` 时 CI 自动运行。

## 抓取地址与统计内容

| 来源 | 地址／查询 | 使用内容 |
| --- | --- | --- |
| Live 公共目录 | `https://live.trureturing.org/data/snapshot.json` | `collected_at`、`repositories[].available`；统计可访问公开仓库数。历史截图及其节点数保持原日期。 |
| Live 发布流 | `https://raw.githubusercontent.com/the-omega-institute/trureturing-live/live-data/live.json` | `schema`、`observed_at`、`organization.departments`；统计当前部门数并记录数据文件的观测时间。数据文件由 `trureturing-live` 的 `live-data` 分支公开提供。`messages`、运行和任务样本不用于累计活动统计。 请求限时 10 秒。网络请求失败时保留公共目录读数，并注明未取得部门数据。 |
| Lean4Human 总览 | `https://lean4human.org/api/v1/problems/overview` | `updatedAt` 和全部五类计数字段。待证明、已证明、已反驳的问题数之和必须等于问题总数。 |
| 专著锁文件 | GitHub API 读取 `the-omega-institute/trureturing-books`、`the-omega-institute/mmm-books` 的公开默认分支提交，再读取相同提交的 `trureturing.lock.json` | 记录书稿和 Lean 源提交的完整 SHA。按冻结声明锁文件的唯一键统计声明与定理条目。 |
| 公开生态 | GitHub API 的 `orgs/{org}`、`repos/{repo}/releases/latest` 和 Git 引用查询 | 用 `public_repos` 统计七个组织的公开仓库。解析四个核心仓库最新公开稳定版标签对应的提交。GitHub 返回稳定版 404 时，记录公开默认分支提交并标明没有稳定版。 |
| Pages 成果目录 | `https://www.trureturing.org/assets/research-catalog.json` | `source_commit`、`families[].id/kind`；去重题解数及 proved/refuted 分类。 |
| Pages 排序 | `https://www.trureturing.org/assets/contribution-index.json` | `contribution-ranking.v4`、`source_commit`、有序 `results[].id`；与成果目录核对同源及覆盖，前三项变化时提示编辑重新选例，不自动改写数学解释。排名表示站点既定标准。 |
| Pages 出版索引 | `https://www.trureturing.org/assets/publication-index.json` | `updated_at`、`notes[].id/problem_ids/mathesis_url`；研究短文数、不同问题数及确切版本链接。 |
| Mathesis 目录 | GitHub API `repos/the-omega-institute/mathesis-catalog/commits/main`，随后读取 `https://raw.githubusercontent.com/the-omega-institute/mathesis-catalog/<SHA>/stats.json` 与同提交的 `snapshot.json` | 钉定一次提交后读取 `snapshot_time/time`、`public_papers`、`papers_with_doi`、`papers_with_lean_source`、`registered_statements`。论文源码链接与独立验证回执分别统计，不相互替代。公开平台协议见 `https://mathesis-omega-research.apps.chrono-ai.fun/llms.txt`。 |
| 持续研究记录 | GitHub API `repos/the-omega-institute/trureturing/commits/dev`；GraphQL 同一 SHA 的 `Commit.history(since,until).totalCount`；REST `search/issues` | 固定从 `2026-10-28T00:00:00Z` 至运行时最近一个完整 UTC 小时，按 committer timestamp 分桶。报告有提交的小时数、总小时数、总提交数和小时中位数，并核对各小时之和与整段总数；PR 用同时间段 `is:pr is:merged base:dev merged:…`，要求 `incomplete_results=false`。不读取本机浅克隆，不下载历史 Git 对象。 |
| Outreach | 等待获准披露的摘要，追踪 `the-omega-institute/trureturing-outreach#505` | 联系人、回复、合作及成果由 Outreach 维护，并对接 Engine 的实际进度。源地址仍为空；当前脚本不访问私有登记，不把旧 Live 外联统计当作新数据。 |

这些来源各自有发布时间，不强行说成同一时刻的全系统快照。历史的 11 月 27 日冻结规模、增长图、书库规模和方法学论文实验属于固定证据，维持原日期与版本。自动化只消费上游已有的发布接口，不要求这些项目为了本书再增加一套 Release。

## 验证与维护归属

本仓负责选材、叙事和消费公开数据；Pages、Live、Mathesis 与 Outreach 各自负责发布自己的权威数据。本地用 `./refresh-data --test` 执行与工作流相同的单元测试。测试模拟外部命令，覆盖来源校验、发布流回退、小时统计、区块替换与双语原文保全。实际采集由 `./refresh-data` 使用公开接口验证。

写入模式执行全书库 `./tbook check`。采集结果只需用于本次预览和 PR；不提交重复的全量 API 响应、联系人数据、构建产物或新视频。维护者在 PR 中核对统计变化，再按原发布流程将正文部署到 Pages。
