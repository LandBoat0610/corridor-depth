# Explanation of the Proof via Exact Integer Elimination

*English translation of the Chinese proof notes (`proof-notes.zh.md`). Same content, same numbering.*

The two main formulas are unchanged. Lemma 3 preserves the Boolean reachability relation, not a bijection of paths. Lemma 4 does not rely on libisl, Z3, or finite-parameter sampling: it decomposes all possible counterexamples into finitely many systems of integer linear inequalities, which are then ruled out by exact integer arithmetic.

Each inequality is written as `a·d + b·r + c·j + e ≥ 0`; a strict inequality over the integers is converted into a weak inequality with a unit gap. When the variable coefficients of a row have greatest common divisor `h`, dividing the coefficients by `h` and replacing the constant term by its floor divided by `h` leaves the set of integer solutions unchanged. To eliminate a variable, add positive-integer multiples of each positive-coefficient row to positive-integer multiples of each negative-coefficient row, keeping the zero-coefficient rows. Every derived row is a necessary condition for an original integer solution; the appearance of a constant row `c ≥ 0` with `c < 0` is a contradiction. Completeness of the elimination algorithm is not assumed: it suffices that each counterexample system actually yields a contradiction.

`exact_linear.py` generates 70,144 counterexample systems from 128 discrete cases and rules out each one. The verification covers legal starting points, three-block coverage, complete windows, alternating columns, endpoint block types, and the six index predicates. The independent libisl check is retained as an additional cross-check.

For a fixed origin and block choice, column deletion preserves reachable flag pairs; preservation of the endpoint predicates guarantees both target coverage and the absence of extra states. Taking the union over block choices yields the equivalence of the full boundary identities. In the terminal rows the deletion point lies before the tail, and the `H` row is proved directly. Finally, induction on `d + r` reduces to 163/152 finite cases, both verified by two independent state programs.

This remains a computer-assisted proof; it is not a Lean/Coq kernel certification and has not been peer reviewed. The author performs an independent review before submission.

## Detailed Verification Guide (v3)

### 1. Channel model and column relations

The flag set is `Φ = {−, 0, 1}`, and a synchronized two-sided state is one of the nine flag pairs. A free flag allows either emitting the current bit in place, or, when the adjacent bit differs, swapping and temporarily storing the current bit; an occupied flag must emit the stored bit and release it. At each step both sides must emit the same bit. After fixing the block sequences, a column relation is formed by two consecutive bit transitions, the second of which requires the first bit of the next column. Block-boundary information is determined by the input columns.

### 2. Lemmas 1–3

For a fixed window, the Boolean composition of the column-wise relations gives the reachable set. The four alternating column relations `Q` have 12, 11, 11, and 12 entries respectively; a finite computation verifies `Q² = Q`. If the three columns before, at, and after the deletion point are equal and alternating, the original relation is `A∘Q∘Q∘B` and the shorter relation is `A∘Q∘B`, so the two coincide. This argument guarantees both reachability of the target and exclusion of states outside the target, but it does not guarantee that path counts are equal.

### 3. How the obligations of Lemma 4 are encoded

Put `d = k − r`, and let the shorter parameter be `N = k − 1`; for a right-deletion `R = r − 1`, otherwise `R = r`. The discrete cases consist of two gaps, eight block triples, four origin templates, and two deletion directions, for 128 cases in total. The origin templates are `0`, `k`, `r`, and `k + 1`. For block `i`, the local offset is the origin plus `j` minus the total length of the preceding blocks, with legal domain `0 ≤ p < n + g·b_i`. In `A` the column ranges are `p = 0`, `1 ≤ p < n − 2`, and `p ≥ n − 2`; in `B` they are `p < n + g − 2`, `p = n + g − 2`, and `p = n + g − 1`. The ranges are intersected with the legal domain of the block.

First the two-way implications for legality of the long and short origins, the coverage, and the deletion-position bound are checked. Then the column-label agreement is checked separately for `j < c` and `j > c`, where the shorter index is `j − 1`. The three neighbouring columns at the deletion point must equal and alternate with column `c` of the short window. Finally the two-way correspondence of the long and short endpoint block types and of the six index predicates `0`, `k`, `k+1`, `r`, `r−1`, `r−2` is checked. Each inequality implication is checked by constructing a counterexample from the negation of the conclusion; strict forms of the inequality use a unit gap over the integers. The complete definitions are given by the English LaTeX supplement and the code.

### 4. Integer elimination and certificates

If the variable coefficients of a row have greatest common divisor `h`, then after dividing the variable part by `h` the variable part is integral, so dividing the constant by `h` and rounding down is an equivalent transformation. Elimination adds positive-integer multiples of positive-coefficient rows to those of negative-coefficient rows. Every new row is a necessary condition for the original system. Obtaining a negative-constant row rules out the counterexample. Here the algorithm is not required to solve arbitrary integer programs; it is only required that every actual obligation yields a contradiction.

v3 stores the derivation records for all 70,144 counterexample systems. Each JSONL record is `[steps, end]`; the initial rows are reconstructed by the original obligation generator; an `n` step performs gcd tightening on the specified parent row, and an `a` step takes a positive-integer multiple of one parent row and adds it to a positive-integer multiple of another. `end` points to the negative-constant row. The checker recomputes every step without invoking the original elimination search, and rejects missing or extra records. Because it shares the obligation generator with the original program, it cannot replace a manual review of the coverage of the obligations.

### 5. Boundaries and induction

After fixing the origin, flags, and block choices, Lemma 3 preserves reachable flag pairs and Lemma 4 preserves block types and the target index predicates, so both whether a target state is reachable and whether a state outside the target occurs are preserved. Taking the union over block choices yields the equivalence of the full boundary set identities. In the terminal stage the deletion lies before the tail of the partial column, preserving the tail bit transitions; the `H` row is argued separately. Each reduction decreases `d + r` by one, and the reduced coordinate is still at least 12, preserving the special phase conditions. Eventually one enters the finite base domain; the two families check 163 and 152 representative cases respectively. The main formulas follow from the round count in the English main text.

### 6. Reproduction and the trust boundary

From the `verification` directory, run `exact_linear.py`, `verify_deletion.py`, and `family.py`; replay the certificates with `certificate_tools.py check ../certificates/linear.jsonl`. `independent.py` and `literal.py` provide an independent matching check and a small-scale raw-output cross-check; `verify_unbounded.py` requires libisl and is supplementary only. Bounded-range regressions and the SMT formulation do not form a premise of the unbounded proof. Actual run outputs are in `logs/` and `VERIFICATION.md`.

One must review the equivalence between the original channel and the state machine, the completeness of obligation generation, the boundary interface, and the coverage of the finite base. Certificate replay only proves the contradiction of already-encoded systems; it cannot prove that the encoding omits no case. This project remains a non-peer-reviewed, computer-assisted proof and is not a formal kernel certification.
