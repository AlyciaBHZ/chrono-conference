# Chapter 1: One Team, Nine Scoped Roles—How a Growing Company Hires AI Employees

Most small businesses testing AI star in the same predictable farce: a founder buys one "all-in-one chat box," dumps half the company wiki and a fistful of raw API keys inside, watches it drop two decimals on a customer quote in week one and invent an impossible warranty in week two, then marches everyone back to manual spreadsheets in week three concluding *"AI employees don't work."*

The mistake was never hiring AI employees; it was mistaking an unguarded chat window for an organization. **(Analogy)** Imagine a restaurant kitchen where one line cook holds the gas main, the cash register key, and the restaurant's public social-media password all at the same time—one bad Friday rush burns down the building. Real human teams split cashier, controller, legal counsel, reception, and HR across separate desks with signed limits; handing every master key in the building to one unguarded prompt box asks for trouble and reliably gets it.

## The Live Work Ledger: Four Denominators Laid Bare (2026-11-27)

Preparing the December 17, 2026 virtual launch forced us to run our own company as the live test bench, wiring real small-business roles through `NyxID`, `Ornn`, `NyxBot`, and `CMA`. Any automation percentage quoted without its denominator deserves a tuning-fork tap until it rings hollow. As of **November 27, 2026 (`18:47`, `ChronoAIProject/nyxid-nyxbot-trials@df5ef47`)**, the audit reports four measures.

- **Denominator 1 — Six core small-business roles:** **`82 / 99` (`82.8%`; equal-weight average `83.0%`, `+27 pp` week-over-week)**—the everyday front- and back-office jobs facing any 10-to-50-person shop (advancing from November 25's `77 / 97 = 79.4%` even *after* an honest downgrade in HR).
- **Denominator 2 — Nine standalone AI employee roles:** **`102 / 120` (`85.0%`; equal-weight average `87.1%`)**—adding three cross-cutting watchdog and ops roles broken out into standalone tracking rows: **Sentiment Monitor**, **Knowledge-Base Maintainer**, and Monday's back-row critic, the **Retrospective Analyst**.
- **Denominator 3 — Social & Community operations playbook roster:** **`13` AI employees** (`8` on the X content team; `3` on community—the community assistant, the KB Maintainer, and concierge Donna; `2` on reputation and retrospectives—the Sentiment Monitor and the Retrospective Analyst).
- **Denominator 4 — Full live audit (`audit-2026-11-26.md`):** **`15` live agents** and **`89` scheduled tasks** checked live; the skill tests revised after the audit all pass—`374` state-repo, `182` content studio, `279` community, and `96` retro, **`931`** in total.

At the December 10 dashboard sync, the counts for concierge, community, social, and the three standalone roles were unchanged from November 27. On one social item the facts have already moved ahead of the dashboard: since December 9 the X content team has posted to the company account `@ChronoAI_HQ`, while the dashboard still records "publish to company X" as partial.

### Coverage and Human Review Across Nine Roles

| Role | Coverage | Key Evidence & Audit Boundary |
| ------------------------- | ---------------- | ----------------------------------------------------------- |
| `#1` Concierge **Donna** (+ Blossom) | `14/15` (`93.3%`) | Telegram `@chronoai_frontdesk_bot`; booking, check-in reminder & basket sign-off verified in the December rehearsals; Discord DMs: booking, seat change, lookup & cancellation tested Dec 7 on the test server, not yet open to the public; requests beyond its authority are logged, not promised, and handed to a person |
| `#2` **NyxBot Finance** | `24/28` (`85.7%`) | Plus `17` permanently human items (wires, tax, payroll); clean-account install `34 min` (2nd pass, `10` confirmations, `8` approvals); real bank balances + demo ledger, `0` paying merchants |
| `#3` Social **Auto-X** | `12/14` (`85.7%`) | X: test account published `77` posts Nov 17 – Dec 8 (`3–6` a day for `15` days in a row from Nov 23), then moved to the company account `@ChronoAI_HQ` on Dec 9, `12` posts as of Dec 11 14:30; unplanned image-and-text posts can be rushed; high-risk posts & contested replies stay human |
| `#4` **Community Ops** | `10/12` (`83.3%`) | Skill `4.39` + `reply-queue 0.3` (as of Dec 3); answers questions on the official Discord server; the launch notices, reminders, Q&A logging & post-event messages were rehearsed end to end on the test server (Dec 2); conflict mediation & ban appeals stay human |
| `#5` **HR Pack** (`chrono-hr`) | **`14/20` ↓ (`70.0%`)** | **Honestly downgraded from `15/20`**: Nov 26 audit caught PDF resume failure on `hr-04` (manual paste required); pay bands, formal offers & terminations stay human |
| `#6` **Admin** | `8/10` (`80.0%`) | Up from `5/10`: `09:00` weekday SG brief, recurring reminders, and office door/lighting controls live; legal seals, statutory filings & major procurement stay human |
| **Six Core Roles Subtotal** | **`82/99` · `82.8%`** | **Equal-weight avg `83.0%` (`+27 pp` WoW); `17` items sit behind human gates or open roadmap gaps** |
| `#7` **Sentiment Monitor** | `6/7` (`85.7%`) | Skill `1.3`; hourly Discord/X watch + `22:15` digest; on Discord it currently watches only the test server |
| `#8` **KB Maintainer** | `3/3` (`100.0%`) | Skill `1.14`; checks KB and FAQ sources daily at `10:00` and `22:00`, with previews on demand for the owner; since Dec 1 also maintains product capability facts |
| `#9` **Retrospective Analyst** | `11/11` (`100.0%`) | **Added Nov 27**: grades all peers every Monday via `40`-item masked samples, `7`-peer X benchmarks, and per-agent unit cost; delivered its first formal weekly retrospective Dec 7 |
| **Nine Standalone Roles Total** | **`102/120` · `85.0%`** | **Equal-weight avg `87.1%`; `17` high-risk finance actions stay permanently human outside both counts** |

Put autonomous execution beside human authority in one sharp frame, and any founder sees in three seconds why the division holds up at 9:00 AM Monday:

::: {.figure src="ch01-human-ai-boundary"}
**AI Employee Execution vs. Human Authority Boundary.** Left (cyan): `102 / 120` covered workflows across `9` standalone roles alongside the `Six-core 82/99 · 82.8%` subtotal, listing six routine tasks (intake, triage, drafting, booking locks, ledger reconciliation, and scheduled posts). Right (magenta): four locked authorities retained strictly by humans (capital release, external legal commitments, unapproved press claims, and irreversible revocations).
:::

## Why Demoting HR From 15/20 to 14/20 Buys More Trust Than a Green Dashboard

**(Position)** A dashboard that only ever climbs is not engineering telemetry—it is propaganda. On November 26, 2026, a strict evidence audit of the HR pack caught that screening workflow `hr-04` could not read PDF resumes without a human copying and pasting text by hand. Rather than burying a footnote saying *"minor limitation, counts as demoable,"* the owner flipped `hr-04` back from `done` to `part`, dropping HR openly from `15/20` to **`14/20` (`70.0%`)**. That voluntary demotion is worth more than ten flashy slides: it proves the green cells mean what they claim.

The exact same rigor governs runtime permissions. Safe 24/7 staffing never rests on begging a prompt *"please don't wire money out of the bank."* **(Analogy)** A bank does not print the main vault combination inside the teller handbook and pray for good manners—it bolts the teller window to a **preset cash-drawer limit of zero outbound wires**: the clerk can count slips, reconcile invoices, and stack payment vouchers, yet the drawer physically lacks the brass key to move cash out of the building. Under `NyxID`, our finance agent literally holds zero token scope capable of initiating a wire transfer. The sharpest thing it can do is lay a reconciled exception sheet, cashflow draft, and staged payable summary inside a human approval queue for a ten-second decision.

Audit the live `six-roles` workbench card below to inspect the updated November 27 ledger, honest downgrade, and human gates:

::: {.viz src="ai-team-work-ledger" preset="six-roles" height="500"}
**AI Workforce Readiness Snapshot (`six-roles`).** Interactive breakdown of the November 27, 2026 ledger (`82 / 99 = 82.8%`, equal-weight `83.0%` across six core roles; `102 / 120 = 85.0%` with three standalone watchdogs), surfacing the candid HR `15/20 → 14/20` downgrade and every explicit human gate.
:::

With all nine roles and four denominators nailed to the board, Chapter 2 steps onto the floor guests touch most, where not one false word can slip through—watching Concierge **Donna** and flower-shop assistant **Blossom** write to the sheet first and reply second, and hold `1,108` virtual seats and `18` basket spots.
