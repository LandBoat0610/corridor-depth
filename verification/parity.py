from two import A, B, FREE, BLOCKS

def edge(k,r):
    ans={((u,0,'1'),(v,2*r,FREE)) for u in BLOCKS
         for v in (BLOCKS if r==0 else (B,))}
    if r!=k:
        ans |= {((B,2*k,FREE),(v,2*r,'0' if v==A and r else FREE)) for v in BLOCKS}
    return ans

def last(k):
    return {((B,2*k,FREE),(B,2*k+2,FREE))}
