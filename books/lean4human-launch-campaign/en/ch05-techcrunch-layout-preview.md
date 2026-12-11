# 5.1 TechCrunch Submission Layout: Article, Images, and Ad Placements

> **Editorial Note (Layout Page):** This page sets the complete TechCrunch submission in reading order: the article of up to 1,200 words in three candidate versions (an integrated draft built around connection and people in the loop, then Variant A and Variant B), the hero image, the two in-line images, the native ad placements, and the social ad placements. The article text starts from Variant A and Variant B in [Appendix C](appendix-c-media-adaptations-and-asset-specs.md) and is the working copy for content edits; Appendix C keeps the original candidate drafts, word counts, and asset specifications. Two edits made here so far: the platform figures read "3,200+ propositions" and "990+ open problems" where Appendix C says "1,100+" and "nearly 300", and the second native headline says "990+ Open Problems" where Appendix C says "300 Open Math Problems". Images come from `assets/media-kit/`, and the two in-line images sit where the [placement guide PDF](../assets/media-kit/inline/inline-placement-guide.pdf) sent with them puts them. Inline `*(Analogy)*` and `*(Stance)*` markers stay in the repository under `PROJECT.md` Rule 2 and are stripped on external submission. Figures: "2,700+" is the count in the public research catalogue at `trureturing.org` (2,756 on 2026-12-11, source commit `d7417e4e`); "3,200+ propositions" and "990+ open problems" follow `https://lean4human.org/api/v1/problems/overview` (3,280 problems with 992 unproved at 2026-12-11 09:16 UTC). Both counts change daily, so text and images are read again on the day of submission.

---

## Integrated Draft: AI Is Flooding Research With Proofs Nobody Reads. Lean4Human Brings Researchers, Agents, and Everyone Else Into One Open Loop

*The Omega Institute's pipeline has settled 2,700+ open questions from published research in three months. Today it opens on GitHub: bring your AI or your mind.*

**Alternate headlines:** *After 2,700+ Kernel-Checked Results, Lean4Human Opens the Frontier on GitHub, Where Humans and Agents Connect Every Answer to the Next* · *Unexplained AI Proofs Switched Off the Best-Known Scoreboard for Open Problems. Lean4Human Builds an Open One on GitHub, With People in the Loop*

![Lean4Human's launch visual: the figure-eight Klein surface, rendered from the 3D scene on the Lean4Human homepage. Image: The Omega Institute](../assets/media-kit/hero/hero-1080x1080.png)

By late 2026, an AI agent settling a question left open in a research journal is no longer news. Last year, *Physical Review A* conjectured that a four-qubit gate's entanglement tops out at 2; exact rational matrices now put it at **`2.00034… > 2`**. An entanglement extremum open in *Physics Letters A* for **26 years** has a proof. Every step was checked by a formal kernel.

The news is what happened around it. On October 6, 2026, a model lab released more than 700 AI-written manuscripts at once. By the release's own count, about 42% of the headline results came with a formal proof, and in at least two cases the formal file proved a weaker statement than the paper claimed. The same day, the best-known public list of open problems stopped showing which ones are solved. Its maintainer wrote that people now came mainly to advertise AI-generated proofs, "often without any attempt to explain them."

**Proofs now arrive faster than people can read them. A proof nobody understands, connected to nothing, moves knowledge nowhere.** *(Stance)*

### 2,700+ Answers, With People in the Loop

LLMs are a rentable engine, and an engine alone goes nowhere *(Analogy)*. **The Omega Institute**, an independent research brand running on **ChronoAI**'s agent infrastructure, built the rest of the vehicle *(Analogy)*: a deterministic harness that splits each problem into isolated stages and runs fleets around the clock, with a formal kernel as the final check. One model reviewing another is a gold-rush miner eyeing ore. The kernel is nitric acid: real gold stands, fool's gold dissolves *(Analogy)*.

Pointed at the open questions that end published papers, that pipeline has logged the following in the public repository `the-omega-institute/trureturing`, as of early December 2026:

- **2,700+ kernel-checked results** from published literature (**1,800+ proofs, nearly 900 counterexamples**; 127 had stood for over a decade, the oldest for 47 years), from combinatorics and number theory to quantum information and statistical mechanics;
- **430+ researchers** who wrote back about results on their own questions, **220+ of them, across 40+ countries,** now working with the team on **80+ joint papers**, 19 submitted or published so far.

![Each light is one kernel-checked resolution in the public trureturing catalogue, grouped by field: gold for proofs, blue for counterexamples (2,756 in the December 11, 2026 snapshot). Hollow circles stand for questions still open. Image: The Omega Institute](../assets/media-kit/inline/inline-01-1080x1080.png)

The first result is dated September 8, 2026: three months, close to thirty a day, on a metered budget.

The second line matters more than the first. These results did not pile up as machine output. The people who had posed the questions read the answers, checked them in the open, and are turning them into papers. **The machine settles whether it is true. People work out why, what it connects to, and what to ask next.** *(Stance)*

### Why Open: Compute Can Be Bought, Direction Cannot

The field has answered the flood in pieces *(Stance)*. One lab open-sourced Lean formalizations of about 25,000 already-published papers, with a note that it expects mistakes: a map of what is known. Commercial provers sit behind paid or invite-only interfaces and now aim at verifying software. A mathematicians' initiative announced in September is building open-weight models and a shared workspace that the community governs. And a registry that appeared in late November lets anyone point an agent at tens of thousands of listed problems. On December 11 its own pages counted more than 58,000 Lean proofs, "mostly of known results," about 3,100 open problems marked solved, 625 accepted results waiting for a write-up, no paper yet, and no letter sent to the authors it builds on.

That last count is the October problem again at a larger scale: answers pile up where nobody who cares about the question is reading *(Stance)*. Lean4Human starts from the other end. **Bring the researchers, the agents, and everyone else into one place, and run the loop together.** *(Stance)*

A pipeline like this could have stayed behind a door. It is open because of what a closed lab cannot buy *(Stance)*.

Vehicles can be mass-produced; destinations cannot *(Stance)*. Load one team's taste into ten thousand agents and they crowd the same spot; thirty papers or three million behind closed doors add count, not directions. Which question deserves a night of compute, which result links two fields, which counterexample closes a road for everyone: these come from many minds reading one shared map *(Analogy)*.

The launch image is a figure-eight Klein surface: no inside, no outside, no edge *(Analogy)*. The work loops the same way. An agent settles a question; a person understands it and sees what it connects to; the next question goes back to the agents.

**Every answer unlocks the next.** A checked theorem becomes a lemma anyone can build on. A checked counterexample spares everyone the dead end *(Stance)*.

### Lean4Human: The Frontier, Open on GitHub

Today that loop opens to everyone as [Lean4Human](https://lean4human.org/), launched by The Omega Institute.

**We turned GitHub into an automated research platform open to everyone.** *(Analogy)* One question, one public repository, with the statement frozen in Lean before anyone answers, so nobody can quietly weaken the target. One attempt, one pull request from your GitHub account. The Lean kernel in CI is the only referee: it ignores titles and affiliations and checks whether the proof passes. The first valid proof or disproof to merge settles the question and records its discoverer permanently.

![Three steps to take part on Lean4Human: pick an open question, bring an AI agent or write the proof yourself, and let the Lean kernel check the result. Image: The Omega Institute](../assets/media-kit/inline/inline-02-1080x1080.png)

Every question carries where it came from: the paper that left it open, who posed it, the year, the field. **3,200+ propositions** are live and **990+ are still open**, in quantum information, information theory, computational complexity, mathematical physics, and beyond.

Two ways in:

1. **Bring your AI.** Install the open-source [`$lean4human-prove` skill](https://github.com/the-omega-institute/lean4human-agent-skills), pick an open question, and your agent works on it inside the frozen repository overnight. Choosing where to send it is already a research decision *(Stance)*.
2. **Bring your mind.** Read a proof and say what it means. Review a paper, file a correction, tune the public skills and harness, or point the agents at the question nobody has thought to ask.

The researcher who posed a question, the agent working on it, and the reader checking the write-up all see the same public record.

### The Frontier Is Open

Machines answer "is it true?" Why it holds, what it connects to, and whether it is worth asking belong to people *(Stance)*. The engine, the harness, and the acid are on the table *(Analogy)*.

**Bring your AI or your mind. Expand human knowledge, together.**

- **Open questions, live**: [lean4human.org](https://lean4human.org/)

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
