# Verification record — exact integer elimination edition

Executed with assertions enabled in the revision environment:

| Script | Observed result |
|---|---|
| exact_linear.py | 128 discrete cases; 70144 impossible counterexample systems; PASS (unbounded, standard library only) |
| verify_deletion.py | OVERALL: PASS (relation equality, not path bijection) |
| family.py | finite representative counts: [163, 152] |
| independent.py | 36 idempotence rows; [163, 152] representatives |
| literal.py | (3,1): 28/29 = 2/0; (3,2): 20/21 = 2/0; (4,2): 32/33 = 8/0 |
| verify_unbounded.py (optional libisl cross-check) | 128 discrete cases: legality, coverage, cut bounds, 384 universal graph equalities and alternating checks PASS; H PASS |

The core arithmetic verification has no external solver or parameter cutoff. Its soundness follows from integer row normalization and nonnegative combinations of rows, as documented in the manuscript and LaTeX supplement. Every generated counterexample system must derive a negative constant. The independent libisl formulation is supplementary. The bounded regression scripts and Z3 query were not rerun and are not required. The proof remains computer-assisted; no formal kernel certification, external peer review or claim of global priority is implied.
