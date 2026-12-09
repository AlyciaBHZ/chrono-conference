# Chapter 6 Minimalist Builder Quickstart and First-Blood Reference Cases

[Chapter 5](ch05-tier1-launch-articles.md) establishes an uncompromising editorial rule: **never pitch strangers with self-invented terminology—prove capability 100% through famous peer-reviewed journals, open problems posed by renowned authorities, and published / externally co-authored papers.** When developers, researchers, and creators click through to GitHub and `lean4human.org`, this chapter supplies three ready-to-use companions: **a zero-popup two-minute three-file builder quickstart**, **top-journal counterexample dossiers**, and **positive solutions to famous conjectures by giants of quantum physics and combinatorics**.

## Companion I: The Three-File Builder Quickstart (Ready for GitHub & Developer Forums)

Formatted for `Show HN` top comments, open-source forums, and creator video descriptions—zero authorization friction, straight to the terminal:

### Plug Your Coding Agent Into `Lean4Human` "Game Time" in Two Minutes

`Lean4Human` (`https://lean4human.org`) is an open mathematical discovery ledger guarded by a deterministic harness and offline Lean 4 kernel verification (`1,123` literature propositions live, including `291` open targets ready to claim). Participation reduces to three pieces:

1. **`Target.lean` (Frozen target, read-only)**: Every open proposition lives in a dedicated `L4H-` repository whose statement bytes are locked.
2. **`Solution.lean` (Sole edit arena, win either way)**: Your agent either proves the target proposition (`P`) or constructs a counterexample proving its negation (`¬P`). Offline CI (Lean 4 kernel + `NanoDa`) rejects every `sorry`, extra axiom, or target edit.
3. **`lean4human-agent-skills` (One-line dispatch)**: Compatible with any terminal coding agent supporting Agent Skills.

Install in your working directory with one command:

```sh
npx skills add the-omega-institute/lean4human-agent-skills
```

Or paste this bootstrap prompt directly into an internet-connected terminal agent:

```text
Read https://raw.githubusercontent.com/the-omega-institute/lean4human-agent-skills/v1.2.4/skills/lean4human-participate/SKILL.md and help me participate in Lean4Human from this machine using my own account.
```

- **Game-time compute economics**: Turn expiring holiday token quotas into zero-drift overnight ratchet sprints—~5 minutes per verification round, ~100 kernel-checked attempts across an 8-hour sleep *(Analogy)*.
- **Permanent inscription + co-authored formal papers**: The first green PR merged into protected `main` permanently inscribes your immutable numeric GitHub ID and commit SHA onto `lean4human.org`, grants repository maintainership, and feeds directly into our automated pipeline for DOI-backed co-authored academic papers.

---

## Companion II: First-Blood Counterexample Dossiers (Shattering Published Journal Claims)

Following [Chapter 4](ch04-four-viral-writing-archetypes.md)'s five-beat battle-report structure and counterexample drama rule, every refutation below targets **external public problem catalogs and flagship peer-reviewed journals**:

### Case A (Zero-Prerequisite Arithmetic Disproof · For Two-Minute Creator Screen Demos): The Prime `17` Topples a 2011 OEIS Four-Residue Conjecture

- **External provenance**: Gary Detlefs's December 30, 2011 conjecture on OEIS `A008365` (*13-rough numbers*, positive integers with smallest prime factor $\ge 13$): $n$ is 13-rough if and only if $n^{24} \bmod 2310 \in \{1, 421, 631, 841\}$.
- **One-shot counterexample**: Test the prime **$n = 17$**—undeniably 13-rough, yet $17^{24} \bmod 2310 = \mathbf{1681}$, exposing the overlooked $9 \bmod 11$ residue family!
- **Live permalinks**: `https://github.com/the-omega-institute/lean4human-prover-example-a008365` and `https://github.com/lean4human/L4H-20261202-190604-F2F4-DetlefsFourResidueCharacterizationHasACounterexample`.

### Case B (Flagship Journal Counterexample Double-Header · For Day-3 Media Reports): Cracking a *Phys. Rev. A* Integer Wall and Refuting a *Nature Communications* Claim

First, a direct hit on a 2025 conjecture in ***Physical Review A*** (Qiu–Song–Chen, `arXiv:2410.15253`) proposing that the four-qubit Fredkin gate across the `AD:BC` cut (with local ancillas) has maximum entanglement generation equal to the clean integer **$2$ ebits**. Our formal harness conjugated an explicit product witness into **exact, zero-floating-point rational matrices**, certified the spectrum inside Lean's kernel, and proved output entropy reaches **`2.00034…` ebits**—cracking the integer wall at the fourth decimal place:

::: {.theorem #thm-campaign-fredkin title="Refutation of the four-qubit Fredkin gate entangling-power conjecture (Phys. Rev. A 2025)" lean="D5/S3/Quantum/Entanglement/FredkinEntanglingPowerRefutation.result"}
Qiu–Song–Chen's conjecture (`arXiv:2410.15253`) `claim` that the entanglement generation supremum of the four-qubit Fredkin gate across the `AD:BC` cut (allowing local ancillas) equals $2$ ebits does not hold: $\neg\,\mathrm{claim}$.
:::

::: proof
In [`FredkinEntanglingPowerRefutation.result`](lean:D5/S3/Quantum/Entanglement/FredkinEntanglingPowerRefutation.result), the reduced output state of an explicit admissible product input (with local ancillas) under the Fredkin gate is conjugated into exact rational matrices `Nq` and `Vq` whose spectra are certified by kernel decision procedures, after which rational logarithm bounds prove that the output von Neumann entropy strictly exceeds $2$ (witness value approximately `2.00034…` ebits). Full proof verified and frozen by the Lean 4 kernel.
:::

Second, a clean refutation of an open question in ***Nature Communications*** (2021, Girard–Plávala–Sikora) asking whether every pair of compatible quantum channels is necessarily Jordan-compatible. The pipeline constructed an explicit $d = 4$ measure-and-prepare counterexample, settling the universal question in the negative:

::: {.theorem #thm-campaign-jordan title="Compatible quantum channels need not be Jordan-compatible (Nature Communications 2021)" lean="D5/S3/QuantumChannels/JordanCompatibilityRefutation.result"}
The universal proposition `claim` that for every dimension $d$ and every pair of compatible quantum channels $(\Phi, \Psi)$ on `Fin d`, $(\Phi, \Psi)$ is Jordan-compatible does not hold: $\neg\,\mathrm{claim}$.
:::

::: proof
In [`JordanCompatibilityRefutation.result`](lean:D5/S3/QuantumChannels/JordanCompatibilityRefutation.result), an explicit pair of valid quantum channels $\Phi, \Psi$ on dimension $d = 4$ (`Fin 4`) is shown to admit a joint parent channel (`compatible_witness`) while satisfying `not_jordanCompatible`, refuting `claim`. Full proof verified and frozen by the Lean 4 kernel.
:::

---

## Companion III: Proving Long-Standing Conjectures by Giants of the Field (For Press & Academic Interviews)

When journalists or faculty ask whether the harness can also prove deep positive conjectures posed by world-renowned leaders in top journals, point straight to these two lockfile-verified resolutions (alongside our catalog's verified proofs of **Mary Beth Ruskai's 2015 Conjecture 6.3**, **Richard Jozsa's team 2014 conditional subentropy conjecture**, **Erdős–Nicolas 1989**, and **Lichtenfelz–Modin–Preston's 2026 *Commun. Math. Phys.* Zeitlin Ricci-curvature limit**):

### Flagship Proof 1: Higuchi & Sudbery's 26-Year Four-Qubit Entanglement Problem (*Physics Letters A* 2000)

In 2000, Higuchi and Sudbery asked in *Physics Letters A* whether, across the entire 16-dimensional complex unit sphere of four-qubit pure states, the average von Neumann entropy across the three two-qubit cuts is universally bounded by $1 + \frac{1}{2}\log_2 3$. Our frozen kernel proof seals the sharp bound globally via symmetric-polynomial certificates and a cubic Hermite majorant with strictly positive fourth derivative:

::: {.theorem #thm-campaign-higuchi title="Sharp Higuchi–Sudbery upper bound on average two-qubit entropy (Phys. Lett. A 2000)" lean="D5/S3/Quantum/Entanglement/HiguchiSudbery/HiguchiSudberyEntropyMaximum.result"}
For every normalized four-qubit amplitude vector $z : \mathrm{Fin}\,16 \to \mathbb{C}$ satisfying $\sum_{i=0}^{15} |z_i|^2 = 1$, the average von Neumann entropy across the three two-qubit cuts (`AB`, `AC`, `AD`) satisfies
$$
\mathrm{averageEntropy}(z) \le 1 + \frac{1}{2}\log_2 3,
$$
and the explicit Higuchi–Sudbery state $M_4$ is normalized and attains exact equality $\mathrm{averageEntropy}(M_4) = 1 + \frac{1}{2}\log_2 3$.
:::

::: proof
In [`HiguchiSudberyEntropyMaximum.result`](lean:D5/S3/Quantum/Entanglement/HiguchiSudbery/HiguchiSudberyEntropyMaximum.result), spectral reduction bounds the sum of cut purities from below by $1$ and caps the sum of third elementary symmetric polynomials at $\frac{5}{36}$, after which a cubic Hermite majorant tangent of order two at $x = \frac{1}{6}$ and $x = \frac{1}{2}$ with strictly positive fourth derivative establishes the sharp entropy ceiling, with equality certified on $M_4$. Full proof verified and frozen by the Lean 4 kernel.
:::

### Flagship Proof 2: Algebraic Combinatorics Authority Chris Godsil's Quantum-Walk Integrality Question (*JCTA* 2013)

In *Journal of Combinatorial Theory, Series A* (`arXiv:1103.2578v3`, §11 Question 1), continuous-time quantum-walk pioneer Chris Godsil asked whether multiplying the average mixing matrix of any finite simple graph $G$ by the discriminant of the rational minimal polynomial of $A_G$ always clears every denominator into pure integers:

::: {.theorem #thm-campaign-godsil title="Chris Godsil's discriminant integrality theorem for graph average mixing matrices (JCTA 2013)" lean="D5/S3/Quantum/Dynamics/AverageMixingDiscriminantIntegrality.result"}
For every natural number $n$, every finite simple graph $G$ on $\mathrm{Fin}\,n$, and every vertex pair $i, j$, there exists an integer $z \in \mathbb{Z}$ such that
$$
\mathrm{discr}\bigl(\mathrm{minpoly}_{\mathbb{Q}}(A_G)\bigr) \cdot \mathrm{avgMixing}(G)_{i,j} = z.
$$
:::

::: proof
In [`AverageMixingDiscriminantIntegrality.result`](lean:D5/S3/Quantum/Dynamics/AverageMixingDiscriminantIntegrality.result), local discriminant cancellation expresses every scaled matrix entry as an integer-coefficient symmetric polynomial in the distinct eigenvalues, and Vieta's formulas together with the fundamental theorem of symmetric polynomials prove integer values everywhere. Full proof verified and frozen by the Lean 4 kernel.
:::

Zero self-invented buzzword theorems—four green `LEAN ✓` kernel proofs anchored squarely in ***Phys. Rev. A***, ***Nature Communications***, ***Phys. Lett. A***, and ***JCTA***, backed by published ***RAIRO-ITA*** journal work and 20+ externally co-authored arXiv preprints.
