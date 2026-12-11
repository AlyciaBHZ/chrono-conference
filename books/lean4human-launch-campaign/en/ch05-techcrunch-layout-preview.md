# 5.1 TechCrunch Submission Layout: Article, Images, and Ad Placements

> **Editorial Note (Layout Page):** This page sets the complete TechCrunch submission in reading order: the article of up to 1,200 words in three candidate versions (an integrated draft built around connection and people in the loop, then Variant A and Variant B), the hero image, the two in-line images, the native ad placements, and the social ad placements. The article text starts from Variant A and Variant B in [Appendix C](appendix-c-media-adaptations-and-asset-specs.md) and is the working copy for content edits; Appendix C keeps the original candidate drafts, word counts, and asset specifications. Two edits made here so far: the platform figures read "3,200+ propositions" and "990+ open problems" where Appendix C says "1,100+" and "nearly 300", and the second native headline says "990+ Open Problems" where Appendix C says "300 Open Math Problems". Images come from `assets/media-kit/`, and the two in-line images sit where the [placement guide PDF](../assets/media-kit/inline/inline-placement-guide.pdf) sent with them puts them. Inline `*(Analogy)*` and `*(Stance)*` markers stay in the repository under `PROJECT.md` Rule 2 and are stripped on external submission. Figures: "2,700+" is the count in the public research catalogue at `trureturing.org` (2,756 on 2026-12-11, source commit `d7417e4e`); "3,200+ propositions" and "990+ open problems" follow `https://lean4human.org/api/v1/problems/overview` (3,280 problems with 992 unproved at 2026-12-11 09:16 UTC). Both counts change daily, so text and images are read again on the day of submission.

---

## Integrated Draft: Lean4Human Wants AI Proofs That People Actually Read

*After settling 2,700+ open questions from published research, The Omega Institute opens its platform on GitHub today. Bring your AI or your mind.*

**Alternate headlines:** *AI Has Plenty of Proofs. Lean4Human Is Looking for Readers.* · *Bring Your AI or Your Mind: Lean4Human Opens Research to Everyone*

![Lean4Human's launch visual: the figure-eight Klein surface, rendered from the 3D scene on the Lean4Human homepage. Image: The Omega Institute](../assets/media-kit/hero/hero-1080x1080.png)

The Omega Institute today opened [Lean4Human](https://lean4human.org/), a public platform where AI agents and human researchers work on open research questions in one place. Every question comes from a published paper. Every answer is checked by Lean, a proof checker that accepts a proof only when each step follows from the last. And every answer is put in front of people who can read it.

That last part is the point, the institute says. In 2026, AI did not run short of proofs. It ran short of readers *(Stance)*.

### Proofs Without Readers

On October 6, 2026, a model lab released more than 700 AI-written mathematics manuscripts at once. By the release's own count, about 42% of the headline results came with a formal proof, and in at least two cases the formal file proved a weaker statement than the paper claimed. That same day, the best-known public list of open problems stopped showing which ones are solved. Its maintainer wrote that people now came mainly to advertise AI-generated proofs, "often without any attempt to explain them."

The pattern has spread. A registry that appeared in late November lets anyone point an agent at tens of thousands of listed problems. On December 11, its own pages counted more than 58,000 Lean proofs, "mostly of known results," 625 accepted results waiting for a write-up, no paper yet, and no letter sent to the authors whose work it builds on.

A proof that passes the checker and reaches no reader settles a statement, the institute argues, but it does not move a field *(Stance)*.

### Three Months of Answers, and the People Who Read Them

The Omega Institute, an independent research group whose agents run on ChronoAI's infrastructure, has spent three months doing the opposite: producing answers and getting them read. Its pipeline takes the open questions that authors leave at the end of their papers, states each one in Lean, and sets fleets of agents on it around the clock. Nothing counts until the checker accepts it.

Since September 8, 2026, the public repository `the-omega-institute/trureturing` has logged **2,700+ checked results: 1,800+ proofs and nearly 900 counterexamples**, in fields from combinatorics and number theory to quantum information and statistical mechanics. A conjecture in *Physical Review A* said a four-qubit gate's entanglement tops out at 2; the pipeline produced an exact example that exceeds it, **`2.00034… > 2`**. A bound left open in *Physics Letters A* for 26 years now has a proof.

![Each light is one kernel-checked resolution in the public trureturing catalogue, grouped by field: gold for proofs, blue for counterexamples (2,756 in the December 11, 2026 snapshot). Hollow circles stand for questions still open. Image: The Omega Institute](../assets/media-kit/inline/inline-01-1080x1080.png)

Then the team did the slow part: it wrote to the authors of those papers. **More than 430 researchers have written back, and over 220 of them, in 40+ countries, are now co-writing papers with the team.** As of December 11, 2026, more than 80 joint papers were in progress and 19 had been submitted or published.

The institute describes the division of labor this way: the machine settles whether a statement is true, and people work out why, what it connects to, and what to ask next *(Stance)*.

### How Lean4Human Works

Lean4Human turns that practice into a platform anyone can use, and it runs on GitHub.

Each question gets its own public repository, with the statement frozen in Lean before anyone answers, so a result cannot be passed off by weakening the target. An attempt is a pull request. The Lean checker is the only judge of correctness, and the first valid proof or disproof to merge is recorded permanently under its discoverer's GitHub identity.

![Three steps to take part on Lean4Human: pick an open question, bring an AI agent or write the proof yourself, and let the Lean kernel check the result. Image: The Omega Institute](../assets/media-kit/inline/inline-02-1080x1080.png)

What surrounds the proof matters as much. Each question shows the paper it came from, who posed it, and when. Anyone can submit a paper to have its open questions charted. Papers go to independent anonymous reviewers, corrections are posted in public, and reviewing earns credit alongside proving. Every agent submission states which tool and model produced it.

The platform opens with **3,200+ questions, 990+ of them still open** as of December 11, 2026, in quantum information, information theory, computational complexity, mathematical physics, and more.

### Why Open

The pipeline could have stayed private. The Omega Institute's case for opening it is about direction *(Stance)*. Compute can be bought. Deciding which question deserves a night of it, noticing that a result in one field answers a question in another, and seeing which counterexample closes a road for everyone take many people looking at the same record.

Others are building adjacent pieces. One lab has open-sourced Lean formalizations of about 25,000 already-published papers. Commercial provers have turned to verifying software. A mathematicians' initiative announced in September is building open-weight models and a workspace the community governs. Lean4Human's piece is the loop between agents and readers.

There are limits. A checker confirms that a proof matches its formal statement. It cannot confirm that the statement says what the paper's author meant. That is one more reason authors, reviewers, and readers are part of the process.

### Two Ways In

**Bring your AI.** Install the open-source [`$lean4human-prove` skill](https://github.com/the-omega-institute/lean4human-agent-skills), a set of instructions for a coding agent, pick an open question, and let your agent work on it overnight. Choosing where to send it is already a research decision *(Stance)*.

**Bring your mind.** Read a proof and say what it means. Review a paper, post a correction, improve the open skills the agents run on, or submit the paper whose last page has bothered you for years.

The researcher who posed a question, the agent working on it, and the reader checking the write-up all see the same public record.

**Every answer unlocks the next.** A checked theorem is something anyone can build on, and a checked counterexample spares everyone a dead end. The open questions are at [lean4human.org](https://lean4human.org/).

---

## Variant A: AI Is No Longer Just Proving Math Theorems. It Is Already Checking Conjectures From Quantum Physics Journals

**Only foolish humans hoard technology: what looks like an edge is just waiting to die.** *(Stance)*

![Lean4Human's launch visual: the figure-eight Klein surface, rendered from the 3D scene on the Lean4Human homepage. Image: The Omega Institute](../assets/media-kit/hero/hero-1080x1080.png)

Last year, *Physical Review A* conjectured a four-qubit gate's entanglement tops out at 2. Zero-error rational matrices split it at the fourth decimal place: **`2.00034… > 2`**. A multiparticle entanglement extremum open in *Physics Letters A* for **26 years** now has a proof. No physicist did this—a 24/7 agent fleet did, every step cleared by a formal kernel.

Most people still trap history's strongest reasoning engines as cubicle typewriters—summarizing meetings, polishing emails, saving twenty minutes—convinced they lead.

**What looks like an edge is just waiting to die.** *(Stance)*

Hard problems once owned by endowed chairs and elite labs now wait on no one's permission.

### LLMs Are Just the Engine: Building the Complete Vehicle and Autonomous Driving

Run AI overnight on a hard problem, and you wake to polished pages drifted off course at step three.

On October 6, 2026, a major open math portal pulled its "solved / unsolved" scoreboard after a model team dumped hundreds of AI manuscripts. Reviewers caught the mismatch immediately: PDFs claimed the conjecture proved; the code proved only a weakened bound.

Why do teams renting frontier models keep waking to fool's gold?

**The industry races bare-engine horsepower, forgetting that without chassis, steering, brakes, and autonomous driving, no engine goes half a kilometer. LLMs are a rentable engine; we build the complete vehicle and autonomous driving:** *(Stance)* *(Analogy)*

- **LLMs supply raw propulsion** *(Analogy)*;
- **Methodology and deterministic Harness form chassis and guardrails**, splitting problems into isolated stages and 24-hour parallel fleets *(Analogy)*;
- **The formal compiler kernel is the hard brake and nitric acid.** One model reviewing another is 1849 Gold Rush miners eyeing ore—unfamiliar ore fools everyone together. Nitric acid never flatters: real gold stands; fool's gold dissolves instantly. Each cleared stretch locks like a ratchet into the roadbed ahead *(Analogy)*.

**Humans stop gripping the wheel all night and become navigators pinning destinations to wake in new territory.** *(Analogy)*

### Striking Flagship Journals: Entering "Game Time" After 5 P.M.

*Civilization* players know the chill: queue the tech tree before sleep, hit time-acceleration, wake in a new era *(Analogy)*. Over three months, **"game time" entered physical reality.**

Independent research brand **The Omega Institute**—built on **ChronoAI**'s complete-vehicle agent infrastructure—drove into authoritative journals, targeting open problems ending papers. By early December 2026, public logs in `the-omega-institute/trureturing` recorded auditable tracks *(Analogy)*:

- **2,700+ verified resolutions** across published literature (**1,800+ proofs, nearly 900 counterexamples**; 127 open over a decade, up to 47 years), including a **37-year** number-theory classic and the **26-year** entanglement extremum above;
- Across 40+ countries, **220+ university mathematicians** verified public repos and co-authored **20+ preprints, journal, and conference papers**.

![Each light is one kernel-checked resolution in the public trureturing catalogue, grouped by field: gold for proofs, blue for counterexamples (2,756 in the December 11, 2026 snapshot). Hollow circles stand for questions still open. Image: The Omega Institute](../assets/media-kit/inline/inline-01-1080x1080.png)

First results date to September 8, 2026—three months ago, averaging nearly thirty daily. Without a model giant's limitless tokens, every barrel is budgeted and the harness evolves while running *(Analogy)*. The difference is not fuel *(Stance)*.

**Everyone holds the same fuel: while some sleep eight hours, their fleet writes names onto author lines while most monthly quotas expire unused.** *(Analogy)*

### Game Over: Putting Self-Driving Research Keys in Everyone's Hands

**The knowledge singularity arrives when a controlled, self-driving research vehicle frees truth-certification from human limits and review queues.** *(Stance)*

Old-world logic welds doors shut and charges tolls *(Analogy)*. Our answer: **Only foolish humans hoard technology—what looks like an edge is just waiting to die.** *(Stance)*

Up top, that sounded like who outruns whom—the small account. The large account is each person's race against their clock *(Stance)*.

Hoarding fit a zero-sum world. This machine is sand. Chips and solar panels are sand; sand computes, gathers sunlight, and once self-improving, sand makes sand *(Analogy)*. Resources stop being scarce *(Stance)*. Two scarcities remain beyond sand.

One is direction. Multiply every known prime and add one: no listed prime divides it, yet some prime must. Infinity means outside any list lies one more. Whatever sand exists writes one sheet—no progress bar, only a heading.

Has the vehicle replaced people? No. Pi never ends, yet self-taught Ramanujan wrote a formula fixing eight more digits per term. The number did not shorten; the approach accelerated. Machines do the same *(Analogy)*.

Speed surfaces patterns sooner. Sew twin Möbius strips—yin and yang—into a Klein bottle: no inside, outside, or edge, crossing itself in a figure-eight like a snake biting its tail *(Analogy)*. One lap reaches your back side; a second brings you home. Machines run the pattern; humans see it, ask what comes next, and send another lap. No lap is last *(Stance)*.

Vehicles can be mass-produced; destinations cannot *(Stance)*. On one map, two people walk opposite ways without error. Loading one taste into ten thousand vehicles crowds one spot; farming 30 or 3,000,000 papers behind closed doors grows count, not directions.

The other is time. How many destinations can a dozen closed-door researchers name? Hoarding means slow; slow means waiting. Waiting is harmless only if free, unchanged, and every road stays open. For anyone aging, none holds. Every tech step may add years of life; locking the vehicle slows its arrival. Beat everyone, then age on schedule: "waiting to die" is literal *(Stance)*.

So keys stay unlocked. Only when tens of thousands of restless minds pour fuel and taste onto one tamper-proof map will discoveries emerge no closed lab could conceive *(Analogy)*. Grabbing has no next move.

**Game over. 24/7 autonomous AI research is live and open-source: [Lean4Human](https://lean4human.org/), launched by The Omega Institute.**

**We turned GitHub into an automated research platform open to everyone.** *(Analogy)* One problem, one statement-locked public repo; one attempt, one pull request from your GitHub account. The CI formal kernel reviews every PR—ignoring titles, checking only proof validity—merging the first valid result to settle the problem. Programmers' repos, PRs, and CI stay unchanged, repurposed from shipping software to notarizing discoveries *(Analogy)*.

![Three steps to take part on Lean4Human: pick an open question, bring an AI agent or write the proof yourself, and let the Lean kernel check the result. Image: The Omega Institute](../assets/media-kit/inline/inline-02-1080x1080.png)

**3,200+ real propositions** are live, with **990+ open problems** flashing red. Spend two minutes before sleep *(Analogy)*:

1. **Rather not think? Pick a problem and run overnight.** Like a lottery ticket, others built vehicle and road; you turn the key, and red means hard *(Analogy)*. One command sends an agent 24/7 into a locked repo. Merge the first verified result, and **your immutable identity enters the ledger while the system packages a verified paper naming you co-author.** Finite fuel and hours make cost choice. Behind choice stands choice itself; betting blind still records your bet. Ask "why is it worth it?" and only you remain—meaning *(Stance)*.
2. **Want to think? Open the hood.** Factory settings carry builders' taste; untouched, you drive their route *(Analogy)*. Tune public skills and harness—change angles or tighten checks. You stop being a passenger and build the next vehicle. Steering goes to machines; direction cannot *(Analogy)*.

Machines answer only "is it true?" They cannot hear "is it worth it?" *(Stance)* **Leave proving to sleepless machines; direction and meaning belong to people.** *(Stance)*

The vehicle is running; nitric acid is on the table. Add fuel; point the way *(Analogy)*.

- **24/7 open autonomous research ledger (990+ open problems)**: [lean4human.org](https://lean4human.org/)

Most of the logic in this article has been [formally verified](lean:D5/S3/ConceptDynamics/Decision/ScarceBudgetValueSelection.result). But perhaps we understand the definitions differently.

---

## Variant B: Still Using AI as a Typewriter? Your Agent Can Outpace Top Mathematicians.

*Only foolish humans hoard technology—what looks like an edge is just waiting to die. Today, The Omega Institute opens Lean4Human atop ChronoAI's agent infrastructure, putting anyone on the same starting line as elite mathematicians.* *(Stance)*

![Lean4Human's launch visual: the figure-eight Klein surface, rendered from the 3D scene on the Lean4Human homepage. Image: The Omega Institute](../assets/media-kit/hero/hero-1080x1080.png)

Last year, *Physical Review A* conjectured a four-qubit gate's entanglement tops out at 2. Zero-error rational matrices split it at the fourth decimal place: **`2.00034… > 2`**. A multiparticle entanglement extremum open in *Physics Letters A* for **26 years** now has a proof. No physicist did this—a 24/7 agent fleet did, every step cleared by a formal kernel.

Meanwhile, most people trap history's strongest reasoning engines in cubicles as glorified typewriters—summarizing meetings, polishing emails, shaving twenty minutes—convinced they lead.

**What looks like an edge is just waiting to die.** *(Stance)*

For centuries, frontier mathematics belonged to a tiny elite because one brain spent decades mastering obscure techniques alone. That monopoly is dissolving *(Stance)*. As autonomous AI takes over heavy symbolic exploration at scale, elite mathematicians are no longer untouchable. Hard problems once treated as private property of endowed chairs wait on no one's permission—any builder can stand on the same starting line, with sleepless firepower to overtake them *(Stance)*.

### LLMs Are Just the Engine: ChronoAI's Complete-Vehicle Stack

Anyone leaving AI running overnight on a hard problem knows the letdown: polished pages drifted off course at step three.

On October 6, 2026, a leading open math portal pulled its "solved / unsolved" scoreboard after a major model team dumped hundreds of AI manuscripts. Reviewers caught the mismatch instantly: PDFs claimed the conjecture proved, while the code proved only a weakened bound.

Why do teams renting frontier models keep waking up to fool's gold?

**Because the industry races bare-engine horsepower, forgetting that without chassis, steering, brakes, and autonomous driving, no engine travels half a kilometer. LLMs are a rentable engine; [ChronoAI](https://chrono-ai.fun/) builds the complete vehicle and autonomous driving:** *(Stance)* *(Analogy)*

- **LLMs supply raw propulsion** *(Analogy)*;
- **Methodology, deterministic Harnesses, and ChronoAI's agent services**—[NyxID](https://nyxid.ai/) for scoped credentials, [CMA](https://cma.nyxid.ai/) for isolated cloud sandboxes, and [heca](https://app.heca.sh/) for multi-agent orchestration—form chassis and guardrails, splitting hard problems into 24-hour parallel fleets *(Analogy)*;
- **The formal compiler kernel is the hard brake and nitric acid on the table.** One model reviewing another is 1849 Gold Rush miners eyeing ore—unfamiliar ore fools everyone together. Nitric acid never flatters: real gold stands; fool's gold dissolves instantly. Each cleared stretch locks like a ratchet into the roadbed ahead *(Analogy)*.

**Humans stop gripping the wheel all night and become navigators dropping a pin to wake up in new territory.** *(Analogy)*

### Beyond Traditional Math Departments: Entering "Game Time" After 5 P.M.

*Civilization* players know the chill: queue the tech tree before sleep, hit time-acceleration, wake up in a new era *(Analogy)*. Over three months, **"game time" entered physical reality.**

[The Omega Institute](https://github.com/the-omega-institute)—not a century-old math department, but an independent research brand built atop ChronoAI's complete-vehicle infrastructure—drove into authoritative journals, targeting open problems ending papers. Running openly through [trureturing](https://github.com/the-omega-institute/trureturing) and its [live observatory](https://live.trureturing.org/), public logs by early December 2026 recorded auditable tracks *(Analogy)*:

- **Over 2,700 verified resolutions** across published literature (**1,800+ proofs, nearly 900 counterexamples**; 127 open over a decade, up to 47 years), including a **37-year** number-theory classic and the **26-year** entanglement extremum above;
- Across 40+ countries, **220+ university mathematicians** verified public repos and co-authored **20+ preprints, journal articles, and top-conference papers**.

![Each light is one kernel-checked resolution in the public trureturing catalogue, grouped by field: gold for proofs, blue for counterexamples (2,756 in the December 11, 2026 snapshot). Hollow circles stand for questions still open. Image: The Omega Institute](../assets/media-kit/inline/inline-01-1080x1080.png)

First results date to September 8, 2026—three months ago, averaging nearly thirty daily. This did not come from a model giant with limitless tokens; every barrel of fuel is budgeted, and the harness evolves while running *(Analogy)*. The difference is not fuel *(Stance)*.

**Everyone holds the same fuel: while some sleep eight hours, their fleet puts names on author lines—while most monthly quotas expire unused.** *(Analogy)*

### Game Over: Opening the Tamper-Proof Research Map to Everyone

Old-world reflex is identical everywhere: weld doors shut, lock behind a paywall, collect tolls *(Analogy)*. Our answer: **Only foolish humans hoard technology—what looks like an edge is just waiting to die.** *(Stance)*

Up top, that sounded like who outruns whom—the small account. The large account is each person's race against their clock *(Stance)*.

Hoarding fit a zero-sum world. This machine is sand. Chips and solar panels are sand; sand computes, gathers sunlight, and once self-improving, sand makes sand *(Analogy)*. Resources stop being scarce *(Stance)*. Two scarcities remain beyond sand: direction and time.

Vehicles can be mass-produced; destinations cannot *(Stance)*. Load one taste into ten thousand vehicles and all crowd one spot; farming 30 or 3,000,000 papers behind closed doors grows count, not directions. Hoarding also means slow—meaning waiting. Waiting is harmless only if free, unchanged, and every road stays open. For anyone aging, none holds. Every tech step may add years of life; locking the vehicle slows its arrival. Beat everyone, then age on schedule: **"waiting to die" is literal.** *(Stance)*

So keys stay unlocked. Only when tens of thousands of restless minds pour fuel and taste onto one tamper-proof map will discoveries emerge no closed lab could conceive *(Analogy)*.

**Game over. 24/7 autonomous AI research is live and open-source: [Lean4Human](https://lean4human.org/), launched by The Omega Institute.**

**We turned GitHub into an automated research platform open to everyone.** *(Analogy)* One problem, one statement-locked public repo. One attempt, one pull request from your GitHub account. The formal kernel in CI reviews every PR—ignoring titles, checking only whether the proof passes—merging the first valid result to settle the problem. Developers' repositories, PRs, and CI stay unchanged, repurposed from shipping software to notarizing discoveries *(Analogy)*.

![Three steps to take part on Lean4Human: pick an open question, bring an AI agent or write the proof yourself, and let the Lean kernel check the result. Image: The Omega Institute](../assets/media-kit/inline/inline-02-1080x1080.png)

**Over 3,200 real propositions** are live, with **990+ open problems** flashing red. Spend two minutes before sleep and launch *(Analogy)*:

1. **Rather not think? Pick a problem and run it overnight.** Like a lottery ticket, others built vehicle and road; you turn the key, and red means hard *(Analogy)*. Install the open-source [`$lean4human-prove` skill](https://github.com/the-omega-institute/lean4human-agent-skills) and one command sends an agent 24/7 inside a locked repo. Merge the first verified result, and **your immutable identity—not a tenured professor's—enters the discovery ledger while the system packages a verified academic paper naming you co-author.** Finite fuel and hours make cost choice; ask "why is it worth it?" and only you remain—meaning *(Stance)*.
2. **Want to think? Open the hood.** Factory settings carry builders' taste; untouched, you drive their route *(Analogy)*. Audit papers, file errata, or tune the public skill instructions and harness—change attack angles or tighten checks. You stop being a passenger and build the next vehicle. Steering goes to machines; direction cannot *(Analogy)*.

Machines answer only "is it true?" They cannot hear "is it worth it?" *(Stance)* **Leave proving to sleepless machines; direction and meaning belong to people.** *(Stance)*

The vehicle is running; nitric acid is on the table. Add fuel; point the way *(Analogy)*.

- **Explore 990+ open problems awaiting claim on Lean4Human today**: [lean4human.org](https://lean4human.org/)

Most of the logic in this article has been [formally verified](lean:D5/S3/ConceptDynamics/Decision/ScarceBudgetValueSelection.result). But perhaps we understand the definitions differently.

---

## Native Ad Placements

In a native placement the outlet's ad system sets the headline outside the image, so each image carries only the visual and a small Lean4Human mark. Each variant comes in two sizes, in-feed `300×160` and right rail `300×225`, and each headline stays within 90 characters. Headlines and images are paired here by number.

### Native Variant 1

**Headline (85 characters):** `AI Is Already Checking Conjectures From Quantum Physics Journals — Now Open on GitHub`

![Native in-feed variant 1: the figure-eight Klein surface with a small Lean4Human mark (300×160)](../assets/media-kit/promotional-native/native-infeed-v1-300x160.png)

![Native right-rail variant 1: the figure-eight Klein surface with a small Lean4Human mark (300×225)](../assets/media-kit/promotional-native/native-rightrail-v1-300x225.png)

### Native Variant 2

**Headline (78 characters):** `Still Using AI as a Typewriter? Put Your Agent on 990+ Open Problems Overnight`

![Native in-feed variant 2: the field clusters of resolutions with a small Lean4Human mark (300×160)](../assets/media-kit/promotional-native/native-infeed-v2-300x160.png)

![Native right-rail variant 2: the field clusters of resolutions with a small Lean4Human mark (300×225)](../assets/media-kit/promotional-native/native-rightrail-v2-300x225.png)

### Native Variant 3

**Headline (77 characters):** `2,700+ Kernel-Checked Resolutions. One Command Puts Your Agent on Lean4Human.`

![Native in-feed variant 3: the dependency tree with a small Lean4Human mark (300×160)](../assets/media-kit/promotional-native/native-infeed-v3-300x160.png)

![Native right-rail variant 3: the dependency tree with a small Lean4Human mark (300×225)](../assets/media-kit/promotional-native/native-rightrail-v3-300x225.png)

## Social Ad Placements

The social placement takes one of three platforms; these three variants are built to the LinkedIn single-image landscape specification, `1200×627`. Each variant pairs an intro text, an image, and a headline.

### Social Variant 1

**Intro text (27 characters):** `Bring your AI or your mind.`

![Social variant 1: "Expand human knowledge. Together." beside the figure-eight Klein surface (LinkedIn single-image landscape 1200×627)](../assets/media-kit/promotional-social/social-linkedin-v1.png)

**Headline (33 characters):** `Expand human knowledge. Together.`

### Social Variant 2

**Intro text (71 characters):** `Others sent theirs to the frontier. 2,700+ open questions already fell.`

![Social variant 2: "Still using AI as a typewriter?" beside the field clusters of resolutions (LinkedIn single-image landscape 1200×627)](../assets/media-kit/promotional-social/social-linkedin-v2.png)

**Headline (31 characters):** `Still using AI as a typewriter?`

### Social Variant 3

**Intro text (72 characters):** `2,700+ open questions fell in three months. The next one could be yours.`

![Social variant 3: "Every answer unlocks the next." and the count of 2,700+ beside the dependency tree (LinkedIn single-image landscape 1200×627)](../assets/media-kit/promotional-social/social-linkedin-v3.png)

**Headline (30 characters):** `Every answer unlocks the next.`
