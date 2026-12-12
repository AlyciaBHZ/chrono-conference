# Chapter 5: Service Flow Proven in the December Rehearsals—What Each AI Employee Does and Whom It Hands Off To

> **Update (2026-12-11):** Since December 2, the launch has had no host and no press Q&A ([operations record #164](https://github.com/ChronoAIProject/nyxid-nyxbot-trials/issues/164)). The launch premieres on YouTube on December 17, 10:00–11:00 SGT. This chapter covers the service flow proven in the December rehearsals, and the preflight check to follow for the next event.

No disciplined launch survives on slogans shouted ten minutes before airtime or triple espressos poured over a sweating keyboard. **(Position)** Operational calm is never a mood—it comes from **running the whole service ahead of time in its real order, then writing what the run taught into the next preflight check**. In December we ran it twice: on December 2, the full flow from open booking to the post-event replay, on the official event materials; on December 7, Donna's booking flow in Discord direct messages.

## December 2: The Full Flow on the Official Materials

On the evening of December 2, we swapped in the official materials and compressed the whole flow—from open booking to the post-event replay—into one evening in its real order, pretending the show started at 21:00 ([rehearsal record](https://github.com/ChronoAIProject/nyxid-nyxbot-trials/blob/main/docs/community-event-ops/tests/fullflow-rehearsal-20261202.md)). The owner played guests with two Telegram test accounts and one Discord test account. Because the announcements, reminders, and post-event messages involve launch content, this round ran on the Discord test server. The AI employees took over in order:

| Step | Who | Where | What it does, and whom it hands off to |
| --- | --- | --- | --- |
| Open booking | Community assistant | Discord | Posts the open-booking announcement on time, using the official draft as the body |
| Booking | Concierge Donna | Telegram DM | Guests book, change nicknames, look up, and cancel; each step is written to the registration sheet before the reply, and the matching lobby seat lights up or goes dark |
| Guest Q&A | Community assistant | Discord | Checks the FAQ first, then the approved knowledge base and official materials, and answers only what it has a source for; every question is logged in the `Questions` table, and anything it cannot answer goes to a person |
| Pre-event reminders | Community assistant | Discord | Sends one reminder the day before and one an hour before |
| Flower baskets | Flower-shop assistant Blossom, Donna | Telegram | Guests order from Blossom in one tap; when the basket reaches the lobby, Donna signs for it and sets it on a basket spot, and the guest gets a delivery notice |
| Check-in | Concierge Donna | Telegram DM | Before the show, sends a check-in reminder to guests who booked; when a guest replies `"入座"` ("seated"), the registration sheet, the "Current" page, and the lobby seat all agree, and an early check-in is refused |
| After the event | Community assistant | Discord | Sends the thank-you and replay messages |
| Warm-up post | X content team | X test account | Rerun the next morning as a "rush": writing, artwork, mechanical checks, fact review, and tone review, with high-risk drafts going out only after a person confirms |

People played the guests in this flow and checked the record at every step; high-risk posts went out only after a person confirmed them. The problems the rehearsal turned up were fixed that night or the next morning and written into the preflight check in the last section of this chapter.

## December 7: Donna in Discord Direct Messages

Donna receives guests in Discord direct messages. Her greeting lists no commands, only a few example phrases. The test went through booking, checking open seats, changing seats, asking the event time, looking up the booking, and cancelling, and all of them worked. The Discord entry is on the test server and is not yet open to the public; the official booking entry is still Telegram.

## From Rehearsal to Launch: The Milestones

::: {.figure src="ch05-event-countdown-milestones"}
**Five milestones in December 2026.** In order: `12-02` the full-flow rehearsal on the official materials, `12-04` booking opens at 10:00, `12-07` the Discord direct-message rehearsal, `12-09` the company X account starts posting, and **`12-17` the YouTube Premiere at 10:00–11:00** (`T-0`, highlighted in amber).
:::

Scrub along the timeline in the `countdown` view of the interactive `OPS//LEDGER` lab to see which AI employees are on duty at each milestone:

::: {.viz src="ai-team-work-ledger" preset="countdown" height="500"}
**Milestones from rehearsal to launch (`countdown`).** Steps through December's **`5` milestones**: the `12-02` full-flow rehearsal, `12-04` booking opens, the `12-07` Discord direct-message rehearsal, `12-09` the company X account starts posting, and the `12-17` 10:00 YouTube Premiere, highlighting the AI employee roles on duty at each one.
:::

## The Preflight Check for the Next Event

Every problem the rehearsals turned up went into a [preflight and deployment guide](https://github.com/ChronoAIProject/nyxid-nyxbot-trials/blob/main/docs/community-event-ops/preflight-runbook.md) and a check script, `preflight.py`. Each item comes from what the rehearsals worked out:

1. **Run the check script first.** Any FAIL means no start; for a formal launch use `--mode formal`, under which test data and temporary changes both count as FAIL.
2. **The owner decides first:** the run start and show start times, which test accounts play the guests, the external channels, whether the lobby link opens outside the organization, and the replay link. If any one is missing, the run does not start.
3. **The schedule uses fixed times only:** the wait script compares numbers; two scheduled messages sit at least `5` minutes apart; the check-in reminder's cutoff follows the announcement's actual send time, and before creating the task, confirm that it will reach more than `0` people.
4. **Clean up before starting:** each account allows at most `100` scheduled tasks, so the free slots must be at least the number to be created this time plus `3`; old test basket orders are set to "Cancelled"; test bookings on Donna's "Current" page are cancelled by the guest accounts themselves with `/cancel`, so that the lobby seats are released; rehearsal rows in the question sheet are all tagged `rehearsal`.
5. **Material states facts directly:** no "changed to," "updated to," or "after the update"—otherwise that tone travels all the way into the writers' drafts and the replies to guests.
6. **Measure the limits before releasing:** the persona stays within `2,000` characters and the Role within `2,048` characters; the community assistant's `6` preloaded files total less than `65,536` bytes.
7. **Run the flower-shop bridge in full mode:** page, metaverse writes, and lobby listener all on; otherwise the basket stalls at "Ordered."
8. **Read every version of an X post before it publishes:** low-risk drafts go out automatically without asking anyone, so any problem has to be stopped before publishing.
9. **Close out every run:** disable the tasks created this time and record their IDs; revert every temporary change and read it back; tag any remaining question rows `rehearsal`; write the stats into the rehearsal record.

The November 27 ledger stood at `82/99` across the six core roles and `102/120` team-wide; at the December 10 dashboard sync, the numbers for Donna, community, social, and the three watchdogs were unchanged; external paying merchants remain `0`. The final chapter hands this workbench to you: **if you want to hire the first AI employee for your own store or company, what five grounded steps will let it take on that first batch of work safely?**
