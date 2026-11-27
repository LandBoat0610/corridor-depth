"""Direct audit from the channel definition; no automaton or solver."""
from functools import lru_cache

@lru_cache(None)
def outputs(w):
    if len(w)<2:
        return {w}
    return ({w[0]+y for y in outputs(w[1:])} |
            {w[1]+w[0]+y for y in outputs(w[2:])})

def received(seed,blocks,n):
    frontier=[seed]
    result=set()
    while frontier:
        w=frontier.pop()
        if len(w)>=n:
            result.update(y[:-1] for y in outputs(w[:n]))
        else:
            frontier.extend(w+u for u in blocks)
    return result

for k,g,depth,count in [(3,1,29,2),(3,2,21,2),(4,2,33,8)]:
    a='00'+'10'*(k-3)+'1111'
    b='01'*(k+g-2)+'1110'
    for n,expected in [(depth-1,count),(depth,0)]:
        common=received(a,(a,b),n)&received(b,(a,b),n)
        assert len(common)==expected
        print(k,g,n,len(common))
    outputs.cache_clear()
