"""Unbounded index proof via integer inequalities and exact elimination.
No third-party imports, no parameter sampling. Each rejected counterexample
system is proved inconsistent by nonnegative linear combinations of its rows.
Rows represent a*d+b*r+c*j+e >= 0. Integer strict inequalities use a unit gap.
"""
from itertools import product
from math import gcd
from functools import reduce

class Lin(tuple):
    def __new__(cls, x=0):
        return tuple.__new__(cls, (0,0,0,x) if isinstance(x,int) else x)
    def __add__(self, other): return Lin(tuple(a+b for a,b in zip(self,Lin(other))))
    __radd__=__add__
    def __neg__(self): return Lin(tuple(-a for a in self))
    def __sub__(self, other): return self+-Lin(other)
    def __rsub__(self, other): return Lin(other)+-self
    def __mul__(self, n): return Lin(tuple(n*a for a in self))
    __rmul__=__mul__

d,r,j = map(Lin, [(1,0,0,0),(0,1,0,0),(0,0,1,0)])
k=d+r

def ge(a,b=0): return Lin(a)-b

def lt(a,b): return Lin(b)-a-1

def eq(a,b): return [ge(a,b),ge(b,a)]

def neq(a,b): return [[lt(a,b)],[lt(b,a)]]

def normalize(row):
    # Integer tightening: g divides the variable part, so floor(e/g) is exact.
    g=reduce(gcd,(abs(x) for x in row[:3]),0)
    return Lin(tuple(x//g for x in row)) if g else row

def impossible(rows):
    rows=set(map(normalize,rows))
    for i in (2,1,0):
        if any(not any(x[:3]) and x[3]<0 for x in rows): return True
        pos=[x for x in rows if x[i]>0]; neg=[x for x in rows if x[i]<0]
        rows={x for x in rows if not x[i]}
        rows.update(normalize((-b[i])*a+a[i]*b) for a in pos for b in neg)
    return any(x[3]<0 for x in rows)

checks=0

def reject(rows, label):
    global checks
    checks+=1
    if not impossible(rows): raise ValueError(('unproved counterexample system',label,rows))

def imply(base, conditions, label):
    for row in conditions: reject(base+[-row-1],label)

def offset(n,t,origin): return (Lin(0),n,t,n+1)[origin]

def blocks_at(n,off,idx,blocks,g):
    p=off+idx
    for b in blocks:
        L=n+g*b
        yield b,p,[ge(p),lt(p,L)]
        p=p-L

def columns(n,off,idx,blocks,g):
    for b,p,dom in blocks_at(n,off,idx,blocks,g):
        if b:
            L=n+g
            yield 1,dom+[lt(p,L-2)]
            yield 3,dom+eq(p,L-2)
            yield 2,dom+eq(p,L-1)
        else:
            yield 0,dom+eq(p,0)
            yield 2,dom+[ge(p,1),lt(p,n-2)]
            yield 3,dom+[ge(p,n-2)]

def verify():
    global checks
    checks=0
    cases=0
    for g,bs,o,side in product((1,2),product((0,1),repeat=3),range(4),('d','r')):
        label=(g,bs,o,side)
        N=k-1; R=r-(side=='r'); c=Lin(5) if side=='d' else d+5
        a=offset(k,r,o); b=offset(N,R,o)
        base=[ge(d),ge(r),ge(d if side=='d' else r,13)]
        legal=[ge(a),lt(a,k+g*bs[0])]; short=[ge(b),lt(b,N+g*bs[0])]
        imply(base+legal,short,(label,'legal forward'))
        imply(base+short,legal,(label,'legal reverse'))
        base+=legal
        imply(base,[ge(c,1),lt(c,k-2),lt(a+k,3*k+g*sum(bs)),lt(b+N,3*N+g*sum(bs))],(label,'coverage'))
        for region,J in [([lt(j,c)],j),([lt(c,j)],j-1)]:
            dom=base+[ge(j),lt(j,k+1)]+region
            for x,P in columns(k,a,j,bs,g):
                for y,Q in columns(N,b,J,bs,g):
                    if x!=y: reject(dom+P+Q,(label,'column',x,y))
        for delta in (-1,0,1):
            for x,P in columns(k,a,c+delta,bs,g):
                for y,Q in columns(N,b,c,bs,g):
                    if x!=y or x not in (1,2): reject(base+P+Q,(label,'neighbor',delta,x,y))
        for u,p,P in blocks_at(k,a,k,bs,g):
            for v,q,Q in blocks_at(N,b,N,bs,g):
                dom=base+P+Q
                if u!=v: reject(dom,(label,'endpoint block'))
                for L,M in zip((0,k,k+1,r,r-1,r-2),(0,N,N+1,R,R-1,R-2)):
                    for z in neq(q,M): reject(dom+eq(p,L)+z,(label,'endpoint forward'))
                    for z in neq(p,L): reject(dom+eq(q,M)+z,(label,'endpoint reverse'))
        cases+=1
    if (cases, checks) != (128, 70144):
        raise RuntimeError(('unexpected proof-obligation count', cases, checks))
    print(f'{cases} discrete cases; {checks} impossible counterexample systems; PASS (unbounded, standard library only)')

if __name__=='__main__': verify()
