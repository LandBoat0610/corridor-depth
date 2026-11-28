"""Universal arithmetic checks using exact Presburger integer sets (libisl)."""
from itertools import product
from cutoff_isl import graph, compare


def main():
    count=0
    for g, blocks, origin, side in product((1,2),product((0,1),repeat=3),range(4),('d','r')):
        n='(d+r)'; N='(d+r-1)'; R='(r-1)' if side=='r' else 'r'
        off=['0',n,'r',f'({n}+1)'][origin]
        OFF=['0',N,R,f'({N}+1)'][origin]
        c='5' if side=='d' else '(d+5)'
        dom=f'd>=0 and r>=0 and {side}>12'
        def S(cond): return '{ [d,r] : '+dom+' and ('+cond+') }'
        legal=f'0<={off}<{n}+{g*blocks[0]}'
        short=f'0<={OFF}<{N}+{g*blocks[0]}'
        compare(S(legal),S(short))
        compare(S(legal),S(legal+f' and 1<={c}<={n}-3 and {off}+{n}<{3}*{n}+{g*sum(blocks)} and {OFF}+{N}<3*{N}+{g*sum(blocks)}'))
        for mode in ('column','neighbor','end'):
            a,b=[graph(g,blocks,origin,side,q,mode) for q in (False,True)]
            compare(a,b)
            if mode=='neighbor':
                compare(a,a[:-1].replace(' : ',' : (v=1 or v=2) and ',1)+'}')
        count+=1
    # H starts at the last two columns of B on the two sides: 11 | 10.
    # Their next bits are 1 and 0; after the first move they are 1 and 0,
    # with following bits 1 and 0 (both next blocks start in 0).
    from two import equal_moves
    p=equal_moves('-','-','1','1','1','0')
    assert p and not {s for a,b in p for s in equal_moves(a,b,'1','1','0','0')}
    print(f'{count} discrete cases: legality, coverage, cut bounds, 384 universal graph equalities and alternating checks PASS; H PASS')
if __name__=='__main__': main()
