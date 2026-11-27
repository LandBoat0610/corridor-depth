# Verification record

This record lists every machine-checked claim, the script that checks it, the
observed output, and the role it plays in the proof. All core checks use only
the Python standard library. The `z3` and `isl` scripts are an optional second
check and are not required for the argument.

## What each script checks

| Claim | Script | Observed outcome |
| --- | --- | --- |
| Column relations are idempotent, `Q_XY^2 = Q_XY` (Lemma 2); entries `12,11,11,12` | `verify_deletion.py` | `(L2) ... PASS` |
| Deleting one of three identical alternating columns leaves the composed flag relation unchanged (Lemma 3) | `verify_deletion.py` | `(L3) ... equal composed relations: True` |
| Per-initial-pair reachable flag sets coincide (path bijection, Lemma 3) | `verify_deletion.py` | `(L3') ... identical: True` |
| Flag relation agrees with the paper engine `two.py` | `verify_deletion.py` | `(cross-check) ... : True` |
| **Overall flag-level deletion lemma** | `verify_deletion.py` | `OVERALL: PASS` |
| Finite index/block-type bookkeeping (Lemma 4), solver-free | `verify_lemma4.py` | `(i) 5326848 checks, 0 failures; (ii) 3659904 checks, 0 failures; large-k to 1e7: 0; LEMMA4: PASS` |
| Boundary-lemma conclusion at state-set level for large `k` (not using deletion) | `verify_boundary_largek.py` | `24 (g,k) pairs, failures=0`; `k=1000,2000` sampled `ok=True` |
| Finite representatives `163` / `152` | `family.py` | `finite representative counts: [163, 152]` |
| Independent matching-mask audit | `independent.py` | `matching-mask audit passed: 36 idempotence rows; [163, 152] parameter representatives` |
| Literal truncated output sets | `literal.py` | `(3,1): 28/29 = 2/0; (3,2): 20/21 = 2/0; (4,2): 32/33 = 8/0` |
| Negation of the deletion identities is unsatisfiable (optional) | `cutoff.smt2` (`z3`) | `unsat` |
| Same identities as parametric integer sets (optional) | `cutoff_isl.py` (`isl`) | `384` graph equalities pass |

## Why the finite checks cover unbounded lengths

The proof is structural, not a sampling argument:

- **Flag level (Lemma 3, proved):** the local identity `Q_XY^2 = Q_XY` and a
  path bijection show that removing one copy of a repeated alternating column
  leaves the composed flag relation — hence every reachable final flag pair —
  unchanged. This is a pure proof, corroborated by `verify_deletion.py` over all
  window shapes.
- **Index level (Lemma 4, finite):** conditions (i)–(ii) are pure arithmetic on
  the four origin templates `{0,k,r,k+1}`, the six endpoint equalities, the two
  gaps and the two deletion cases. They contain no flag reasoning.
  `verify_lemma4.py` checks them solver-free over **all** discrete cases and all
  `(k,r)` with `3 <= k <= 300`, plus samples to `k = 10^7`. Every branch
  condition of the index function is of the form `k >= c`, `k-r >= c`, or
  `r >= c` with `|c| <= 6`; on each region cut out by these conditions the index
  function is affine and the six truth values are constant. The sweep meets
  every region and every residue of `d = k-r`, so the identities hold for all
  `k >= 3`.
- **Reduction:** each deletion decreases `d + r` by one; well-founded induction
  on `d + r` reaches the finite base `0 <= d, r <= 12` (`d=1` excluded for
  `g=2`), i.e. `163` and `152` representatives, all checked with the full engine.

## Proof interface

A triple of blocks on each side fixes the raw input and its final lookahead.
Column deletion preserves the flags by idempotence and the path bijection
(Lemma 3). At a full-round endpoint the block types, flags and the six offset
comparisons (Lemma 4) identify each required target state and detect any
target-external endpoint. Short terminal tests use only existence. The parity
of `k` enters when counting rounds, after the local recurrence is established.

## Status

Computer-assisted and reproducible; **not peer reviewed**. External
mathematical review of this interface remains welcome.
