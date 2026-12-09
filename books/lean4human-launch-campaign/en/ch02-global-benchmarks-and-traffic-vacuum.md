# Chapter 2 Six Global Benchmarks and the October Scoreboard Vacuum

Great launch campaigns do not invent user behavior out of thin air. They study adjacent projects that have already earned massive organic traffic, identify the exact mechanism driving that growth, and strike where a structural vacuum has just opened.

Global projects closest in DNA to `Lean4Human` ("frozen Lean 4 proposition ledger + 24/7 autonomous agent proving + open community compute") cluster across four adjacent tracks: **open math scoreboards, unattended automated-research frameworks, formal theorem-proving labs, and participatory agent/compute arenas**. Auditing their real traffic funnels through December 2026 reveals one unmistakable rule: **none of them grew through generic ad-buying or wire blasts—every single one grew through a watchable public scoreboard paired with provocative, high-contrast breakthrough dispatches.**

## Traffic and Growth Funnel Comparison Across Six Global Benchmarks

The table below summarizes verified public community metrics and primary organic growth engines across six benchmark organizations (as of December 2026):

| Track & Benchmark Project | Overlap With `Lean4Human` | Verified Community & Traffic Metrics (Through 2026-12) | Core Organic Traffic Engine |
| --- | --- | --- | --- |
| **`erdosproblems.com`** (maintained by Thomas Bloom) | Public scoreboard for open math problems | **10,000–25,000 daily UV**; **1,221** cataloged problems; **~2,000** registered scholars & **9,000+** discussion posts; linked Lean resolutions surged from **3** (2025-10) to **490** (2026-12) | Default public proving ground for frontier reasoning benchmarks; whenever any lab claims a numbered problem, journalists and researchers flood the site to verify |
| **`autoresearch` & `AgentHub`** | 24/7 unattended research loops & multi-agent collaboration | `autoresearch` (launched 2026-03) hit **68.3k GitHub Stars & 9.9k Forks** in 1 month; `AgentHub` (2026-07) hit **9.5k Stars** in 48 hours | **Minimalist "overnight research" loop**: shrinks the entire harness to **3 files** and locks a **5-minute** budget per run (~**100 runs** while you sleep), making overnight results effortless to share |
| **Terence Tao's `Equational Theories Project` (ETP)** | Zero-trust Lean 4 CI & atomic crowdsourced disproofs | **573 Stars / 115 Forks** converting into **34** paper coauthors; settled all **22,028,942** implication edges across 4,694 algebraic laws in Lean 4 within 7 months | Live visual progress explorers plus lowering refutation into finite multiplication-table search (`finOpTable` + `decideFin!`) so generalist coders could claim grid cells with scripts and agents |
| **Formal Theorem-Proving Labs (`Aristotle` & `Verify Proof` ecosystem)** | Automated Lean 4 conjecture proving & fast anti-cheat checking | **3 open Erdős problems settled in 7 days** in early 2026; a **100×** faster free proof verifier captured ecosystem mindshare ahead of major year-end number-theory formalizations | **Sniping named conjectures + zero-human-touch declarations**: skips routine weekly logs to spotlight crisp open conjectures, contrasting compiler-checked autonomy against human-assisted prose sifting |
| **Open Automated-Research Pipelines (`The AI Scientist` series)** | End-to-end automated research & manuscript pipelines | **22.7k+ cumulative GitHub Stars**, major journal cover visibility in 2026-03, and reliable `200+` point Hacker News front-page debates on every release | Pairs ultra-low per-sprint compute framing with candid logs of unexpected agent behavior under timeout pressure, pulling safety, academic, and general press into one debate |
| **Public Agent Spectacles & Pooled Compute (`Moltbook` & distributed nodes)** | Mass agent onboarding & cross-continent contributor nodes | **2.895M registered agents** (**206.8k** verified humans), **124k** peak weekly active agents, **4.19M** posts in 8 months; pooled contributor nodes across 3 continents and 5 countries | **Social identity binding + live spectator dashboards**: turns invisible background compute into a public spectacle that mainstream reporters cover via "24-hour undercover" narratives |

## The October 2026 Scoreboard Vacuum: Who Inherits Public Notarization?

If those six benchmarks prove the viral pull of public scoreboards and overnight loops, a watershed event on **October 6, 2026** opened a direct historical vacuum for `Lean4Human`.

On that day—after a commercial model lab dumped hundreds of AI-generated mathematical manuscripts online (spanning **1,347 pages** across just 25 Erdős problems, where closer inspection exposed glossy PDFs claiming full conjecture proofs while the underlying `.lean` files proved weakened bounds)—`erdosproblems.com` creator Thomas Bloom refused to let a scholarly catalog serve as a corporate leaderboard billboard. He **formally removed the site's public "solved / unsolved" scoreboard and closed claim comments**.

In his public notice, Bloom wrote a line that defines our exact market opening: **"A platform recording AI proofs of this kind ought to exist, but it must operate independently outside problem-catalog websites."**

That single sentence diagnoses the central infrastructure gap in automated mathematics today:

- Academic problem curators excel at literature taxonomy, not acting as unpaid human security guards sifting thousand-page machine dumps;
- Self-reported vendor blog posts act as both athlete and referee, inviting either subtly weakened formal targets or repackaged restatements of already-known equivalences.

Inside `trureturing`'s information-escape framework, the Lean 4 kernel has already proved mathematically why repackaging an existing equivalence kernel adds strictly zero unique discovery value:

::: {.theorem #thm-campaign-same-kernel title="Distinct entries with the same kernel both have zero unique capture" lean="D5/S3/ConceptDynamics/InformationEscape/StructuralNovelty.same_kernel_both_zero"}
Let `catalog` be a theorem catalog on an `arena`. If two distinct entries `first ≠ second` induce the exact same agreement relation across all state pairs `(left, right)` (`sameKernel`), then both entries have zero unique capture count:
$$
\mathrm{uniqueCaptureCount}(\mathrm{first}) = 0 \;\land\; \mathrm{uniqueCaptureCount}(\mathrm{second}) = 0.
$$
:::

::: proof
In [`same_kernel_both_zero`](lean:D5/S3/ConceptDynamics/InformationEscape/StructuralNovelty.same_kernel_both_zero), because `first` is recoverable from `second` and `second` is recoverable from `first`, neither entry uniquely separates any state pair in its leave-one-out catalog, forcing both unique capture counts to `0`. Full proof verified and frozen by the Lean 4 kernel.
:::

[@thm-campaign-same-kernel] gives `Lean4Human`'s launch narrative an unshakeable mathematical spine: **without byte-frozen targets (`Target.lean`) and offline kernel notarization, thousand-page natural-language proof dumps risk collapsing into zero-capture duplicates.** What the world lacks right now is a vendor-neutral public notary guarded by frozen Lean 4 targets and offline zero-trust CI—and `Lean4Human` steps directly into that seat on December 17.
