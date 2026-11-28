# Exact extinction depths for two families in the radius-one limited permutation channel

**Xinyi Zhou**
School of Intelligent Software and Engineering, Nanjing University

Research manuscript · 28 November 2026

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24617532.svg)](https://doi.org/10.5281/zenodo.24617532)

[English manuscript (PDF)](paper/corridor-depth.pdf) · [Editable source](paper/paper-en.html) · [Proof supplement (PDF)](paper/deletion-lemma.pdf) · [Proof supplement (LaTeX)](paper/deletion-lemma.tex) · [Verification record](VERIFICATION.md) · [Proof notes (English)](paper/proof-notes.en.md)

---

## What is proved

An input is a concatenation of binary blocks; one channel use may swap any
collection of pairwise-disjoint adjacent pairs (the radius-one limited
permutation channel). At depth `n` an observer compares the first `n-1` output
symbols of length-`n` input windows, and the *extinction depth* is the first
window at which two different initial blocks admit no common observation.

For `k >= 3`, with two-bit columns and `g in {1,2}`, take
`A = 00 (10)^(k-3) 11 11` and `B = (01)^(k+g-2) 11 10`.

| Gap | Exact extinction depth |
| --- | --- |
| `g = 1` | `2k^2 + 4k - 1` |
| `g = 2`, `k` even | `k^2 + 4k + 1` |
| `g = 2`, `k` odd  | `k^2 + 3k + 3` |

The `g = 1` identity proves, for **all** `k >= 3`, the formula that
[Ben Shimon and Zabokritskiy, §3.3](https://arxiv.org/abs/2607.19566) states as
the *Uniform lcm corridor* conjecture and verifies only for `3 <= k <= 60`.
The `g = 2` identity is a variant (a modified right block) that is not treated
there; its leading quadratic coefficient drops from two to one and its linear
term depends on the parity of `k`.

## Proof and reproduction

The contribution is the two closed forms, the reachability-preserving column deletion lemma, and an exact integer-inequality elimination proof of the index bookkeeping. The manuscript and LaTeX supplement explain how endpoint predicates transfer full boundary-state equalities, not path counts.

The core proof requires only Python 3.9+ (standard library). Optional independent cross-check: libisl (`apt-get install libisl-dev` or `brew install isl`).

```sh
cd verification
python3 verify_deletion.py
python3 exact_linear.py
python3 family.py
python3 independent.py
python3 literal.py
```

The first three commands check the core proof obligations; the last two provide independent cross-checks. The repository includes all 70,144 ordered arithmetic certificates in `certificates/linear.jsonl`. Run with assertions enabled. `verify_lemma4.py` and `verify_boundary_largek.py` are bounded regression tests only. `uniform.py` and `cutoff.smt2` provide an additional SMT formulation (not required).

The optional `verify_unbounded.py` independently checks the same index bookkeeping with libisl. The core arithmetic verifier excludes 70,144 counterexample systems using only integer row operations; it does not assume that integer elimination is complete.

The proof is computer-assisted and depends on elementary integer-inequality elimination, Python, and the correspondence between the mathematical definitions and the code. It is not peer reviewed or formally kernel-certified. AI assistants helped with derivations, verification code, and drafting. The author is responsible for independent review before dissemination. External mathematical review is welcome.

## Automated verification

GitHub Actions runs the standard-library proof checks and certificate replay after every push. See `.github/workflows/verify.yml`. A green run verifies that the published scripts and certificates execute consistently, **not** that all mathematical encodings are independently correct.

## Repository layout and audit trail

```text
README.md / VERIFICATION.md / CITATION.cff
paper/
  corridor-depth.pdf, paper-en.html, build_pdf.py
  deletion-lemma.tex, deletion-lemma.pdf, proof-notes.zh.md, proof-notes.en.md
verification/
  two.py, parity.py, family.py       # state engine and finite bases
  verify_deletion.py                 # Boolean relations
  exact_linear.py                    # unbounded obligation generation and elimination
  certificate_tools.py               # derivation generator and replay checker
  independent.py, literal.py         # matching and literal-output cross-checks
  verify_unbounded.py, cutoff_isl.py # optional libisl checks
  uniform.py, cutoff.smt2            # optional SMT formulation
  verify_lemma4.py, verify_boundary_largek.py # bounded regressions
certificates/linear.jsonl            # ordered integer derivations
.github/workflows/verify.yml        # continuous verification
logs/                               # recorded verification outputs
```

An English translation of the Chinese proof notes is available at [`paper/proof-notes.en.md`](paper/proof-notes.en.md).

### Replay the arithmetic certificates

From `verification/` run:

```sh
python3 certificate_tools.py check ../certificates/linear.jsonl
# Optional regeneration:
python3 certificate_tools.py emit ../certificates/linear.jsonl
```

Each record contains a sequence of integer row operations and the index of a
negative constant row. Replay reconstructs the original obligations from
`exact_linear.verify`, checks parent indices and positive multipliers, computes
normalization itself, and rejects missing or extra records. It does not call
`impossible` or search for a contradiction. The generator and checker share the
obligation enumeration, so replay does not independently establish its completeness.

### Trusted base and scope

The mathematical argument uses the one-bit channel model, Boolean composition,
local idempotence, the universal index lemma, the boundary-state interface,
well-founded induction and finite base cases. The arithmetic checker uses only
integer operations and gcd normalization. Reviewers must still check that the
channel model, obligation enumeration, target predicates and finite state engine
faithfully encode the mathematical statements. The independent matching engine,
literal output tests and libisl comparison provide additional evidence, not
formal kernel certification. Bounded regressions are not a premise of the proof.
No claim of global priority or peer-reviewed correctness is made.

## License

- Software (`verification/`, scripts): MIT — see [LICENSE](LICENSE).
- Manuscript and proof text (`paper/`): CC BY 4.0 — see
  [LICENSE-CC-BY-4.0.md](LICENSE-CC-BY-4.0.md).
