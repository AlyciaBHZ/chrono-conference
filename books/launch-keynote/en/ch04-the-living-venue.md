# Chapter 4: Street Corner: A Virtual Venue That Runs Itself

> **Schedule update (2026-12-03):** December 17, 09:58 SGT premiere countdown, 10:00–11:00 SGT 60-minute prerecorded English YouTube Premiere. Earlier plans below are historical, not current broadcast or booking instructions; see the [operations record](https://github.com/ChronoAIProject/nyxid-nyxbot-trials/issues/164).

If a company stands on stage boasting that its AI employees can staff your front desk, yet rents a five-star hotel ballroom and hires a row of humans in suits to run its own launch—any sharp skeptic bursts out laughing, and the physicist in row one raises a hand: *"If your machine is so solid, why didn't you let it set out the chairs at the door?"*

So we skipped the hotel, skipped the film crew, and built a permanent, open online launch lobby on our own 3D spatial engine, `chrono-metaverse`: **Street Corner (`street-corner`)**.

![3D overview of the Street Corner virtual lobby showing the ChronoAI reception desk, plaza promenade, and Flower Town entrance](../assets/street-corner.png)

Two clean doors lead inside: the public read-only viewer at `/u/street-corner?view=extended` or one-click open-signup **`NyxID`** entry into the interactive workspace (`invite_code_required: false`, GitHub / Google / Apple; to just watch the premiere, YouTube `@ChronoAIOfficial` needs no login). Official seat reservations run straight through Telegram concierge bot **`@chronoai_frontdesk_bot`**.

Instead of hitting a dead registration form, you walk into a live 3D plaza built on real coordinates. Dead ahead glows the reception desk staffed by AI Concierge **Donna**; along the world-map wall sits **Flower Town** with **2 rows × 9 flower mats (`basket-01`..`basket-18`)**, tended by **Blossom** via Telegram bot **`@flowerassis_bot`**; and rising behind the square stands the **Xingchao (Star Tide)** virtual stadium—not a hand-waved sketch of imaginary circles, but the real `chronoai-lobby` (v40) catalog of **four stands × eight tiered rows totaling exactly `1,108` addressable seats**:

- **By stand**: **North `248`**, **South `248`**, **East `306`**, **West `306`** ($248 + 248 + 306 + 306 = 1{,}108$).
- **By tiered row (`1 → 8`)**: **`144, 144, 144, 140, 136, 136, 132, 132`** (`= 1,108`).
- **Real seat codes**: every seat carries a concrete coordinate (`N1-17`, `E1-20`, `W8-01`), lighting up or clearing in the live 3D venue roughly **`55–81 s`** after a metaverse event fires.

Pull the camera back and the architectural ambition gets even wilder: `chrono-metaverse` (`dev 21e1f93`, November 27, 2026) drives a **four-stage extended broadcast pipeline**—from the physical office cabinet screen (`rb.cabinet-01`), outward to the `1,108`-seat virtual stadium, up to a **`252.8 m × 142.2 m`** sky-screen over Marina Bay Sands, and finally to an Earth-orbital **`5,307 km × 2,985 km`** planetary display. Scale can reach orbit, provided every single chair on the floor locks like a Swiss watch.

## A Five-Step State Machine: Why Two Browsers Cannot Claim Seat `N1-17` at Once

Virtual launches rarely fail because the shaders look dull; they break on **state consistency under rush-hour concurrency**. When hundreds of guests hit the gate ten minutes before curtain, what stops two browsers from locking Seat `N1-17` in the exact same millisecond? And what keeps Guest #1,109 from staring at an ugly 500 error?

The booking ledger is designed for `1,108` seats: each row's occupancy is stored as a string of `0/1`, and every time Donna records a row she reads back only that row's result; a scratch table pushed to `1,500` rows passed all `20` scenarios. The visitor path tightens into five deterministic steps: arrive via lobby link or `@chronoai_frontdesk_bot`, authenticate zero-secret via `NyxID`, clear concierge triage with **Donna**, trigger an atomic four-stand seat lock or Flower Town mat placement, and join the YouTube premiere at 10:00 SGT.

::: {.figure src="ch04-street-corner-flow"}
**Street Corner Five-Stage Guest Flow & Atomic Booking Lock.** Visitors enter via the lobby and `NyxID` (or book directly via `@chronoai_frontdesk_bot`), check in with Donna, branch cleanly into atomic four-stand tiered seating (`1,108`-seat cap) or Flower Town celebratory flower mats (`2 × 9 = 18` slots), and finally join the YouTube premiere at 10:00 SGT.
:::

Rather than asking you to trust prose about concurrency, our client-side deterministic schematic lab `LAUNCH//ARENA` maps all four stands × eight tiered rows (North `248`, South `248`, East `306`, West `306` = `1,108` seats) alongside all `18` flower mats along the world-map wall. Start with the quiet pre-doors floor:

::: {.viz src="launch-arena" preset="lobby" height="500"}
**Street Corner Overview (`lobby`).** Pre-doors architectural map of `street-corner`: four floating glass tiered stands enclose the lobby bowl on all four sides (North `248`, South `248`, East `306`, West `306`—`1,108` open seats across eight rows), with the keynote screen (north), Donna's reception desk (west), Flower Town (east), and `2 × 9` flower-basket mats (`basket-01..18`) along the southern world-map wall positioned *inside* the bowl.
:::

Now throw the doors open. The `booking` card runs an opening arrival surge across the front tiered rows of all four stands. Keep your eyes glued to the collision counter at the bottom: under the atomic lock invariant, **duplicate-seat collisions stay identically `0`**, binding every confirmation token to one unique seat code (`N1-17`, `E1-20`, `W8-01`).

::: {.viz src="launch-arena" preset="booking" height="500"}
**Atomic Seat Lock (`booking`).** Simulates **`N = 720` guests** paused at **`T−30` (minute `45`)**: **`432` seats (`144 × 3`)** cleanly fill rows 1–3 across all four stands in cyan while row 4 stays empty, holding duplicate-seat collisions strictly at `0`.
:::

Next comes the boundary that divides working operations from fragile theater: **what happens when 1,250 guests show up for a 1,108-seat arena?** Glossy virtual stages either crash or silently stack avatars on top of one another. Our routing switch is blunt: seats 1 through 1,108 stay strictly locked inside the four stands, and from Guest #1,109 onward, Donna answers truthfully that the seats are full—no waiting-list promises, no extra chairs; the premiere plays login-free on YouTube (`@ChronoAIOfficial`), so anyone can watch without a seat. In the `overflow` card below, **the hard bar is zero collisions, zero stranded errors.**

::: {.viz src="launch-arena" preset="overflow" height="500"}
**Full-House Overflow (`overflow`).** At 1,250 arrivals, all 1,108 seats across the four stands stay locked with zero collisions while the 142 overflow guests get no seat and go to YouTube to watch the premiere.
:::

## Along the World-Map Wall: Blossom and Eighteen Flower Mats

If the four stands embody concurrency discipline, the **2 rows × 9 mats (`0.6 × 0.6 m` each, `basket-01`..`basket-18`)** lining the world-map wall give an agent-staffed venue its unmistakable warmth. Across Asia, opening days are greeted by celebratory flower stands from partners, contributors, and friends. Rather than baking static decorations into the scenery, we wired every mat as a live spatial target.

![Floor layout of the 2 rows × 9 numbered flower-basket mats lining the Street Corner world-map wall](../assets/lobby-slots.png)

A guest or partner messages Telegram bot **`@flowerassis_bot`**, chooses an arrangement with **Blossom**, and signs a greeting card. Donna verifies the payload and writes straight into `chrono-metaverse`—and roughly **`2.5 minutes`** end-to-end, a unique 3D flower basket with its signed plaque materializes on the assigned mat for every arriving visitor to see.

![Rendered 3D celebratory flower baskets and greeting plaques placed inside the Street Corner lobby](../assets/lobby-baskets.png)

The `basket` schematic card below shows all 18 mats—12 illuminated with placed arrangements and 6 glowing amber awaiting claims. Behind each real basket runs the entire five-layer vehicle: `NyxID` scoped handles, `NyxBot` specialist workflows, and the `chrono-metaverse` write protocol.

::: {.viz src="launch-arena" preset="basket" height="500"}
**Eighteen Flower Mats (`basket`).** Focuses on the 2 rows × 9 numbered mats (`basket-01..18`; 12 placed, 6 open in amber) along the world-map wall, tracing a greeting card from `@flowerassis_bot` and Blossom into a live 3D stand.
:::

## Sixty-Seven Seconds Through Street Corner

For a kinetic tour of the entire visitor arc—from checking in with Donna, across all four tiered stands locking `1,108` seats, to lighting up the `18` Flower Town mats—watch the 67-second (1:07) venue film below.

::: {.film src="from-flower-to-seat"}
**From a Flower Basket to a Seat (Venue Tour Film).** A 67-second (1:07) walkthrough of `street-corner`: Donna's reception guardrails, atomic locking across 1,108 seats on four tiered stands, guests past a full house sent to the YouTube premiere, and Blossom's 18 Flower Town mats.
:::

## The December Rehearsals: The Lobby Flow, Run in Its Real Order

Anyone can draw clean guardrails on slides. Real engineering shows up when you run a dress rehearsal hard enough to make the machinery sweat.

As of **November 27, 2026** (`nyxid-nyxbot-trials@df5ef47`), **Donna**'s concierge flow covers **`14 / 15` (`93.3%`)**. The thirty-question answer bank in Volume IV, Chapter 4 is not loaded into Donna; it serves as the reference for checking the launch's public answers. Donna keeps her own rule, worth ten times "answering everything": **event details are answered only from the event page; anything beyond her authority goes into a note, with no promise made, and is handed to a person.**

On December 2, using the formal event material, we ran the whole flow from open bookings to the post-event replay in its real order (Volume IV, Chapter 5):

- Donna booked, renamed, looked up, and cancelled seats for guests, writing to the booking sheet before every reply while the lobby seats lit up or went dark to match; before the start she sent check-in reminders to booked guests, and a guest who replied "check in" took their seat in the lobby;
- Blossom took the flower-basket orders; when a basket reached the lobby, Donna signed for it and set it on a mat, and the guest received a delivery notice;
- The community assistant posted the bookings-open announcement, answered and logged guest questions, and sent the pre-event reminder and the post-event message.

On December 7, Donna also ran seat booking, seat changes, lookups, and cancellations in Discord direct messages; the Discord entry is on the test server and is not yet public.

Open the full `LAUNCH//ARENA` lab below, drag arrivals from `1` to `1,250`, click any stand or flower mat, and push our lobby until it squeaks.

::: {.viz src="launch-arena" height="560"}
**Full Laboratory: `LAUNCH//ARENA`.** Drag concurrent arrival load (1–1,250), step through all five experiment cards, and click individual stands or the 18 flower-basket mats to inspect atomic locking and the full-house split to YouTube live.
:::

Take your seat as the house lights drop. The first beam hitting the main screen does not illuminate a commercial slogan; it illuminates a proving ground colder than any market and far less forgiving than any press conference—**pure mathematics and the Lean 4 compiler kernel**. Look up at our North Star in Chapter 5.
