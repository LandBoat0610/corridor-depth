"""Independent unbounded integer-set check. Requires libisl (not Z3)."""
from ctypes import CDLL, c_void_p, c_char_p, c_int
from ctypes.util import find_library
from itertools import product

lib = CDLL(find_library('isl') or 'libisl.so.23')
def api(name, result, *args):
    fun = getattr(lib, 'isl_' + name)
    fun.restype, fun.argtypes = result, args
    return fun

ctx = api('ctx_alloc', c_void_p)()
read = api('set_read_from_str', c_void_p, c_void_p, c_char_p)
same = api('set_is_equal', c_int, c_void_p, c_void_p)
free = api('set_free', c_void_p, c_void_p)

def compare(left, right):
    a, b = [read(ctx, expr.encode()) for expr in (left, right)]
    if not a or not b or same(a,b) != 1:
        raise ValueError((left,right))
    free(a)
    free(b)

def graph(g, blocks, origin, side, short, mode):
    n = '(d+r-1)' if short else '(d+r)'
    phase = '(r-1)' if short and side == 'r' else 'r'
    off = ['0',n,phase,f'({n}+1)'][origin]
    cut = '5' if side=='d' else '(d+5)'
    # Index j is always measured on the long input.
    if mode=='column':
        regions=[(f'j<{cut}','j'),(f'j>{cut}','(j-1)' if short else 'j')]
    elif mode=='neighbor':
        regions=[('1=1',cut if short else f'({cut}+j)')]
    else: regions=[('1=1',n)]
    clauses=[]
    for region,idx in regions:
        pos=f'({off}+{idx})'
        for block in blocks:
            size=f'({n}+{g*block})'
            cond=f'({region} and 0<={pos}<{size})'
            if mode=='end':
                labels=['0',n,f'({n}+1)',phase,f'({phase}-1)',f'({phase}-2)']
                vals=[(f'{pos}={val}',i+1) for i,val in enumerate(labels)]
                vals.append(('1=1',0))
                vals=[(cond,v+10*block) for cond,v in vals]
            elif block:
                vals=[(f'{pos}<{size}-2',1),(f'{pos}={size}-2',3),(f'{pos}={size}-1',2)]
            else:
                vals=[(f'{pos}=0',0),(f'1<={pos}<{n}-2',2),(f'{pos}>={n}-2',3)]
            for test,val in vals:
                clauses.append(f'({cond} and {test} and v={val})')
            pos=f'({pos}-{size})'
    dom=f'd>=0 and r>=0 and {side}>12 and {off}<{n}+{g*blocks[0]}'
    if mode=='neighbor': dom+=' and -1<=j<=1'
    elif mode=='end': dom+=' and j=0'
    else: dom+=' and 0<=j<=d+r'
    return '{ [d,r,j,v] : '+dom+' and ('+' or '.join(clauses)+') }'

def main():
    count=0
    for g,blocks,origin,side in product((1,2),product((0,1),repeat=3),range(4),('d','r')):
        for mode in ('column','neighbor','end'):
            a,b=[graph(g,blocks,origin,side,q,mode) for q in (False,True)]
            compare(a,b)
            if mode=='neighbor':
                # All three long columns agree with a single short column;
                # exclude 00 and 11, for which idempotence was not claimed.
                compare(a,a[:-1].replace(' : ',' : (v=1 or v=2) and ',1)+'}')
            count+=1
    print(count,'parametric graph equalities passed (plus alternating-column checks)')
if __name__=='__main__': main()
