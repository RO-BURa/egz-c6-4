# Utilities for zero-sum checking over C_6^4.
import itertools
N=6; D=4
def enc(v): return tuple(x%N for x in v)
def count6(seq):
    """seq: dict point(tuple)->multiplicity. Returns number of 6-term zero-sum
    subsequences (terms counted by index) via generating-function DP."""
    from math import comb
    # dp[k] = dict sum->count
    dp=[dict() for _ in range(7)]; dp[0][(0,)*D]=1
    for p,c in seq.items():
        new=[dict(d) for d in dp]
        for k in range(7):
            for s,v in dp[k].items():
                for j in range(1,min(c,6-k)+1):
                    t=tuple((s[i]+j*p[i])%N for i in range(D))
                    new[k+j][t]=new[k+j].get(t,0)+v*comb(c,j)
        dp=new
    return dp[6].get((0,)*D,0)
def zerosums(seq):
    """List all 6-term zero-sum sub-multisets (as dict) supported on seq."""
    pts=list(seq); out=[]
    def rec(i,k,s,cur):
        if k==6:
            if all(x==0 for x in s): out.append(dict(cur))
            return
        if i==len(pts): return
        p=pts[i]
        for j in range(0,min(seq[p],6-k)+1):
            if j: cur[p]=j
            rec(i+1,k+j,tuple((s[t]+j*p[t])%N for t in range(D)),cur)
            if j: del cur[p]
    rec(0,0,(0,)*D,{})
    return out

def zerosums_fast(seq, limit=None):
    """All 6-term zero-sum sub-multisets of seq (dict point->mult), via
    meet-in-the-middle on 3-term sub-multisets. Returns list of dicts."""
    pts = sorted(seq)
    idx = {p: i for i, p in enumerate(pts)}
    from itertools import combinations_with_replacement
    groups = {}
    for c in combinations_with_replacement(range(len(pts)), 3):
        # multiplicity check inside the triple
        ok = True
        for i in set(c):
            if c.count(i) > seq[pts[i]]: ok = False; break
        if not ok: continue
        s = tuple(sum(pts[i][t] for i in c) % N for t in range(D))
        groups.setdefault(s, []).append(c)
    out = {}
    for s, A in groups.items():
        ns = tuple((-x) % N for x in s)
        Bl = groups.get(ns)
        if not Bl: continue
        for a in A:
            for b in Bl:
                m = tuple(sorted(a + b))
                if m in out: continue
                ok = True
                for i in set(m):
                    if m.count(i) > seq[pts[i]]: ok = False; break
                if ok:
                    out[m] = None
                    if limit and len(out) >= limit: break
    res = []
    for m in out:
        d = {}
        for i in m: d[pts[i]] = d.get(pts[i], 0) + 1
        res.append(d)
    return res
