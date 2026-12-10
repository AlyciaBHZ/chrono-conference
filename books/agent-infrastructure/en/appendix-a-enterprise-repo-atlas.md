# Appendix A: Complete Six-Organization Repository Atlas

To ground every claim in the ChronoAI 2026 Virtual Launch edition, we enumerated all six affiliated GitHub organizations via paginated GitHub API audit on **November 27–28, 2026**—keeping commercial infrastructure under **ChronoAI Pte. Ltd.** strictly separate from independent basic research and open papers under **The Omega Institute**—mapping exactly **`539` repositories** to their true brand boundary and architectural home.

## Six Organizations and Brand Ownership (`2026-11-27/28` Audit: `539` Repos)

| GitHub Organization | Exact Repos | Brand Identity & Scope | Representative Flagship Repositories & Lineage Notes |
| --- | ---: | --- | --- |
| `ChronoAIProject` | **`150`** | **ChronoAI** commercial & infrastructure hub | `NyxID`, `nyx-assistant-sdk`, `nyx-assistant-browser-extensions`, `Ornn`, `nyx-skills`, `cma`, `chrono-metaverse`, `chrono-cd` (private), `consensus-rnd` (`sshx`), `nyx-homeassistant-node`, `video-event-monitor`, `nyxid-esp-panel`, `nyxbot-finance`, `nyxid-nyxbot-trials`, `chrono-company-slides`, `chrono-goals`, `Branding`, `chrono-conference` *(legacy monorepo archived `2026-11-22`; active home at [chrono-harness](https://github.com/chrono-harness/))* |
| `the-omega-institute` | **`59`** | **The Omega Institute** independent research imprint | `trureturing`, `trureturing-tools` (hosting `StrataLint`), `trureturing-live`, `trureturing-books` (`3` monographs, **`344` bilingual pages/lang**, **`347` incl. prefaces**), `trureturing-books-template`, `trureturing-outreach`, `trureturing-source-theories`, `mathesis`, `riemann-hypothesis`, `riemann-hypothesis-book`, `automath` |
| `mathesis-papers` | **`237`** | **The Omega Institute** open source-backed papers | Live Mathesis API serves `225` collected papers (`224` with Lean links, `225` PDFs, `1,534` registered formal statements, **`218` Zenodo DOIs**; `0` formal peer-review acceptances & `0` independent verifier receipts), plus `human-in-the-loop` automated-research methodology manuscript (`2026-11-27/28`) |
| `chrono-harness` | **`25`** | **ChronoAI** active home for modular Rust judges | All `25` public non-archived repos replacing archived monorepo: `chrono-harness-main`, `chrono-harness-instructions`, `20` independently versioned Rust component repos (**`v0.1.3`–`v0.1.22`**, `21` prebuilt binaries/platform, **`540` Rust files with `verus!` macros**), and Copier `v0.1.52` |
| `getheca` | **`7`** | **ChronoAI** local-first orchestrator org | Public release artifacts and site *(core `getheca/heca` source repository remains private/internal)* |
| `aevatarAI` | **`61`** | Event-driven distributed actor heritage | `aevatar` (`1.31M` LOC C#, `16,366` test assertions as of `2026-10-12`) |
| **Total (6 Orgs)** | **`539`** | **Strict commercial vs. research separation** | `150 + 59 + 237 + 25 + 7 + 61 = 539` |

> **Dated engineering cadence snapshots (cutoff windows preserved verbatim):** Across `2026-09-20` to `2026-11-19` (`60` days), **`74` active repositories** logged **`141,624` commits** (`90,295` in the final 30 days, maintained by ~15 human engineers plus agents; local repos have accumulated >`13,700` additional commits since `2026-11-19`). Across the `2026-09-08` to `2026-11-07` 69-repo explicit bot/agent split, explicit bot/agent accounts accounted for **`36,819 / 105,363` (`34.9%`, ~`35%` lower bound)**.

## Public Data Update

This update uses GitHub’s public repository counts and lists public releases for core repositories.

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

## Mapping From Source Repos to the Four Conference Volumes

1. **Volume I (*Build for What Comes Next*)**: Synthesizes `chrono-company-slides` (`data/facts.json`, `BP.md`), `Branding`, `chrono-goals` (`goals/chronoai-launch-event.yaml`), `chrono-metaverse`, and `trureturing` headline telemetry.
2. **Volume II (*The Complete Vehicle*)**: Maps directly onto `NyxID`, `nyx-assistant-sdk`, `nyx-assistant-browser-extensions`, `Ornn`, `nyx-skills`, `cma`, `getheca`, [chrono-harness](https://github.com/chrono-harness/), `consensus-rnd` (`sshx`), `chrono-metaverse`, `chrono-cd`, `nyx-homeassistant-node`, `video-event-monitor`, and `nyxid-esp-panel`.
3. **Volume III (*The Ratchet of Logic*)**: Pins directly to `the-omega-institute/trureturing` at commit [{commit}](trureturing:), spanning `trureturing-tools`, `trureturing-live`, `trureturing-outreach`, `trureturing-books` (`344` bilingual pages/lang, `347` incl. prefaces), `trureturing-source-theories`, `mathesis`, `mathesis-papers` (`218` Zenodo DOIs), `riemann-hypothesis`, `riemann-hypothesis-book`, and `automath`.
4. **Volume IV (*Handing the Launch to AI Employees*)**: Draws directly from `nyxid-nyxbot-trials@df5ef47` (`82/99` across `6` core roles, `102/120` across `9` standalone roles, `2026-11-27` 12-stage dress rehearsal `11/12` pass), `nyxbot-finance` (`24/28`), `chrono-hr` (`14/20`), and `chrono-goals/goals/chronoai-first-merchant.yaml`.

Every public repository is open for commit-level checkout and independent verification; private repositories (`getheca/heca`, `chrono-cd`) and pending root licenses (`chrono-harness` org) are called out explicitly in [Appendix B](appendix-b-security-and-readiness.md).
