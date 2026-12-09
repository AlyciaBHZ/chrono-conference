# 第五章数据与视频的维护关系

第五章是科研内容的长文介绍；第六章是计划中的 75 分钟发布会主讲稿。现有 16:18 成片使用 `books/launch-keynote/films/virtual-launch-2026/script.json` 配音，`scenes.js` 编排浏览器画面，`clips.json` 对应 M01–M10 独立模块。它们是相关的三份编辑内容，目前没有从第五章或第六章自动生成现有成片的链路。修改正文不会改变已发布 MP4。

科研内容更新后，编辑应分别检查 M07 观测站、M08 Four Original Honors 和 M09 Living Monographs。需要改动的独立模块沿用模板 TTS 与制作流程重新生成；现有镜头、配音和字幕不能仅靠抓取新数字刷新。视频发布时固定所用事实快照，后续统计增长也不改写旧视频的历史画面。

## 同步目标章节

`.chrono-harness/research-sync.json` 的 `targets` 登记每个接收统计的章节和它使用的区块，中英文版本同时更新。

| 书 | 章节 | 区块 |
| --- | --- | --- |
| 第一卷 `launch-keynote` | 第五章 | `live`、`activity`、`pages`、`mathesis`、`publications` |
| 第三卷 `research-truth-engine` | 第四章 | `pages` |
| 第三卷 `research-truth-engine` | 第五章 | `live`、`activity` |
| 第三卷 `research-truth-engine` | 第六章 | `mathesis`、`publications` |

同一区块在各卷使用同一段统计文字。第三卷原有的 11 月 27 日冻结快照读数保持原文和原日期，同步区块紧随其后给出当前读数，并用一句衔接文字说明两者的日期和统计规则。给新章节接入统计时，在正文放入一对 `research-sync:<区块>:begin/end` 注释，再把章节登记到 `targets`。

## 同步入口与运行状态

来源配置在 `.chrono-harness/research-sync.json`。本地安装 Python 3.11 以上、curl 和已授权的 gh 后运行：

```sh
python3 tools/project/research_sync.py          # 采集、校验并预览，不写正文
python3 tools/project/research_sync.py --write  # 同步登记章节的中英文统计区块
```

退出 0 表示此次采集和校验完成；网络、接口、统计口径或标记错误时退出 1。脚本先准备两种语言的全部改动，来源不全或任一版本缺少标记时保留原正文。数字只写入各登记章节里 `research-sync` 注释包围的区块，保留原文的比喻、哲学表达、定理证明、RH、案例解释及 Mathesis 平台能力介绍。源码里的证据注释保存采集时间、来源修订或上游快照时间，网页不展示这些内部字段。

`.github/workflows/research-sync.yml` 每日 03:23 UTC 及手动触发时，从 `dev` 采集并向当前仓库的 `dev` 提统计更新 PR，不自动合并。它复用 `chore/research-statistics` 分支及一个未结 PR；上一次的统计 PR 合入后分支仍在时直接复用，分支中出现人工提交时保留原分支并报错。工作流进入默认分支、脚本及标记进入 `dev`，且仓库启用 Actions 后，定时运行才会生效；仅提交到个人功能分支不等于已经启用。创建 PR 需要仓库管理员二选一：在 Settings → Actions → General 开启 “Allow GitHub Actions to create and approve pull requests”，或配置 `BOT_TOKEN` secret（细粒度令牌，Contents 与 Pull requests 读写，与 `trureturing-bump.yml` 共用）。两者都没有时，工作流保留已推送的分支并明确报错，不把失败说成采集失败；这时可由维护者从该分支手动创建 PR。用默认 GITHUB_TOKEN 创建的 PR 不会触发其他工作流，合并前须确认实际检查状态，必要时由维护者触发现有 CI；配置了 `BOT_TOKEN` 时 CI 自动运行。

## 抓取地址与统计内容

| 来源 | 地址／查询 | 使用内容 |
| --- | --- | --- |
| Live 公共目录 | `https://live.trureturing.org/data/snapshot.json` | `collected_at`、`repositories[].available`；统计可访问公开仓库数。历史截图及其节点数保持原日期。 |
| Live 发布流 | `https://raw.githubusercontent.com/the-omega-institute/trureturing-live/live-data/live.json` | `schema`、`observed_at`、`organization.departments`；统计当前部门数并记录数据文件的观测时间。数据文件由 `trureturing-live` 的 `live-data` 分支公开提供。`messages`、运行和任务样本不用于累计活动统计。 |
| Pages 成果目录 | `https://www.trureturing.org/assets/research-catalog.json` | `source_commit`、`families[].id/kind`；去重题解数及 proved/refuted 分类。 |
| Pages 排序 | `https://www.trureturing.org/assets/contribution-index.json` | `contribution-ranking.v4`、`source_commit`、有序 `results[].id`；与成果目录核对同源及覆盖，前三项变化时提示编辑重新选例，不自动改写数学解释。排名表示站点既定标准。 |
| Pages 出版索引 | `https://www.trureturing.org/assets/publication-index.json` | `updated_at`、`notes[].id/problem_ids/mathesis_url`；研究短文数、不同问题数及确切版本链接。 |
| Mathesis 目录 | GitHub API `repos/the-omega-institute/mathesis-catalog/commits/main`，随后读取 `https://raw.githubusercontent.com/the-omega-institute/mathesis-catalog/<SHA>/stats.json` 与同提交的 `snapshot.json` | 钉定一次提交后读取 `snapshot_time/time`、`public_papers`、`papers_with_doi`、`papers_with_lean_source`、`registered_statements`。论文源码链接与独立验证回执分别统计，不相互替代。公开平台协议见 `https://mathesis-omega-research.apps.chrono-ai.fun/llms.txt`。 |
| 持续研究记录 | GitHub API `repos/the-omega-institute/trureturing/commits/dev`；GraphQL 同一 SHA 的 `Commit.history(since,until).totalCount`；REST `search/issues` | 固定从 `2026-10-28T00:00:00Z` 至运行时最近一个完整 UTC 小时，按 committer timestamp 分桶。报告有提交的小时数、总小时数、总提交数和小时中位数，并核对各小时之和与整段总数；PR 用同时间段 `is:pr is:merged base:dev merged:…`，要求 `incomplete_results=false`。不读取本机浅克隆，不下载历史 Git 对象。 |
| Outreach | 等待获准披露的摘要，追踪 `the-omega-institute/trureturing-outreach#505` | 联系人、回复、合作及成果由 Outreach 维护，并对接 Engine 的实际进度。源地址仍为空；当前脚本不访问私有登记，不把旧 Live 外联统计当作新数据。 |

这些来源各自有发布时间，不强行说成同一时刻的全系统快照。历史的 11 月 27 日冻结规模、增长图、书库规模和方法学论文实验属于固定证据，维持原日期与版本。自动化只消费上游已有的发布接口，不要求这些项目为了本书再增加一套 Release。

## 验证与维护归属

本仓负责选材、叙事和消费公开数据；Pages、Live、Mathesis 与 Outreach 各自负责发布自己的权威数据。同步程序的测试入口是 `python3 -m unittest discover -s tools/project -p test_research_sync.py`，同一命令用于本地和该工作流。测试模拟外部命令，覆盖缺失小时、不完整搜索、来源报错、标记缺失及双语原文保全；公开接口采集另由实际同步命令验证。

更新后运行 `./tbook check --book launch-keynote` 与受影响的中英文 HTML 构建。采集结果只需用于本次预览和 PR；不提交重复的全量 API 响应、联系人数据、构建产物或新视频。维护者在 PR 中核对统计变化，再按原发布流程将正文部署到 Pages。
