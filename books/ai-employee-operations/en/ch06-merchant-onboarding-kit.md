# Chapter 6: Hire One for Your Store—Five-Step Merchant and Partner Playbooks

Watching another team hand a global launch to nine scoped AI employees is entertaining, yet every pragmatic founder closes the tab with one blunt question: **"I don't run a math institute or a research lab—I run a storefront, a design shop, an e-commerce brand, or a twenty-person studio. How do I hire my first AI employee without wrecking my books?"**

Delivering our first live external merchant sits at the top of `chrono-goals/goals/chronoai-first-merchant.yaml`, paired with complete candor about today's line: **in the `2026-11-27` baseline snapshot, our six core roles stand at `82 / 99` (`102 / 120` with three watchdogs); by `2026-12-09`, `NyxBot` Finance reached `26 / 28` (`92.9%`, plus `17` permanently human items, `20 / 23` acceptance checks passed) verified on real bank balances and real receipts written to demo/isolated test ledgers; as of `2026-12-10`, external paying merchants remain `0`.** Joining our first pilot cohort means sitting at the same workbench beside ChronoAI's architecture engineers auditing real logs every week instead of vanishing into a self-serve ticket queue.

## Why Week One Starts With Two Roles—and Why Safe Setup Takes 34 Minutes, Not "15-Minute Magic"

**(Analogy)** When you build a car, you test the brakes and speedometer before bolting on six extra cylinders. Automation projects blow up when a business tries to rewire every department on Monday morning. Start instead with the **two-role merchant starter pack**—and add a Monday **Retrospective Analyst** once the first fortnight runs clean:

1. **Front-Desk Concierge (modeled on Donna, `14/15`):** Absorbs repetitive hours, pricing, booking, and verified FAQ traffic—stopping cold and escalating custom quotes, refund disputes, or off-script promises straight to a human.
2. **Back-Office Ledger Clerk (modeled on `NyxBot` Finance, `24/28` on Nov 27 → `26/28` by Dec 9):** Handles daily receipt logging, month-end cloud bill reviews, and payment-draft preparation, catching duplicates, missing receipts, and anomalies in a three-minute nightly owner brief—holding **zero authority to wire cash, move bank funds, or file statutory taxes**.
3. **Kitchen-bench honesty on setup time—two real paths and their trade-off:** The legacy three-specialist split-privilege install took **`34 minutes`** on pass two (`10` confirmations and `8` explicit approvals). On December 3, the single-entry Finance Lead path (`onboarding 0.22`) reached duty in **`9 min 12 sec`** and logged its first receipt in **`11 min 17 sec`** (`0` questions, `1` Google authorization)—with explicit caveats: **measured in full-access mode where the platform auto-approves confirmation cards (default confirmation mode timing is not yet measured), and trading away one layer of platform-enforced read-only separation.** Stores can choose strict split-privilege or faster single-entry according to their risk appetite.

Compress the entire rollout into five verifiable steps:

::: {.figure src="ch06-merchant-onboarding-steps"}
**Five-Step Merchant & Partner Onboarding Path.** Open public `NyxID` signup (`v0.78.0`, `invite_code_required: false`), bind live customer channels (`9` live types / `10` adapters, expanding to `11` types / `12` adapters on `dev 0.79.0`), install a two-role starter pack from `Ornn` (`163` public skills), weld human write gates and daily spend ceilings (`1 credit = 1 USD` or BYOK), and run a 14-day audited pilot.
:::

Switch to the `merchant` card below to filter the full launch roster into the clean two-role starter footprint built for external stores:

::: {.viz src="ai-team-work-ledger" preset="merchant" height="500"}
**Merchant Adoption Mode (`merchant`).** Filters the AI employee work ledger to the recommended two-role starter pack totaling **`38 / 43 = 88.4%`** (Concierge Donna `14/15` + `NyxBot` Finance `24/28`), candidly displaying **`0` external paying merchants** alongside every non-negotiable human approval line.
:::

## Five-Step Deployment Checklist (First Live Production Run in Two Weeks)

| Step | Action | Tool / Entry Point | Exit Gate (Do Not Advance Until Green) |
| --- | --- | --- | --- |
| **Step 1** | Open `NyxID` workspace & zero-secret vault | [`https://nyxid.ai/`](https://nyxid.ai/) (open signup) | Connect read-only calendar/ticketing/ledger feeds; confirm `0` plaintext keys in context |
| **Step 2** | Bind live customer channels | `NyxID` `9` live channel types (`11` on `dev 0.79.0`) / `nyx-assistant-sdk v0.2.4` | Round-trip test messages across Telegram, Slack, Lark, or web widget with `0` drops |
| **Step 3** | Install two-role starter skills from `Ornn` | [`ornn.chrono-ai.fun`](https://ornn.chrono-ai.fun/) + [`nyx-skills`](https://github.com/ChronoAIProject/nyx-skills) | Verify AgentSeal scan pass, pin immutable versions, audit `NyxID` scopes (`34`-min split-privilege install verified; single-entry `0.22` `9:12` / `11:17` in full-access mode, default confirmation mode unmeasured) |
| **Step 4** | Weld spend caps & human approval gates | `NyxID` Credits cap + write gates | Set daily credit limit; pass **`10 / 10`** adversarial refund & off-script refusal drills |
| **Step 5** | Run 14-day audited shadow/pilot trial | `CMA v0.12.0` (`Apache-2.0`) audit logs + 3-min daily review | 14 straight days with `0` unauthorized writes and `0` invented claims before adding `#9` Retro or more roles |

Four storefront-ready capabilities just landed on **`NyxID dev 0.79.0`**, turning the sharpest small-business boundary headaches into built-in plumbing. First is **per-bot guest audience access (`nyxbot:guest-audience-v1`, `#3004`, `173` files)**: walk-in customers can message your store concierge without ever joining your internal workspace, while the bot appends only validated bookings into owner-policy-scoped Google Sheets with full org-admin readback and audit trails.

Beside it, **Meta Messenger and Instagram customer inboxes (`#2902`, feature-flagged)** expand `NyxID` to **`11` channel types (`12` adapters)** so high-traffic retail DMs pass through the exact same zero-secret proxy; **named org approvers (`#2996`/`#3005`)** bind every sensitive release to an accountable owner rather than an unowned group thread; and **up to `8` admin-selected built-in `Ornn` skills (`#2432`)** lock down baseline store discipline on day one instead of relying on ad-hoc manual pins.

## Three Ways to Join (Sole Inbox: `contact@chrono-ai.fun`)

- **First Pilot Merchants:** Send a note under 200 words naming your industry, your two sharpest repetitive workflows, and the red lines no agent may cross.
- **Deployment & Integration Partners (Temporary-Keycard Handoff):** **(Analogy)** When an HVAC technician services an apartment, the owner does not hand over the safe combination—they issue a temporary keycard active from 2:00 PM to 5:00 PM. Agencies, ERP consultants, and independent studios contract directly with clients on setup and operations fees without touching raw passwords: the client issues a narrow, expiring `NyxID` capability handle (`55` built-in services / `42` OpenAPI-to-MCP specs) and revokes it on handoff (~**`2.1 s`** `CMA` hot convergence). Once verified, repeatable vertical skills can be scanned and version-pinned in `Ornn` (TS `0.4.0` / Py `0.2.0` SDKs) for the next client—direct client contracting is open today, while platform dispatch and escrow stay on the roadmap.
- **Open-Source Skill Authors:** Contribute tested vertical skills and regression checks directly to `ChronoAIProject/nyx-skills`.

Open the full **`OPS//LEDGER`** workbench below to inspect the live workflow counts, honest downgrades, and human gates, fire simulated off-bank sensitive-question or unauthorized-refund probes, and switch freely between the full team and the two-role merchant starter view.

::: {.viz src="ai-team-work-ledger" height="560"}
**Full Laboratory: `OPS//LEDGER`.** Inspect live AI employee coverage, candid downgrades, and human approval gates, simulate off-bank sensitive questions and unauthorized-refund blocks, and switch between the countdown view of December's **`5` milestones** (the `12-02` full-flow rehearsal, `12-04` booking open, the `12-07` Discord direct-message rehearsal, `12-09` the company X account starts posting, and the `12-17` YouTube Premiere) and the two-role merchant starter view (`38 / 43 = 88.4%`).
:::

[Appendix A](appendix-a-social-and-press-kit.md) and [Appendix B](appendix-b-acceptance-and-rehearsal.md) close this volume with bilingual Chinese–English copy and the verified Media Fact Sheet, plus the publication gates, the December rehearsal records, and the preflight checklist. Here is to hiring an AI employee that clocks in Monday at 9:00 AM—and always knows exactly where to hit the brake.
