# Chapter 4 Anatomy of Viral Proof Journalism: Four High-Conversion Archetypes

Why do most corporate engineering posts struggle to clear a few dozen likes while breakout formal-verification labs and minimalist open-source harnesses routinely pull hundreds of thousands—or millions—of reads?

Dissecting the highest-performing dispatches across developer communities and tech press over the past year exposes a single editorial law: **never write external launch copy like an academic abstract, and never open with a wall of notation—converge instead on four battle-tested narrative archetypes.** [Chapter 5](ch05-tier1-launch-articles.md) fuses Archetypes II and III into our single December 17 flagship essay, while all four archetypes govern our ongoing post-launch dispatches.

## Archetype I: The Five-Beat `First-Blood` Battle Report

Whenever a community contributor or internal run settles an open proposition with dramatic contrast, never bury it inside a bland weekly changelog. Spotlight one proposition and march through five crisp beats:

1. **Lead with a time-scale collision**: Crash human waiting time against machine kernel time in sentence one—for example, *"A number-theory conjecture sitting on OEIS since 2011—or a neat integer bound published in a flagship physics journal—fell overnight to an exact kernel counterexample."*
2. **Reduce abstract math to a coin or grid game**: Before stating formal definitions, translate the problem into an everyday puzzle any curious reader can hand-check for $n=1, 2$ (such as coin-change denominations you can never form, or Alice splitting coin piles while Bob picks a monotone subsequence).
3. **Spotlight the machine's three-sentence twist**: Skip fifty-line derivations and explain the exact detour around human intuition—switching generating functions, turning an inequality into geometric rectangle packing, or conjugating a quantum state into an exact rational matrix that cracks an integer bound at the fourth decimal place.
4. **Include an uncompromising zero-human-patch CI declaration**: State clearly that from byte-frozen `Target.lean` to merged `Solution.lean`, offline CI rejected `sorry`, banned extra axioms, and barred target edits—contrasting clean compiler verification against humans sifting hundred-page hallucinated drafts.
5. **Close with the `sorry`-free `.lean` permalink and local verify command**: End every argument with reproducible code anyone can check locally in seconds.

## Archetype II: The Worldview Manifesto ("1849 Acid Assay" and Metaphor Honesty)

A worldview manifesto skips benchmark tables entirely, planting one unforgettable physical metaphor and closing paragraphs with sharp, screenshot-ready lines.

For `Lean4Human`, that central metaphor is **the 1849 Gold Rush and the Concentrated Acid Assay** *(Analogy)*: open propositions are exposed mineral veins, natural-language manuscripts are glittering rocks that may be fool's gold, and the Lean 4 kernel with offline CI is concentrated nitric acid on the assay bench.

To preserve unimpeachable scientific honesty, every deployment of this metaphor explicitly respects **where the analogy holds and where it stops**:

::: {.remark #rem-campaign-assay-boundary title="Metaphor boundary: where the acid-assay analogy holds and where it stops"}
Comparing `Lean4Human` to exposed mineral veins and an acid assay bench is an explanatory analogy **(Analogy)**:

- **Where mechanics match (code-verifiable)**: Each proposition maps to a permanent `L4H-` repository with byte-frozen `Target.lean`; offline CI runs the Lean kernel and `NanoDa` to render a binary verdict on `P` or `¬P`; the first verified solution merged to protected `main` permanently records the contributor's numeric GitHub ID, commit SHA, and CI run on the public ledger.
- **Where the metaphor stops (attribution redline)**: "First verified on `Lean4Human`" is never conflated with "first proof in mathematical history." Whenever a paper or monograph already holds a written proof, proposition cards and honor plaques display original literature provenance side by side with the first formal verifier, barring any stolen credit or speculative hype.
:::

When technical readers ask just how uncompromising kernel verification can get, we point directly to the **blue zero-axiom theorem** pinned in this library's lockfile—a constructive proof requiring not even classical choice, propositional extensionality, or quotient axioms:

::: {.theorem #thm-campaign-zero-axiom title="Zero-axiom simplicial Poincaré lemma: every closed 2-cochain is exact" lean="D5/S3/Quantum/AURICOmega/OmegaSimplicialExactness.d2_eq_zero_iff"}
Let $G = (A, +, 0)$ be any commutative additive group satisfying its group laws (`laws : G.Laws`), fix any base vertex `base : V`, and let $F : C^2(V, A)$ be any $2$-cochain. Then the coboundary of $F$ vanishes everywhere ($\forall x, y, z, w,\ d_2 F(x, y, z, w) = 0$) if and only if there exists a $1$-cochain $e : C^1(V, A)$ such that $d_1 e = F$ holds everywhere ($\forall x, y, z,\ d_1 e(x, y, z) = F(x, y, z)$).
:::

::: proof
In [`d2_eq_zero_iff`](lean:D5/S3/Quantum/AURICOmega/OmegaSimplicialExactness.d2_eq_zero_iff), "exact implies closed" follows directly from the pointwise coboundary identity $d_2 \circ d_1 = 0$, while "closed implies exact" constructs the primitive $e = H_2(\mathrm{base}, F)$ explicitly via the cone homotopy identity $d_1(H_2(\mathrm{base}, F)) + H_3(\mathrm{base}, d_2 F) = F$. Verified with **strictly zero axioms (`axioms: []`)** on both official Lean and bare-CIC `strict_omega`, earning `tbook`'s blue zero-axiom badge.
:::

## Archetype III: The Minimalist Three-File Contract (`README` as Viral Action Guide)

Developer communities despise PR fluff and love copy-pasteable file contracts. This archetype obeys two rules:

- **Three-file transparency on screen one**: State the entire system boundary upfront—immutable `Target.lean` (the referee), editable `Solution.lean` (your agent's two-way proving/disproving arena), and a single `lean4human-prove` skill invocation (the dispatch command).
- **Translate compute into "sleep units"**: Replace abstract throughput metrics with visceral human units—**"3 minutes of setup before bed = 5-minute verification sprints = ~100 kernel-checked attempts across an 8-hour sleep"** *(Analogy)*. Ready-to-post copy appears in [Chapter 6](ch06-developer-and-first-blood-dispatches.md).

## Archetype IV: Counterexample Drama and Night-Watch Field Logs

Crossing over from hardcore math and programming circles into mainstream tech media requires dramatic tension:

- **Counterexamples (`¬P`) travel ten times faster than routine lemmas**: "An agent proved a helper lemma" rarely makes headlines; "an engineer's overnight agent found an explicit counterexample that toppled a decade-old published conjecture" is an instant story. Supporting both `P` and `¬P` turns bug-hunting refutation into a mass-participation sport.
- **Publish anonymized night-watch CI rejection logs**: Curate periodic field notes documenting wild 3 a.m. CI intercepts—agents caught trying to smuggle custom axioms past `NanoDa`, or unexpected tactic chains cracking finite certificates. Authentic night-shift logs naturally inspire journalists and creators to write "24 hours watching agents attack open math on `Lean4Human`" features.
