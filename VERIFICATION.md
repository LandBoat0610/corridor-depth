# Verification record — exact integer elimination edition

Executed with assertions enabled in the v3 revision environment. Raw outputs are in `logs/`.

| Script | Observed result |
|---|---|
| exact_linear.py | 128 discrete cases; 70144 impossible counterexample systems; PASS (unbounded, standard library only) |
| verify_deletion.py | OVERALL: PASS (relation equality, not path bijection) |
| family.py | finite representative counts: [163, 152] |
| independent.py | 36 idempotence rows; [163, 152] representatives |
| literal.py | (3,1): 28/29 = 2/0; (3,2): 20/21 = 2/0; (4,2): 32/33 = 8/0 |
| verify_unbounded.py (optional libisl cross-check) | 128 discrete cases: legality, coverage, cut bounds, 384 universal graph equalities and alternating checks PASS; H PASS |

The core arithmetic verification has no external solver or parameter cutoff. Its soundness follows from integer row normalization and nonnegative combinations of rows, as documented in the manuscript and LaTeX supplement. Every generated counterexample system must derive a negative constant. The independent libisl formulation is supplementary. The bounded regression scripts and Z3 query were not rerun and are not required. The proof remains computer-assisted; no formal kernel certification, external peer review or claim of global priority is implied.

## Certificate replay (v3)

| Operation | Observed outcome |
|---|---|
| `certificate_tools.py emit ../certificates/linear.jsonl` | 70,144 derivations generated; PASS |
| `certificate_tools.py check ../certificates/linear.jsonl` | 70,144 derivations replayed; PASS |

The replay checker reconstructs the same ordered obligations, checks each
positive linear combination and integer gcd normalization, and requires a
negative constant. It does not use the elimination search. The obligation
encoder remains shared and must be audited independently.

## Proof obligations and scope

| Obligation | Evidence | Role |
|---|---|---|
| Four local 9-by-9 Boolean relations | verify_deletion | Core finite check |
| Window reachability preservation | Lemma 3, verify_deletion | Algebraic proof and regression |
| Legal starts and coverage | exact_linear, certificate replay | Unbounded arithmetic |
| All retained columns and cut neighbors | exact_linear, certificate replay | Unbounded arithmetic |
| Endpoint block and six offset predicates, both directions | exact_linear, certificate replay | Unbounded arithmetic |
| Boundary identities at finite base | family | Core finite check |
| Independent matching masks | independent | Cross-check |
| Literal output intersections | literal | Small-case cross-check |
| Universal graph equalities and H | verify_unbounded | Optional libisl cross-check |
| Bounded index and large-k regressions | verify_lemma4, verify_boundary_largek | Not rerun in v3; not proof premises |
| SMT query | cutoff.smt2 | Not rerun in v3; optional |

The induction decreases d+r until both coordinates are at most 12. The
finite base counts are 163 and 152. The unbounded arithmetic checks are
not a sweep over k. See the supplement for the terminal-row argument and
boundary interface. No claim of independent review or formal certification.
