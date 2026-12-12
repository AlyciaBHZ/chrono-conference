# Appendix B: Launch Quality Gates, December Rehearsal Records, and Preflight Checklist

> **Update (2026-12-11):** The launch premieres on YouTube on December 17, 10:00–11:00 SGT ([operations record #164](https://github.com/ChronoAIProject/nyxid-nyxbot-trials/issues/164)). The second table records the service flow the December rehearsals ran through, and the third checklist is the preflight check written from those rehearsals.

Never declare readiness by gut feeling. The three checklists below bind every automated publication gate across all four conference books, **the rehearsals actually run in December 2026**, and **the preflight check written from them** into one hard ledger—nothing freezes for release until every row has a real program exit code, a rehearsal record, or visual inspection behind it.

## I. Publication & Media Automated Gates

| Gate Axis | Authoritative Command | Pass Requirement |
| --- | --- | --- |
| Structure, Parity & Lean Lock | `./tbook check` (all 4 visible books) | `0` errors, `0` warnings; every `lean=` resolves to a frozen `theorem`, zero `UNVERIFIED` |
| Source-Only Git Hygiene | `./tbook artifacts check` | `0` tracked derived SVGs, stills, or build outputs |
| Static Figures & Mobile Legibility | `./tbook fig build --check` & `./tbook fig list` | All 27 computed figures pass asserts and bilingual checks; smallest phone label $\ge 10.0\text{ px}$ |
| Interactive Labs & Slow-Frame Tests | `node tools/node/viz-validate.mjs`, `./tbook test --slow` & `VIZ_SLOW_FRAMES=1000` | All 7 labs pass `stageFirstChecks`, independent algorithm assertions, and `openStill` checks |
| Bilingual Slidev Decks | `node tools/node/slides-check.mjs` & `./tbook build slides` | All 4 decks (`66` slides per language, `132` bilingual pages total) page-aligned zh/en, `0` overflow, `0` system-font fallback, matching PDF page counts |
| Deterministic Explainer Films | `TBOOK_FILMS=require ./tbook build films` | All 6 films (flagship + 5 shorts) pass zero `Q()` mismatches, synced bilingual subtitles, posters $\le 300\text{ KB}$ |
| Full Multi-Format Export | `./tbook build html pdf epub site` | HTML, screen & print PDFs (plus academic PDFs for Volumes I & III), EPUB (`epubcheck` clean), and site pages visually inspected |

## II. Completed Field Evidence: Nov 26 Operational Audit and the December Rehearsals

| Audited Run | Recorded Outcome & Measured Telemetry | Defects Exposed & Concrete Fix |
| --- | --- | --- |
| Live Ops Audit (`audit-2026-11-26.md`) | Audited **`15` live agents, `89` scheduled tasks**, and **`931` passing automated operational tests** (`374` state-repo, `182` studio, `279` community, `96` retro) | Strict Nov 26 audit caught HR `hr-04` PDF-reading limit and honestly downgraded HR `15/20 → 14/20`; on Discord, the Sentiment Monitor currently watches only the test server |
| Dec 2 Full-Flow Rehearsal (formal material, [record](https://github.com/ChronoAIProject/nyxid-nyxbot-trials/blob/main/docs/community-event-ops/tests/fullflow-rehearsal-20261202.md)) | Open-booking announcement, booking, guest Q&A, pre-event reminders, flower-basket delivery and sign-off, check-in, and the post-event thanks and replay ran end to end in their real order | Every problem the rehearsal turned up went into the preflight check (the third checklist) |
| Concierge Donna (Dec 2, Telegram) | Booking, nickname change, lookup, and cancellation each write to the registration sheet before the reply, with the lobby seat lighting up in sync; the check-in reminder goes to guests who booked, and once a guest replies `"入座"` ("seated"), the registration sheet, the "Current" page, and the lobby all agree; an early check-in is refused | The check-in reminder's cutoff follows the announcement's actual send time |
| Flower Assistant Blossom (Dec 2) | Guests order in one tap; when the basket reaches the lobby, Donna signs for it and places it in order from `basket-01`, and the guest gets a delivery notice | Clear old test basket orders before starting; attach a link whenever a specific product is mentioned |
| The Community Assistant (Dec 2, Discord test server) | The open-booking announcement matched the formal draft word for word; guest questions are checked against the FAQ before answering, and every question is logged in the `Questions` table; the pre-event reminders and post-event thanks and replay were all delivered | Rehearsal questions are tagged `data_origin=rehearsal` to keep them apart from real ones |
| X Content Team Rush Promo Post (Morning of Dec 3, X test account) | Slotted into the day as a "rush": after writing, artwork, mechanical checks, fact review, and tone review, the high-risk draft went out once a person confirmed it | Must-send items do not count against the quota; material states facts directly; a company post's body must mention ChronoAI |
| Concierge Donna (Dec 7, Discord DMs) | The greeting gives only a few example phrases; booking, checking open seats, changing seats, asking the event time, looking up, and cancelling all worked | The Discord entry is on the test server and is not yet open to the public |

## III. Preflight Checklist (From the December Rehearsals, for the Next Event)

Full details are in the [preflight and deployment guide](https://github.com/ChronoAIProject/nyxid-nyxbot-trials/blob/main/docs/community-event-ops/preflight-runbook.md). Every row comes from what the December rehearsals worked out.

| Check | Pass Condition |
| --- | --- |
| Check script `preflight.py` | `0` FAIL; each WARN written into this run's record; a formal launch uses `--mode formal`, where test data and temporary changes both count as FAIL |
| Owner decisions | Run start and show start times, test accounts, external channels, whether the lobby link opens outside the organization, and the replay link: start only when all five have answers |
| Fixed times | Waits compare numbers; after running, check the printed scheduled time; two scheduled messages at least `5` minutes apart |
| Check-in reminder cutoff | The cutoff takes the announcement's actual send time; before creating the task, confirm it will reach more than `0` people |
| Scheduled-task quota | Free slots at least what this run needs plus `3`; back everything up before deleting old tasks |
| Test data | All test basket orders "Cancelled"; Donna's "Current" page empty (guest accounts run `/cancel` themselves); every rehearsal row in the question sheet tagged `rehearsal` |
| Wording of material | All material states facts directly; the check script finds no "changed to," "updated to," or "after the update" |
| Persona and preload limits | Persona within `2,000` characters, Role within `2,048` characters; the `6` preloaded files total less than `65,536` bytes, read back after release |
| Flower-shop bridge | In the health check, metaverse writes, auto-advance, and the lobby listener are all on |
| Official channel binding | Bind and accept it first, then create the announcement, reminder, and post-event tasks |
| Same-day Auto-X posts | Mark it "urgent" and state the product attribution; read every version after the writer delivers drafts and before publishing |
| Close-out | Disable this run's tasks and read back; revert temporary changes and read back; tag remaining question rows `rehearsal`; write the stats into the rehearsal record |

Only when every row across all three checklists turns honestly green—and the rendered figures, slides, interactive labs, and book spreads pass inspection with our own eyes—does this virtual launch, built on our own agent stack under human review, earn its opening line: **Build for what comes next.**
