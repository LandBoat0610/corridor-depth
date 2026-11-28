"""
Bounded regression test for index / block-type bookkeeping.

This is not a proof of universal identities; use verify_unbounded.py for that purpose.
It transcribes, in exact integer arithmetic, the definitions of
    len(n,b), off(n,t,origin), u, v, w, block(n,t,z), pos(n,t,z)
used in the manuscript's SMT generator (uniform.py), and then checks, for
every discrete case (gap g, origin template, deletion side, block triple)
and a large range of (k, r):

  (i)  the deleted column and its two neighbours are identical alternating
       columns on both sides;
  (ii) the six endpoint-index equalities have the same truth value in the
       long instance (k, r) and the short instance (k', r'), and the
       block type at the endpoint agrees.

Run:  python3 verify_lemma4.py
Exit code 0 on success.
"""
from itertools import product

A, B = 'A', 'B'


def columns(block, k, g):
    """Column list (two-bit words) of a block, length in columns."""
    if block == A:
        return ['00'] + ['10'] * (k - 3) + ['11', '11']
    return ['01'] * (k + g - 2) + ['11', '10']


def make(g):
    def L(n, b):
        return n + (g if b == B else 0)

    def OFF(n, t, origin):
        return (0, n, t, n + 1)[origin]

    def pos_block(n, t, z, origin, b0, b1, b2):
        u = OFF(n, t, origin) + z
        v = u - L(n, b0)
        w = v - L(n, b1)
        if v < 0:
            return u, b0
        if w < 0:
            return v, b1
        return w, b2
    return L, OFF, pos_block


def check_i(k, g, cutleft, r):
    """(i): deleted triple identical and alternating on both sides."""
    colsA, colsB = columns(A, k, g), columns(B, k, g)
    c = 5 if cutleft else (k - r + 5)
    def alternating_run(cols, start, alt):
        # columns start-1..start+1 must equal `alt`
        return all(0 <= j < len(cols) and cols[j] == alt
                   for j in (c - 1, c, c + 1))
    return alternating_run(colsA, c, '10') and alternating_run(colsB, c, '01')


def check_ii(k, g, cutleft, origin, b0, b1, b2, r):
    L, OFF, pb = make(g)
    if cutleft:
        if not (k - r > 12):
            return None
        K, R = k - 1, r
    else:
        if not (r > 12):
            return None
        K, R = k - 1, r - 1
    if not (OFF(k, r, origin) < L(k, b0)):
        return None
    if not (OFF(K, R, origin) < L(K, b0)):
        return None
    if not (OFF(k, r, origin) + k - L(k, b0) - L(k, b1) < L(k, b2)):
        return None
    if not (OFF(K, R, origin) + K - L(K, b0) - L(K, b1) < L(K, b2)):
        return None
    pl, bl = pb(k, r, k, origin, b0, b1, b2)
    ps, bs = pb(K, R, K, origin, b0, b1, b2)
    eqL = tuple(pl == x for x in (0, k, k + 1, r, r - 1, r - 2))
    eqS = tuple(ps == x for x in (0, K, K + 1, R, R - 1, R - 2))
    return eqL == eqS and bl == bs


def run(kmax=300):
    total_ii = 0
    bad_ii = 0
    total_i = 0
    bad_i = 0
    for g in (1, 2):
        for origin in range(4):
            for cutleft in (True, False):
                for b0, b1, b2 in product((A, B), repeat=3):
                    for k in range(3, kmax + 1):
                        for r in range(0, k + 1):
                            # (i) — only for the deletion that actually applies
                            applies = (k - r > 12) if cutleft else (r > 12)
                            if applies:
                                total_i += 1
                                if not check_i(k, g, cutleft, r):
                                    bad_i += 1
                                    if bad_i <= 5:
                                        print("  I MISMATCH", g, cutleft, k, r)
                            # (ii)
                            res = check_ii(k, g, cutleft, origin, b0, b1, b2, r)
                            if res is None:
                                continue
                            total_ii += 1
                            if not res:
                                bad_ii += 1
                                if bad_ii <= 5:
                                    print("  II MISMATCH", g, origin, cutleft,
                                          b0, b1, b2, k, r)
    print(f"(i)  column-triple checks: {total_i}, failures: {bad_i}")
    print(f"(ii) endpoint/type checks: {total_ii}, failures: {bad_ii}")
    return bad_i == 0 and bad_ii == 0


def large_samples():
    """Spot-check enormous k to show nothing breaks far outside the sweep."""
    import random
    random.seed(7)
    bad = 0
    for g in (1, 2):
        for origin in range(4):
            for cutleft in (True, False):
                for b0, b1, b2 in product((A, B), repeat=3):
                    for k in (10**4, 10**5, 10**6, 10**7):
                        ks = [0, 1, 2, 13, 14, k // 3, k // 2, k - 14, k - 2, k]
                        ks += [random.randrange(14, k) for _ in range(4)]
                        for r in ks:
                            res = check_ii(k, g, cutleft, origin, b0, b1, b2, r)
                            if res is False:
                                bad += 1
    print(f"large-k samples (up to 1e7): failures: {bad}")
    return bad == 0


if __name__ == '__main__':
    ok = run(kmax=300)
    ok = large_samples() and ok
    print("LEMMA4:", "PASS" if ok else "FAIL")
    raise SystemExit(0 if ok else 1)
