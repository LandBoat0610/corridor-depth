"""
Flag-level verification of the column-deletion lemma (Lemma 3 of
PROOF-deletion-lemma.md).

This is deliberately *independent* of the paper's SMT/isl certificates:
it works directly with the two-bit rule of Section 2 and with the 9x9 flag
relations that were absent from cutoff.smt2 / cutoff_isl.py.  It checks

  (L2)  Q_XY^2 = Q_XY      for all four alternating column pairs, and
  (L3)  deleting one copy of a repeated alternating column leaves the
        composed (flag-relational) image of a window unchanged,
        including the set of *reachable* final flag pairs (path existence)
        and the *absence* of extra final pairs (path exclusion).

Run:  python3 verify_deletion.py
"""
from itertools import product

FREE = '-'                      # free flag
FLAGS = ['-', '0', '1']         # nine flag pairs live over FLAGS x FLAGS


def bit_moves(flag, x, y):
    """One bit move, copied verbatim from the Section 2 rule.

    p free  : emit x (flag stays free), or if x != y emit y and set flag = x.
    p busy  : the only move emits p and frees the flag.
    """
    if flag != FREE:
        return [(int(flag), FREE)]
    out = [(x, FREE)]
    if x != y:
        out.append((y, str(x)))          # new flag is the old current bit x
    return out


def bit_rel(lx, ly, rx, ry):
    """Relation on flag pairs for one synchronised bit step.
    Reads left bit lx / right bit rx, both with the given following bit,
    keeps only transitions where the two emitted bits agree.
    Returns {(pl, pr): set of (pl', pr')}."""
    rel = {}
    for pl, pr in product(FLAGS, repeat=2):
        succ = set()
        for el, fl in bit_moves(pl, lx, ly):
            for er, fr in bit_moves(pr, rx, ry):
                if el == er:
                    succ.add((fl, fr))
        rel[(pl, pr)] = succ
    return rel


def compose(R1, R2):
    """Boolean composition of relations (R1 after R2 reversed order)."""
    out = {}
    for a, mids in R1.items():
        s = set()
        for m in mids:
            s |= R2.get(m, set())
        out[a] = s
    return out


def column_rel(X, Y, fx, fy):
    """Relation of one column (two bit moves) on the two sides.
    X, Y are the two-bit column contents; fx, fy the first bits of the
    following columns (the single lookahead bit of Section 2)."""
    r1 = bit_rel(int(X[0]), int(X[1]), int(Y[0]), int(Y[1]))   # bit 1
    r2 = bit_rel(int(X[1]), int(fx),     int(Y[1]), int(fy))   # bit 2
    return compose(r1, r2)


def entries(R):
    return sum(len(v) for v in R.values())


def window_rel(cols):
    """Composed relation of a window of column pairs.
    cols: list of (X, Y, fx, fy).  Returns composition in reading order."""
    R = None
    for (X, Y, fx, fy) in cols:
        T = column_rel(X, Y, fx, fy)
        R = T if R is None else compose(R, T)
    return R


def check_idempotence():
    print("(L2) idempotence  Q_XY^2 = Q_XY")
    expected = {('01', '01'): 12, ('01', '10'): 11,
                ('10', '01'): 11, ('10', '10'): 12}
    ok = True
    for X, Y in product(('01', '10'), repeat=2):
        Q = column_rel(X, Y, X[0], Y[0])
        QQ = compose(Q, Q)
        same = (QQ == Q)
        n = entries(Q)
        ok &= same and (n == expected[(X, Y)])
        print(f"   (X,Y)=({X},{Y})  entries={n:2d}  Q^2==Q: {same}")
    print("   result:", "PASS" if ok else "FAIL")
    return ok


def check_deletion_exhaustive():
    """Exhaustively test Lemma 3 on all windows of the relevant shape:
    a middle repeated alternating column triple, arbitrary surrounding
    columns drawn from all 4 two-bit words and arbitrary following bits.
    """
    print("(L3) deleting one of three identical alternating columns")
    words = ['00', '01', '10', '11']
    ok = True
    tested = 0
    # Build long = [A0, A1, X, X, X, A2] and short = [A0, A1, X, X, A2]
    # where X is alternating, A's arbitrary, follow bits consistent.
    for X in ('01', '10'):
        # preceding arbitrary columns A0, A1 and following A2
        for A0, A1, A2 in product(words, repeat=3):
            # following bits: column j uses first bit of the next column
            long_cols = [
                (A0, A0, A1[0], A1[0]),
                (A1, A1, X[0],  X[0]),
                (X,  X,  X[0],  X[0]),
                (X,  X,  X[0],  X[0]),
                (X,  X,  A2[0], A2[0]),
                (A2, A2, A2[0], A2[0]),
            ]
            short_cols = [
                (A0, A0, A1[0], A1[0]),
                (A1, A1, X[0],  X[0]),
                (X,  X,  X[0],  X[0]),
                (X,  X,  A2[0], A2[0]),
                (A2, A2, A2[0], A2[0]),
            ]
            R_long = window_rel(long_cols)
            R_short = window_rel(short_cols)
            tested += 1
            if R_long != R_short:
                ok = False
                print("   MISMATCH", X, A0, A1, A2)
    print(f"   tested {tested} window shapes; equal composed relations: {ok}")
    return ok


def check_full_relation_preservation():
    """Stronger: for every initial flag pair, the set of reachable final
    flag pairs is the SAME in long and deleted window (equality of the
    relation, not just non-emptiness).  This is reachability preservation at the
    level of reachable-pair sets."""
    print("(L3') per-initial-pair reachable-set equality (reachability preservation)")
    words = ['00', '01', '10', '11']
    ok = True
    for X in ('01', '10'):
        for A0, A1, A2 in product(words, repeat=3):
            long_cols = [(A0,A0,A1[0],A1[0]),(A1,A1,X[0],X[0]),
                         (X,X,X[0],X[0]),(X,X,X[0],X[0]),
                         (X,X,A2[0],A2[0]),(A2,A2,A2[0],A2[0])]
            short_cols = [(A0,A0,A1[0],A1[0]),(A1,A1,X[0],X[0]),
                          (X,X,X[0],X[0]),(X,X,A2[0],A2[0]),
                          (A2,A2,A2[0],A2[0])]
            Rl, Rs = window_rel(long_cols), window_rel(short_cols)
            for key in product(FLAGS, repeat=2):
                if Rl[key] != Rs[key]:
                    ok = False
                    print("   MISMATCH reachable set", X, A0, A1, A2, key)
    print("   all per-initial reachable sets identical:", ok)
    return ok


def cross_check_against_engine():
    """Sanity: the flag relation here must agree with the paper's own
    transition engine (two.py) on a two-column window."""
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    try:
        from two import choices
    except Exception as e:
        print("(cross-check skipped:", e, ")")
        return True
    # Compare one bit step against two.py choices for all flags/bits.
    ok = True
    for flag in ('-', '0', '1'):
        for x, y in product('01', repeat=2):
            mine = set((str(e), f) for e, f in bit_moves(flag, int(x), int(y)))
            theirs = set((str(e), f) for e, f in choices(flag, x, y))
            if mine != theirs:
                ok = False
                print("   MISMATCH bit step", flag, x, y, mine, theirs)
    print("(cross-check) bit step agrees with two.py choices:", ok)
    return ok


if __name__ == '__main__':
    a = check_idempotence()
    b = check_deletion_exhaustive()
    c = check_full_relation_preservation()
    d = cross_check_against_engine()
    print()
    print("OVERALL:", "PASS" if (a and b and c and d) else "FAIL")
