"""Shared transition engine for the two length families."""
from functools import lru_cache
from itertools import product

A, B = 0, 1
FREE = '-'
BLOCKS = (A, B)


def choices(flag, current, following):
    if flag != FREE:
        return [(flag, FREE)]
    result = [(current, FREE)]
    if current != following:
        result.append((following, current))
    return result


def equal_moves(p, q, x, y, z, w):
    return {(a, b) for t, a in choices(p, x, y)
            for u, b in choices(q, z, w) if t == u}


def check_periods():
    for left, right in product(('01', '10'), repeat=2):
        x, y = left
        z, w = right

        def pair(states):
            middle = {v for p, q in states
                      for v in equal_moves(p, q, x, y, z, w)}
            return {v for p, q in middle
                    for v in equal_moves(p, q, y, x, w, z)}

        for state in product('-01', repeat=2):
            row = pair({state})
            assert row == pair(row)


def engine(k,m):
    words = ('00' + '10' * (k - 3) + '1111',
             '01' * (m - 1) + '1110')

    @lru_cache(None)
    def side(state):
        u, i, flag = state
        word = words[u]
        nxt = ([(u, i + 1)] if i + 1 < len(word)
               else [(v, 0) for v in BLOCKS])
        return [(value, (v, j, newflag)) for v, j in nxt
                for value, newflag in choices(flag, word[i], words[v][j])]

    def run(states, steps):
        for _ in range(steps):
            states = {(s, t) for left, right in states
                      for x, s in side(left) for y, t in side(right)
                      if x == y}
        return states
    return run


def initial():
    return {((A, 0, FREE), (B, 0, FREE))}


def boundary(k, r):
    flag = FREE if r == k else '1'
    right_types = BLOCKS if r == 0 else (B,)
    return {((u, 0, flag), (v, 2 * r, FREE))
            for u in BLOCKS for v in right_types}
