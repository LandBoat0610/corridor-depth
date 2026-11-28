"""Emit derivations and check them without using the elimination algorithm.
JSON lines: one ordered obligation per line. Each step is a normalization
('n', parent) or positive linear combination ('a', parent, parent, m, n).
"""
import json
from math import gcd
from functools import reduce
import exact_linear as E

def derive(rows):
    vals=list(map(tuple,rows)); steps=[]
    def add(row,step):
        vals.append(tuple(row)); steps.append(step); return len(vals)-1
    def norm(i):
        row=vals[i]; g=reduce(gcd,map(abs,row[:3]),0)
        return add([x//g for x in row],['n',i]) if g>1 else i
    active={vals[i]:i for i in range(len(vals))}
    active={vals[t]:t for t in map(norm,list(active.values()))}
    for axis in (2,1,0,None):
        for row,i in active.items():
            if row[:3]==(0,0,0) and row[3]<0: return steps,i
        if axis is None: break
        pos=[(a,i) for a,i in active.items() if a[axis]>0]
        neg=[(b,j) for b,j in active.items() if b[axis]<0]
        active={a:i for a,i in active.items() if a[axis]==0}
        for a,i in pos:
            for b,j in neg:
                m,n=-b[axis],a[axis]
                t=norm(add([m*x+n*y for x,y in zip(a,b)],['a',i,j,m,n]))
                active[vals[t]]=t
    raise ValueError('no contradiction')

def check(rows,steps,end):
    vals=list(map(tuple,rows))
    def parent(i):
        if type(i) is not int or not 0<=i<len(vals): raise ValueError('bad parent')
        return vals[i]
    for step in steps:
        if step[0]=='n' and len(step)==2:
            a=parent(step[1]); g=reduce(gcd,map(abs,a[:3]),0)
            if g<=1: raise ValueError('bad divisor')
            vals.append(tuple(x//g for x in a))
        elif step[0]=='a' and len(step)==5:
            _,i,j,m,n=step
            if any(type(x) is not int or x<=0 for x in (m,n)): raise ValueError('bad multiplier')
            vals.append(tuple(m*x+n*y for x,y in zip(parent(i),parent(j))))
        else: raise ValueError('bad step')
    a=parent(end)
    if a[:3]!=(0,0,0) or a[3]>=0: raise ValueError('no contradiction')

def run(path,emit):
    original=E.reject
    with open(path,'w' if emit else 'r',encoding='utf-8') as f:
        def reject(rows,label):
            E.checks+=1
            if emit:
                steps,end=derive(rows); f.write(json.dumps([steps,end],separators=(',',':'))+'\n')
            else:
                steps,end=json.loads(f.readline()); check(rows,steps,end)
        E.reject=reject
        try:
            E.verify()
            if not emit and f.read(1): raise ValueError('extra certificate records')
        finally: E.reject=original
    print('Certificate generation PASS' if emit else 'Certificate replay PASS')

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(); p.add_argument('mode',choices=['emit','check']); p.add_argument('path'); a=p.parse_args(); run(a.path,a.mode=='emit')
