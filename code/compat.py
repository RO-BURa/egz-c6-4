# Compatible zero-sum triples for a remainder multiset R over F_3^4
# (single-triple swap test), as used in the structure argument.
import sys, itertools, json
from collections import Counter
sys.path.insert(0, '/mnt/project-files/zero-sum-c6-4/code')
P3 = [tuple(v) for v in itertools.product(range(3), repeat=4)]
def third(u, v): return tuple((-a - b) % 3 for a, b in zip(u, v))
TRIPLES = [(x, x, x) for x in P3] + [tuple(sorted((u, v, third(u, v)))) for u, v in itertools.combinations(P3, 2) if u < v < third(u, v)]
def ztfree(R):
    # R Counter; zero-triple-free iff all mult <= 2 and support is a cap
    if any(m > 2 for m in R.values()): return False
    S = [p for p, m in R.items() if m > 0]; Ss = set(S)
    for u, v in itertools.combinations(S, 2):
        if third(u, v) in Ss: return False
    return True
def compatible(T, R):
    Tc = Counter(T)
    # (i) one element of T, two of R
    for t in Tc:
        for u in [p for p in R if R[p] > 0]:
            v = third(t, u)
            if R.get(v, 0) < (2 if v == u else 1): continue
            R2 = Counter(R); R2[u] -= 1; R2[v] -= 1
            for x in T: R2[x] += 1
            R2[t] -= 1
            if not ztfree(+R2): return False
    # (ii) two elements of T, one of R
    for a, b in set(itertools.combinations(T, 2)):
        u = third(a, b)
        if R.get(u, 0) < 1: continue
        R2 = Counter(R); R2[u] -= 1
        for x in T: R2[x] += 1
        R2[a] -= 1; R2[b] -= 1
        if not ztfree(+R2): return False
    return True
if __name__ == '__main__':
    d = json.load(open('/mnt/project-files/zero-sum-c6-4/v4_orbits4.json'))
    V4 = [tuple(p) for p in d['V4']]
    W = set(V4)
    R = Counter({w: 2 for w in V4})
    print('R=2W:', [T for T in TRIPLES if compatible(T, R)].__len__())
    for w0 in [V4[0]]:
        R = Counter({w: 2 for w in V4}); R[w0] = 1
        comp = [T for T in TRIPLES if compatible(T, R)]
        print('R=2W-w0: compatible', len(comp))
        for T in comp:
            print(T, ['W' if x in W else 'out' for x in T], 'w0' if w0 in T else '')
