# Exact extinction depths for two families in the radius-one limited permutation channel

**Xinyi Zhou**
School of Intelligent Software and Engineering, Nanjing University

Research manuscript · 28 November 2026

[English manuscript (PDF)](paper/corridor-depth.pdf) · [Editable source](paper/paper-en.html) · [Proof supplement (PDF)](paper/deletion-lemma.pdf) · [Proof supplement (LaTeX)](paper/deletion-lemma.tex) · [Verification record](VERIFICATION.md)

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

The contribution is the two closed forms, the reachability-preserving column deletion lemma, and an exact integer-inequality elimination proof of the index bookkeeping. The revised manuscript and LaTeX supplement explain how endpoint predicates transfer full boundary-state equalities, not path counts.

The core proof requires only Python 3.9+ (standard library). Optional independent cross-check: libisl (`apt-get install libisl-dev` or `brew install isl`).

```sh
cd verification
python3 verify_deletion.py
python3 exact_linear.py
python3 family.py
python3 independent.py
python3 literal.py
```

The first three commands check the core proof obligations; the last two provide independent cross-checks. Run with assertions enabled. `verify_lemma4.py` and `verify_boundary_largek.py` are bounded regression tests only. `uniform.py` and `cutoff.smt2` provide an additional SMT formulation (not required).

The optional `verify_unbounded.py` independently checks the same index bookkeeping with libisl. The core arithmetic verifier excludes 70,144 counterexample systems using only integer row operations; it does not assume that integer elimination is complete.

The proof is computer-assisted and depends on elementary integer-inequality elimination, Python, and the correspondence between the mathematical definitions and the code. It is not peer reviewed or formally kernel-certified. AI systems assisted with derivations, verification programs and drafting; the author should review this revision before submission. External mathematical review is welcome.

## License

- Software (`verification/`, scripts): MIT — see [LICENSE](LICENSE).
- Manuscript and proof text (`paper/`): CC BY 4.0 — see
  [LICENSE-CC-BY-4.0.md](LICENSE-CC-BY-4.0.md).
