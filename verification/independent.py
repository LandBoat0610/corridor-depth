"""Independent boundary audit. Python 3.9+, standard library only.

Tile one or two output positions at a time by disjoint matching edges.
The final edge may enter the first unprocessed position. Enumerate bit
masks directly; the original proof verifier is neither read nor imported.
"""
from functools import lru_cache
from itertools import product

IDLE = -1
BLOCKS = 'AB'


@lru_cache(maxsize=None)
def matching_outputs(bits, pending):
    """For a window plus one lookahead, enumerate (output, outgoing flag)."""
    width = len(bits) - 1
    outcomes = set()
    for mask in range(1 << width):
        if mask & (mask << 1) or (pending != IDLE and mask & 1):
            continue
        row = list(bits)
        if pending != IDLE:
            row[0] = str(pending)
        for i in range(width):
            if mask & (1 << i):
                # Equal-letter swaps are removable without changing any output.
                if bits[i] == bits[i+1]:
                    break
                row[i], row[i+1] = row[i+1], row[i]
        else:
            carry = int(row[-1]) if mask >> (width-1) else IDLE
            outcomes.add((''.join(row[:-1]), carry))
    return outcomes


def machine(k, gap):
    words = {'A': '00'+'10'*(k-3)+'1111',
             'B': '01'*(k+gap-2)+'1110'}

    @lru_cache(None)
    def side(start, width):
        block, i, flag = start
        options = [(block, i, '')]
        for _ in range(width):
            step = []
            for b, j, prefix in options:
                extended = prefix + words[b][j]
                if j+1 == len(words[b]):
                    step.extend((n, 0, extended) for n in BLOCKS)
                else:
                    step.append((b, j+1, extended))
            options = step
        moves = []
        for b, j, prefix in options:
            outcomes = matching_outputs(prefix+words[b][j], flag)
            moves.extend((out, (b,j,carry)) for out, carry in outcomes)
        return moves

    def advance(states, length):
        for width in [2]*(length//2)+[1]*(length%2):
            states = {(a,b) for left,right in states
                      for x,a in side(left,width)
                      for y,b in side(right,width) if x==y}
        return states
    return advance


def frontier(k,g,r):
    leftflag = IDLE if g==1 and r==k else 1
    right = 'B' if r else BLOCKS
    result = {((u,0,leftflag),(v,2*r,IDLE)) for u,v in product(BLOCKS,right)}
    if g==2 and r<k:
        for v in BLOCKS:
            flag = 0 if r and v=='A' else IDLE
            result.add((('B',2*k,IDLE),(v,2*r,flag)))
    return result


def check(ok, label):
    if not ok:
        raise ValueError(f'Failed audit: {label}')


def verify():
    for left,right in product(('010','101'),repeat=2):
        def images(states):
            return {(a,b) for p,q in states
                    for x,a in matching_outputs(left,p)
                    for y,b in matching_outputs(right,q) if x==y}
        for s in product((IDLE,0,1),repeat=2):
            once=images({s})
            check(once==images(once),('idempotence',left,right,s))
    counts=[]
    for gap in (1,2):
        total=0
        for d,r in product(range(13),repeat=2):
            k=d+r
            if k<3 or (d==1 and gap==2):
                continue
            total+=1
            F=machine(k,gap)
            E=frontier(k,gap,r)
            H={(('B',2*k,IDLE),('B',2*k+2,IDLE))}
            where=(k,gap,r)
            if d==0:
                I={(('A',0,IDLE),('B',0,IDLE))}
                check(F(I,2*k)==E, ('initial',where))
            if r>=gap:
                check(F(E,2*k)==frontier(k,gap,r-gap),('macro',where))
            elif r:
                check(F(E,2*k)==H,('odd terminal entrance',where))
            else:
                t=2*k-3 if gap==1 else 2*k-1
                check(F(E,t) and not F(E,t+1),('tail',where))
                if gap==2:
                    check(F(H,1) and not F(H,2),('odd tail',where))
        counts.append(total)
    print('matching-mask audit passed: 36 idempotence rows;',counts,'parameter representatives')


if __name__=='__main__':
    verify()
