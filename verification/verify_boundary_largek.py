"""
Supplementary: directly verify the *conclusion* of the boundary lemma
(Thm 1's engine) at the state-set level, far beyond the finite base
(0 <= d,r <= 12, i.e. k <= 24), without using the deletion argument at all.

This does not replace the proof; it is a consistency check that the
reduction and the finite base are not hiding a failure at larger k.

Run: python3 verify_boundary_largek.py
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from two import engine, initial, boundary
from parity import edge, last


def boundary_holds(k, g):
    F = engine(k, k + g - 1)
    D = boundary if g == 1 else edge
    if F(initial(), 2 * k) != D(k, k):
        return False
    for r in range(1, k + 1):
        if r >= g:
            if F(D(k, r), 2 * k) != D(k, r - g):
                return False
        elif r == 1:
            if F(D(k, 1), 2 * k) != last(k):
                return False
    t = 2 * k - 3 if g == 1 else 2 * k - 1
    live = F(D(k, 0), t)
    return bool(live) and not F(live, 1)


if __name__ == '__main__':
    full = [24, 25, 30, 40, 50, 60, 80, 100, 150, 200, 300, 500]
    print("all r in 0..k, k in", full)
    t0 = time.time(); bad = 0
    for g in (1, 2):
        for k in full:
            s = time.time()
            ok = boundary_holds(k, g)
            if not ok:
                bad += 1
                print(f"  FAIL g={g} k={k}")
    print(f"  {len(full)*2} (g,k) pairs, failures={bad}, elapsed={time.time()-t0:.1f}s")

    print("sampled r, k=1000,2000")
    import random
    random.seed(1)
    for g in (1, 2):
        for k in (1000, 2000):
            rs = {0, 1, 2, 3, k // 2, k - 2, k - 1, k}
            rs |= {random.randrange(0, k + 1) for _ in range(8)}
            F = engine(k, k + g - 1); D = boundary if g == 1 else edge
            ok = F(initial(), 2 * k) == D(k, k)
            for r in rs:
                if r >= g:
                    ok &= F(D(k, r), 2 * k) == D(k, r - g)
                elif r == 1:
                    ok &= F(D(k, 1), 2 * k) == last(k)
            print(f"  g={g} k={k}: sampled {len(rs)} r, ok={ok}")
