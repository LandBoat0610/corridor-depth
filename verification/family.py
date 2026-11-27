"""Finite base cases for both length gaps. Run normally: python3 family.py."""
from parity import edge, last
from two import engine, initial, boundary, check_periods
from itertools import product

def finite():
    check_periods()
    counts = [0,0]
    for d,r in product(range(13), repeat=2):
        k=d+r
        if k<3: continue
        for g in (1,2):
            if g==2 and d==1: continue
            F=engine(k,k+g-1)
            D=boundary if g==1 else edge
            if r==k:
                assert F(initial(),2*k)==D(k,k)
            if r>=g:
                assert F(D(k,r),2*k)==D(k,r-g)
            elif r==1:
                assert F(D(k,1),2*k)==last(k)
            else:
                t=2*k-3 if g==1 else 2*k-1
                live=F(D(k,0),t)
                assert live and not F(live,1)
                if g==2: assert F(last(k),1) and not F(last(k),2)
            counts[g-1]+=1
    print('finite representative counts:',counts)

if __name__=='__main__': finite()
