# Appendix B: Claims Ledger, Evidence Scope, and Disclosure Boundaries

This appendix consolidates every headline metric cited across the four conference volumes—together with its exact repository commit, audit date, scope caveat, and non-negotiable public disclosure rules—so journalists, partners, and hammer-bearing skeptics can verify every line directly.

## Master Verified Metrics Ledger (Audited Through 2026-11-28)

| Domain | Metric | Exact Value & Caveat | Source Repo / Endpoint | Date |
| ------------ | ---------------- | ---------------------------------------------------- | ---------------------- | ---------- |
| Ecosystem Atlas | Six GitHub organizations | **`539`** repos (Nov 27 unified six-org sweep, strictly separated by brand: ChronoAI commercial/engineering `243`—`ChronoAIProject` `150`, `chrono-harness` `25`, `getheca` `7`, `aevatarAI` `61`; independent **The Omega Institute** `296`—`the-omega-institute` `59`, `mathesis-papers` **`237` (`236` public + `1` private)**) | Paginated GitHub API audit & `catalog@293dc68c37` | 2026-11-27 |
| Engineering Cadence | 60d / 30d commits & 14d velocity | `141,624` (`09-20..11-19` 60d) / `90,295` (final 30d) across `74` active repos (~15 core human engineers + agents; >`13,700` more local commits since `11-19`); 14-day live velocity: `CMA` **`723`** PRs, `NyxID` **`170`** PRs, `chrono-metaverse` **`276`** PRs, `trureturing-live` **`109`** PRs in 5d | `chrono-company-slides` (`product-line-commits.csv`) & GitHub PR logs | 2026-11-19 / 11-27 |
| Identity Split | Explicit bot/agent commit share | `35%` (`34.9%` exact, `36,819 / 105,363`, `09-08..11-07` 69-repo lower bound; excludes human-signed local multi-agent runs) | `chrono-company-slides` (`team-structure.csv`) | 2026-11-07 |
| `NyxID` | Live version & connectivity surface | Prod `v0.78.0` (`898fdf245d`, `126` tags, `63` minors/8 wks): `55` built-in services, **`42` OpenAPI→MCP specs**, `7` LLM gateways, `9` channel types (`10` adapters) + `5` voice profiles; open signup, `1 credit = 1 USD` + BYOK, `0` plaintext keys in context; `dev 0.79.0` (`6784b6dd36`) expands to **`11` channel types (`12` adapters)** adding Meta Messenger & Instagram | `ChronoAIProject/NyxID` & `api.nyxid.ai` | 2026-11-23 / 11-27 |
| `NyxBot` & SDK | Mesh budgets & assistant SDK | `8` default / `32` max specialists, group max `8`, `50` memories (`500` chars), `16` pinned Ornn skills; trigger **defaults `30/hr` & `300/day`** (**hard ceilings `300/hr` & `3,000/day`**); **`nyx-assistant-sdk v0.2.4`** (`v0.1.0` GA `11-27`, powering Voice Guide Alexandra) | `ChronoAIProject/NyxID` & `nyx-assistant-sdk` | 2026-11-27 / 11-28 |
| `Ornn` & Skills | Skill lifecycle & public catalog | `v0.18.0` Alpha (`28` tags), `134` OpenAPI ops (`109` paths, `58` admin / `3` health), `186,526` (~`187k`) LOC, `286` test files, TS SDK `0.4.0` / Python SDK `0.2.0`; `nyx-skills@25ef75934d` **`163` public skills** (`164` plugins, `1` skillset), AgentSeal-scanned | `ChronoAIProject/Ornn` & `nyx-skills@25ef75934d` | 2026-11-27 |
| `CMA` / `heca` | Cloud managed & local canvas | `CMA` **`v0.12.0`** (`11-24`; `develop 3fa2aaf1fb`), **`Apache-2.0`** license, `2` core app services (`cma-agent-manager`, `cmaeg`) + K8s `agent-sandbox`, ~`2.1 s` hot cred reload (**single primary coding runtime today**); `heca` `27` agents (`6` primary + `21` ACP), **`360` nightlies** (latest `0.1.0-nightly-20261121-1`), `6` platforms, `4` usable runtimes (**source private/internal**) | `ChronoAIProject/cma` & `getheca/heca` | 2026-11-24 / 11-27 |
| `chrono-harness` | Executable judges & `sshx` | Active home **[`github.com/chrono-harness`](https://github.com/chrono-harness/)** (**`25` public repos**, replacing archived `11-22` legacy repo); `20` component repos (**`v0.1.3`–`v0.1.22`**, led by `chrono-harness-runner v0.1.22`; est. `276k` LOC Rust, **`540`** `verus!`-verified Rust files across all `25` repos) shipping **`21` prebuilt binaries/platform** (`42` assets), Copier **`v0.1.52`**, **`29` atomic rules**; root `LICENSE` pending (derived Apache-2.0), live crates still hardcode **`completeness_proven: false`**; `sshx v1.0.0-beta.58` (`MIT`) | `github.com/chrono-harness` & `consensus-rnd` | 2026-11-25 / 11-27 |
| Live Surfaces | `chrono-metaverse`, `chrono-cd`, `Living with AI` | `street-corner` (`chronoai-lobby` v40): **4 stands × 8 tiered rows = `1,108` seats** (N `248`, S `248`, E `306`, W `306`; rows 1–8 `144, 144, 144, 140, 136, 136, 132, 132`) + **2 × 9 flower mats (`basket-01..18`)**; 4-stage extended broadcast pipeline (Office → Virtual Stadium → Marina Bay Sands `252.8 m × 142.2 m` → Earth orbital `5,307 km × 2,985 km`); `chrono-cd` private; `nyx-homeassistant-node v1.1.1-alpha.52` + `nyxid-esp-panel v1.0.0` (`Apache-2.0`) | `ChronoAIProject/chrono-metaverse@21e1f93` & `nyxid-esp-panel` | 2026-11-27 |
| `trureturing` | Frozen Lean 4 theorem library | **`223,231` frozen theorems** (`400,377` total decls), **`17,968` frozen modules**, **`20,223` `.lean` files**, **`6.02M` (`6,024,982`) LOC**, Lean `4.35.0` (`StrataLint` in `trureturing-tools`: `27` registered / `23` active) | `the-omega-institute/trureturing@548388cd` | 2026-11-27 |
| `trureturing` | 24/7 continuous commit cadence | **`720 / 720` UTC hours (`100.0%`)** (`10-28..11-26`), median **`63` commits/hr**, **`217` merged PRs/day** (`1,517` across 7 complete days `11-20..11-26`) | Git history + GitHub Search API | 2026-11-27 |
| `trureturing` | Literature problem resolutions | **`2,278` unique resolutions** (**`2,276` dated + `2` undated**: **`1,512` proved / `766` refuted**; **`81` days `2026-09-08` to `2026-11-27`**, ~`28`/day; `2,305` dossiers, `27` unresolved); quantum/physics **`598`** (`314`/`284`); open `>=10` yrs **`127`** (max `47` yrs) | `the-omega-institute/trureturing@548388cd` | 2026-11-27 |
| Trilogy & Observatory | `trureturing-books` & `live.trureturing.org` | **3 bilingual monographs** (`main b83ae321`, `2,284` commits, `1,169` merged PRs): **`~1.99M` Chinese Han chars / `~1.59M` English words**, **`344` bilingual pages/lang (`688` total)**, **`918` Lean theorem blocks / `2,043` unique frozen GIDs** (incl. **`132` bare-CIC zero-axiom `strict_omega`** & **`22` official `axioms: []`**), `135` labs (`847` `.viz` cards), `83` films (`3` feature >120MB MP4s), `283` Python figure scripts, `93` reader preview assets; `omega-unification` epigraph **`"4/4 model-internal · 0/4 zero-fit"`**; plus `1,461` source-theory volumes; `live.trureturing.org` tracks **`19,022` truth nodes** (`36,865` total / `28,774` edges), `8` spiral galaxies, `17` public repos, **`8` functional departments** + Voice Guide **Alexandra** | `trureturing-books@b83ae321` & `live.trureturing.org` | 2026-11-27 / 11-28 |
| Outreach & Publishing | Scholars, Mathesis & OEIS | **`1,049`** contacted / **`485` replied (`46.2%`**; `1,034`/`478` filtered, ~`299` domains / `47` countries), **`316` positive (`697` quotes)**, **`223` collaborating (`44` co-authoring)**, **`70` credited/acknowledged**, **`66` declined/stop-outreach immediately honored**, `1` journal paper (*RAIRO-ITA* 60, 29), **`17` identity-checked collaborative arXiv preprints (`16` externally coauthored)**, **`21` OEIS entries**; `mathesis-papers` **`237` repos (`236` public + `1` private)** / **`225` public collected papers** (`224` pinned Lean links, `218` Zenodo DOIs, **`1,534` statements**, `60` bilingual reading editions, `43` slide decks, `42` videos, **`756` shared formalization requests / `138` merged PRs**), **double-zero honesty: `0` Mathesis peer-review acceptances & `0 / 1,534` independent verifier receipts** | `trureturing-outreach@d22e63c8` & `mathesis-papers/catalog@293dc68c37` | 2026-11-27 |
| Methodology Audit | Human-in-the-loop `v1.0` benchmark & gate audit | **`N = 30` three-family blinded benchmark** (`90` evals, Kendall `W = 0.828`): H+AI beats autonomous AI **`260 / 300` (`86.7%`)** (`p = 0.0012, 0.0149, 3.2×10⁻⁵`), compresses score SD **`2.3–4.2×`** vs. unverified human preprints, backs **`10/10`** papers formally (vs. `1/10` human, `0/10` autonomous AI; `165` vs `119` vs `1` theorem blocks); **`20`-claim ablation**: cross-family prose consensus leaves **`20%`** review slop, **executable counterexample gate** cuts FPR **`30% → 0.0%`** (`100%` precision, `94.7%` F1, `95.0%` accuracy, Fisher `p = 0.000119`); **`24,925`-PR audit**: `8.0%` (`1,995`) closed unmerged pre-admission, **`59.6%`** (`557/935`) of latest `1,000` merged PRs needed multi-commit repair (median `31.9 min`); `33`-hr trace: `31` brief human messages (~`1,730` zh chars) guided `6` Lean 4 units and preserved `52` early refutations | `mathesis-papers/human-in-the-loop-automated-research@812c64de9e` | 2026-11-27 |
| RH Provenance & Frontier | Classical RH credit, replay & red zone | Nov 20, 2026 **Levent Alpöge** released his Lean `4.33.1` 5-theorem proof (`175,187` modules, `17.37M` lines, `leanprover-community/riemann-hypothesis`); Nov 21 Lean/Mathlib communities certified classical `RiemannHypothesis`, while independent 5-theorem audits checked Dirichlet GRH; **`the-omega-institute/riemann-hypothesis@c2dabc97`** built the **`8,490`-shard CI & `./verify` replay** (`8,558` `.tar.zst` assets); `riemann-hypothesis-book@ebd24a4d` is the bilingual companion guide; inside `trureturing` only the integer Hankel equivalence is proved; **Extended RH, Grand RH, zero simplicity, and pair correlation remain `OPEN`** | `the-omega-institute/riemann-hypothesis@c2dabc97` & `riemann-hypothesis-book@ebd24a4d` | 2026-11-27 |
| AI Employee Ops | Nine roles, December rehearsals & stage | **6 core roles `82 / 99` (`82.8%`**, `+27 pp` WoW): Donna `14/15` (`@chronoai_frontdesk_bot` / `@flowerassis_bot`), Finance `24/28` (`34-min` clean install, `17` permanently human), Social `12/14` (test account `15` straight days at `3–6` posts a day, company account from Dec 9; fastest urgent image-text post `44 min`), Community `10/12`, **HR `14/20` (honestly audited down from `15/20`)**, Admin `8/10`; **+ 3 standalone watchdogs** (#7 Sentiment `6/7`, #8 KB `3/3`, #9 Monday Retrospective Analyst `11/11`) = **9 roles `102 / 120` (`85.0%`)**; full audit `15` live agents / `89` scheduled tasks / `931` passing tests; the December rehearsals ran open bookings, guest Q&A, seat booking and check-in, and flower-basket delivery end to end; **`0` external paying merchants yet** | `nyxid-nyxbot-trials@df5ef47` & `chrono-goals@35d7cfd` | 2026-11-27 |

## Public Data Update

This section reports subsequent readings from public sources. Each figure has its own date and scope.

<!-- research-sync:ecosystem:begin -->
As of **December 10, 2026 at 10:57 UTC**, GitHub reports **3,118 public repositories** across the organizations below.

| GitHub organization | Public repositories |
| --- | ---: |
| `ChronoAIProject` | 57 |
| `chrono-harness` | 26 |
| `getheca` | 3 |
| `aevatarAI` | 26 |
| `the-omega-institute` | 60 |
| `mathesis-papers` | 290 |
| `lean4human` | 2,656 |

| Core repository | Latest public stable release tag | Commit |
| --- | --- | --- |
| `ChronoAIProject/NyxID` | `v0.79.0` | `976a8c137b713be16973e4b78268e1a634361b83` |
| `ChronoAIProject/Ornn` | `v0.18.0` | `c93036d6be7cb19c7ca3294da930594978714fd6` |
| `ChronoAIProject/cma` | `v0.12.0` | `8f5ba69408321dce6be7ab5cd1de87f1f1b2b395` |
| `chrono-harness/chrono-harness-runner` | `v0.1.41` | `65a1ae478798e0fd4057c9cc0d8b282bcdd37d61` |
<!-- research-sync:evidence {"observed_at": "2026-12-10T10:57:50Z"} -->
<!-- research-sync:ecosystem:end -->

<!-- research-sync:lean4human:begin -->
Lean4Human's public overview, updated at **December 10, 2026 at 10:56 UTC**, records **1,706 problems**, with **433 unproved**, **778 proved**, and **495 disproved**. The platform lists **7 inscribed discoverers**.
<!-- research-sync:evidence {"observed_at": "2026-12-10T10:57:50Z", "updatedAt": "2026-12-10T10:56:25.669Z"} -->
<!-- research-sync:lean4human:end -->

<!-- research-sync:monographs:begin -->
The table records the monograph revisions and their Lean pins retrieved at **December 10, 2026 at 10:57 UTC**. The declaration count uses unique lockfile identifiers and includes the theorem entries.

| Monograph repository | Book commit | Pinned Lean repository and commit | Frozen declarations | Theorems |
| --- | --- | --- | ---: | ---: |
| `the-omega-institute/trureturing-books` | `19409d953240245a8564563cdc5e613214330697` | `the-omega-institute/trureturing@6aa43be79671d2c0030c0ab205e0313aabeb6d16` | 4,063 | 3,821 |
| `the-omega-institute/mmm-books` | `0bd7a3ec3f81039f863f9996bbcc65bad3709bb9` | `the-omega-institute/trureturing@9edc8c95a8ca61c47febf9807c2cb4b1da6ba202` | 464 | 464 |
<!-- research-sync:evidence {"observed_at": "2026-12-10T10:57:50Z"} -->
<!-- research-sync:monographs:end -->

<!-- research-sync:pages:begin -->
The public Pages catalogue displays **2,723 mathematical problem resolutions** in its release snapshot from source commit `a1d32b5d`, including **1,829 proofs** and **894 refutations**. Each result retains its question, exact statement and proof materials.
<!-- research-sync:evidence {"observed_at": "2026-12-10T10:57:50Z", "sha": "a1d32b5d070bb55525b43c169cf95a3546cf72f4"} -->
<!-- research-sync:pages:end -->

<!-- research-sync:mathesis:begin -->
The Mathesis catalogue snapshot at **December 10, 2026 at 07:44 UTC** contains **281 public papers**, including **280 with DOIs** and **275 linked to Lean source**, with **1,765 registered mathematical statements**. Readers can trace a paper to individual claims, its source text and supporting materials.
<!-- research-sync:evidence {"observed_at": "2026-12-10T10:57:50Z", "sha": "1d497ff8cd848817205a92e5d586254922c6f558", "snapshot_time": "2026-12-10T07:44:13.657832105Z"} -->
<!-- research-sync:mathesis:end -->

<!-- research-sync:publications:begin -->
The public publication index connects **276 research notes** to **368 distinct research questions**, with every note linking to an exact Mathesis version. A reader can move from a paper to its question, inspect the evidence and use the result in further research.
<!-- research-sync:evidence {"observed_at": "2026-12-10T10:57:50Z", "at": "2026-12-10T07:48:32.995505+00:00"} -->
<!-- research-sync:publications:end -->

<!-- research-sync:activity:begin -->
**Continuous research activity.** From **October 28, 2026 at 00:00 UTC** through **December 10, 2026 at 10:00 UTC**, the record spans **43 days and 10 hours**, with commits in **1,042 / 1,042 complete UTC hours (100.0%)**. The `dev` history of `the-omega-institute/trureturing` at snapshot `a275974e`, grouped by UTC committer timestamp, recorded **48,638 commits** over that period, with a median of **45 commits per hour**. GitHub recorded **10,136 PRs merged into `dev`** during the same period, averaging approximately **233 per day**.
<!-- research-sync:evidence {"observed_at": "2026-12-10T10:57:50Z", "sha": "a275974ef9366855d03efb0bc9545cca8446d5a2", "start": "2026-10-28T00:00:00Z", "end": "2026-12-10T10:00:00Z"} -->
<!-- research-sync:activity:end -->

## Non-Negotiable Public Disclosure Guardrails

1. **Zero funding or budget figures**: No chapter, slide deck, figure, visualization, film, or live concierge response discloses fundraising totals, operating budgets, or figures from which capital scale can be inferred.
2. **Strict brand separation**: Commercial infrastructure belongs to **`ChronoAI`** (`ChronoAI Pte. Ltd.`, Singapore); open formal research belongs to **`The Omega Institute`** (never translated, never co-branded as a commercial venture).
3. **Zero hype, stolen credit, or forged badges**: Never claim external breakthroughs as our own, never blur preprints or open frontiers into peer review or solved claims, never hand-type fake green kernel badges, and explicitly label every strategic position and metaphor as **(Position)** or **(Analogy)**.
4. **No AI model identifiers in prose**: Per publication policy, book text and documentation never cite specific AI model names or vendor model tags.
5. **Sole public contact**: All external communications converge on `contact@chrono-ai.fun` and `https://chrono-ai.fun/`.

## Frozen Lean 4 Declarations Cited in This Volume

Across the four-volume conference edition at pinned commit `548388cd` ([{commit}](trureturing:)), **`25` frozen Lean 4 theorems** are anchored (**`3`** in Volume I including `1` blue zero-axiom theorem, and **`25`** total in Volume III). The volume declaration index below is generated automatically at build time from `trureturing.lock.json`, linking every frozen theorem cited in this book directly to its exact Lean source line:

::: {.stats src="declarations" display="link" group="theorems" format="html"}
Inspect the frozen Lean 4 theorem declaration index for this volume
:::
