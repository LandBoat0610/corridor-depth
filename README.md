# Exact extinction depths for two families in the radius-one limited permutation channel

**Xinyi Zhou**
School of Intelligent Software and Engineering, Nanjing University

Research manuscript · 27 November 2026

[English manuscript (PDF)](paper/corridor-depth.pdf) · [Editable source](paper/paper-en.html) · [Proof supplement (LaTeX)](paper/deletion-lemma.tex) · [Verification record](VERIFICATION.md)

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

## How it relates to [2]

- **Borrowed:** the extinction-depth framework and the finite-graph
  criterion are from [2]. This repository does not introduce a new framework.
- **New here:** the closed forms for all `k`; a flag-level *column-deletion
  path-bijection lemma*; and a solver-free finite index check. See
  `paper/deletion-lemma.tex` for the rigorous standalone proof, and §4–§5 of
  the manuscript for the same argument in context.

## Repository layout

```
corridor-depth/
├── README.md                 this file
├── VERIFICATION.md           what each script checks and the observed output
├── CITATION.cff              citation metadata
├── LICENSE                   MIT (software)
├── LICENSE-CC-BY-4.0.md      CC BY 4.0 (manuscript)
├── requirements.txt          dependencies (standard library plus optional tools)
├── paper/
│   ├── corridor-depth.pdf    compiled manuscript
│   ├── paper-en.html         HTML source of the manuscript
│   ├── deletion-lemma.tex    rigorous standalone proof (Lemmas 1–4, Theorem)
│   └── proof-notes.zh.md     Chinese working notes on the proof
└── verification/
    ├── two.py                shared transition engine
    ├── parity.py             g=2 boundary helpers (edge, last)
    ├── family.py             finite representatives (163 / 152)
    ├── independent.py        independent matching-mask audit
    ├── literal.py            brute-force output sets
    ├── uniform.py            SMT generator (reproduces cutoff.smt2)
    ├── cutoff.smt2           SMT-LIB query (optional)
    ├── cutoff_isl.py         isl parametric check (optional)
    ├── verify_deletion.py    flag-level deletion lemma (idempotence, path bijection)
    ├── verify_lemma4.py      solver-free finite index check (all k)
    └── verify_boundary_largek.py  direct boundary-lemma check at large k
```

## Reproduce

Requires Python 3.9+ (standard library only for the core checks). From the
repository root:

```sh
cd verification

# core, solver-free
python3 family.py            # finite representative counts: [163, 152]
python3 independent.py       # matching-mask audit: 36 rows; [163, 152]
python3 literal.py           # brute-force last live / first dead windows
python3 verify_deletion.py   # flag-level deletion lemma  -> OVERALL: PASS
python3 verify_lemma4.py     # finite index bookkeeping   -> LEMMA4: PASS
python3 verify_boundary_largek.py   # boundary lemma at large k -> failures=0

# optional second checks (need external solvers)
z3 cutoff.smt2               # unsat
python3 cutoff_isl.py        # isl parametric equalities (needs libisl)
python3 uniform.py > regenerated.smt2 && diff regenerated.smt2 cutoff.smt2
```

Run the scripts with Python assertions enabled (the default; do not pass `-O`).

## Verification status and trusted base

The result is a **computer-assisted proof**. Its trusted base is:

1. **Pure proofs:** the column-factorisation and column-deletion lemmas, the
   induction on `d + r`, and the terminal-row argument.
2. **Finite, code-checked enumeration:** the four `9x9` idempotence relations
   (`verify_deletion.py`), the `163 + 152` base representatives
   (`family.py` / `independent.py`), and the index-bookkeeping lemma
   (`verify_lemma4.py`, solver-free, exhaustively covering all discrete cases
   and `3 <= k <= 300` for all `(k, r)`, with samples to `k = 10^7`).
3. Correctness of the Python standard library. The `z3` / `isl` scripts are an
   *optional* second check and are **not** required for the proof.

The enumeration in step 2 covers all `k`: the branch conditions of the index
function are of the form `k >= c`, `k-r >= c`, `r >= c` with small `c`, so its
behaviour is constant on finitely many regions, each met by the sweep.

**Status:** computer-assisted, reproducible, and **not peer reviewed**. AI
systems assisted with the derivations, the verification programs, and the
drafting; the author has reviewed the proof and the code. External mathematical
review is welcome.

## License

- Software (`verification/`, scripts): MIT — see [LICENSE](LICENSE).
- Manuscript and proof text (`paper/`): CC BY 4.0 — see
  [LICENSE-CC-BY-4.0.md](LICENSE-CC-BY-4.0.md).
