# Chapter 2: Donna and Blossom—Front-Desk Guardrails That Never Bluff

Reception is the easiest job at any event to belittle. People who have never run a thousand-guest event picture reception as a smile and a "welcome"; anyone who has worked a ticket gate knows reception is the event's **first seawall**—one oversold seat, one flower basket bearing the wrong name, or one offhand promise of a feature the company does not have, and any one of them can blow a hole through the launch's credibility within ten minutes.

Inside the 3D `street-corner` lobby, two AI employees with clearly separated duties hold that seawall: ChronoAI's concierge **Donna** (Telegram `@chronoai_frontdesk_bot`) and the flower-shop assistant **Blossom** (now named ChronoAI Flowers, Telegram `@flowerassis_bot`). Guests message Donna on Telegram to book, change, look up, or cancel a seat; before the show they get a check-in reminder, and replying `"入座"` ("seated") puts them in their own seat. Flower baskets are ordered from Blossom in one tap; when a basket reaches the lobby, Donna signs for it, and a basket bearing the sender's name appears on the lobby page. Donna runs two skills: seating, `chronoai-front-desk-seating` `0.8`, and receiving, `chronoai-front-desk-receiving` `0.5` ([front-desk record](https://github.com/ChronoAIProject/nyxid-nyxbot-trials/blob/main/agents/chronoai-front-desk/front-desk-agent.md)).

The launch premieres on YouTube on December 17, 10:00–11:00 SGT. Donna's and Blossom's capabilities were run item by item from real Telegram accounts in the December rehearsals: on December 2 the full flow ran on the official event materials; on December 7 Donna's booking, seat change, lookup, and cancellation were tested in Discord direct messages. The Discord entry is on the test server and is not yet open to the public. This chapter covers the flows those rehearsals ran through.

![Operational 3D perspective of Street Corner showing Donna's reception desk, main plaza promenade, and Flower Town entrance](../assets/street-corner.png)

## 1,108 Virtual Seats (Four Stands × 8 Rows) and 18 Flower-Basket Spots

Before a single greeting goes out, Donna and Blossom answer to a cold, exact spatial ledger—never hand-wavy reassurances like *"plenty of room left."*

Per `seat-catalog.json` in `chronoai-lobby` v40, the **1,108 seats** of the `street-corner` virtual theater are laid out as four stands × 8 tiered rows:

- **By stand:** **North `248`, South `248`, East `306`, West `306`** (`248 + 248 + 306 + 306 = 1,108`).
- **By row `1` to `8`:** **`144, 144, 144, 140, 136, 136, 132, 132`** (summing to `1,108`), each seat with a unique code such as `N1-17`, `E1-20`, or `W8-01`. The booking sheet assigns seats in order of registration, so two bookings arriving at the same moment never land on the same seat.
- **`18` flower-basket spots:** **`2` rows × `9` mats** along the world-map wall (`basket-01` through `basket-18`, each `0.6 × 0.6 m`), assigned in order `01 → 18` by the receiving skill. Baskets are free, one per person.

Letting many guests open the lobby at once without exhausting browser GPU memory takes far more than a static seat map. Underneath, engineers first dressed the Marina Bay sky-screen perimeter with **`1,132` scene anchors** and **`15` airborne craft** (`chrono-metaverse#61/#315`), fixing along the way an old clipping glitch where the bay's navigation cylinder sliced through the camera on orbital pullbacks; then **`#298` deleted `10,656` lines** of early hand-written CMA glue code, mounting the Spatial Workbench directly onto the **`nyx-assistant-sdk v0.1.0` GA** release (`#307`)—ten thousand fewer lines of duplicate plumbing means ten thousand fewer places for a race condition on the day.

What keeps ordinary laptops smooth under the crowd is ruthless memory arithmetic. **`#326`** quantizes the vertices and normals in the **`96 MiB` geometry cache** down to tight **`i16`/`u8`** integers, paired with **`#345`/`#346`**'s multi-elevation tower radiance and wave-slope water lookup tables (LUTs): as guests stroll from the Fullerton waterfront past the street corner and into the stands, the Singapore city tiles stop triggering repeated cache evictions and momentary stutters, so rendering frames and front-desk booking never fight over the same thread.

::: {.figure src="ch02-seat-ring-allocation"}
**`street-corner` Four Stands × 8 Rows (`1,108` Seats) and `2 × 9` Flower-Basket Ledger.** Marks the North `248`, South `248`, East `306`, and West `306` stands with seat counts for rows `1–8` (`144, 144, 144, 140, 136, 136, 132, 132`; codes such as `N1-17`/`E1-20`/`W8-01`), plus the `basket-01..18` (`0.6 × 0.6 m`) basket spots along the world-map wall.
:::

### How the Booking Sheet Holds `1,108` Seats

**(Analogy)** Picture tracking every seat in the hall on one sheet of paper: if you re-check everyone's seat from the top each time someone arrives, a big crowd soon outruns you; if you only record which seats in each row are taken, each arrival changes just one row. The analogy stops there: the booking sheet runs on formulas, not on someone checking by hand.

The booking sheet is designed for `1,108` seats: each row's occupancy is recorded as a string of `0`s and `1`s, and every time Donna registers a line, she reads back the result for that line only. Load-tested on a scratch sheet up to `1,500` rows, all `20` scenarios passed, and once all `1,108` seats were booked the sheet returned "seats full" ([load-test record](https://github.com/ChronoAIProject/nyxid-nyxbot-trials/pull/181)).

The front desk keeps three rules:

1. **Write to the sheet first, report second:** Donna writes not a word until she has read the result back from the registration sheet, and her replies use only the outcomes the sheet can return—confirmed, already booked, nickname changed, seat changed, seat taken, this ring not open yet, invalid seat code, cancelled, seated, no booking, failed, and logged-not-promised.
2. **Full means full:** once every seat is booked, Donna answers plainly "seats full"—no waitlist promises, no extra seats added on the fly.
3. **One basket per spot:** Blossom takes one-tap orders, one per person; when Donna signs for a basket she assigns spots in order from `basket-01` to `basket-18` and never overwrites a basket already in place.

## The Front-Desk Flow Run in the December Rehearsals

**December 2 (on the official event materials)** ([rehearsal record](https://github.com/ChronoAIProject/nyxid-nyxbot-trials/blob/main/docs/community-event-ops/tests/fullflow-rehearsal-20261202.md)):

- **Donna:** books seats, changes nicknames, looks up and cancels bookings for guests, writing to the registration sheet before every reply, while the matching seat in the lobby lights up or goes dark; before the show she sends a check-in reminder to guests who have booked, a guest who replies `"入座"` ("seated") takes their seat in the lobby, and an early check-in is refused.
- **Blossom:** takes the flower-basket order; when the basket reaches the lobby, Donna signs for it and sets it on a basket spot, and the guest gets a delivery notice.

**December 7 (Discord direct messages):** Donna receives guests in Discord direct messages. Her greeting lists no commands, only a few example phrases. The test went through booking, checking open seats, changing seats, asking the event time, looking up the booking, and cancelling, and all of them worked. The Discord entry is on the test server and is not yet open to the public.

## Donna's Four Front-Desk Rules

These rules live in Donna's Role and Persona, because guest-facing turns cannot read skills, so guest-side rules can only be written in those two places:

- **Identity:** she introduces herself as ChronoAI's AI concierge;
- **Answer only for her own desk:** event details come only from the "event" tab of the registration sheet—if something is not there, she says it has not been decided yet, and never invents links, addresses, or invited guests;
- **Never leak other people's information:** she does not reveal sheet IDs or guest identifiers, and does not disclose anyone else's nickname or booking;
- **Beyond her authority, log, don't promise:** she writes the request into the notes and hands it to a person rather than promising anything in the chat; when something cannot be done, she answers with the failure wording in her Persona, without giving technical reasons.

Reception holds order and the seat ledger; what are the community, social, and three standalone roles doing backstage? Chapter 3 pulls back the curtain.
