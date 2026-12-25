import sys, itertools, json
from collections import Counter
sys.path.insert(0, '/mnt/project-files/zero-sum-c6-4/code')
from compat import compatible, TRIPLES
d = json.load(open('/mnt/project-files/zero-sum-c6-4/v4_orbits4.json'))
V4 = [tuple(p) for p in d['V4']]; W = set(V4)
G = json.load(open('/mnt/project-files/zero-sum-c6-4/v4_stab.json'))
def orbreps(k, ordered=False):
    seen = set(); reps = []
    for c in (itertools.permutations(range(20), k) if ordered else itertools.combinations(range(20), k)):
        key = min((tuple(g[i] for i in c) if ordered else tuple(sorted(g[i] for i in c))) for g in G)
        if key not in seen: seen.add(key); reps.append(key)
    return reps
out = {}
# (a) R = 2(W - w0) - w1  (ordered pair)
for (i0, i1) in orbreps(2, True):
    R = Counter({w: 2 for w in V4}); del R[V4[i0]]; R[V4[i1]] = 1
    comp = [T for T in TRIPLES if compatible(T, R)]
    out.setdefault('85a', []).append(((i0, i1), [T for T in comp if not (len(set(T)) == 1 and T[0] in W)], len(comp)))
for (i0, i1, i2) in orbreps(3):
    R = Counter({w: 2 for w in V4}); R[V4[i0]] = 1; R[V4[i1]] = 1; R[V4[i2]] = 1
    comp = [T for T in TRIPLES if compatible(T, R)]
    out.setdefault('85b', []).append(((i0, i1, i2), [T for T in comp if not (len(set(T)) == 1 and T[0] in W)], len(comp)))
for k, v in out.items():
    print(k, len(v), 'orbit reps')
    for rep, nonw, n in v: print('  ', rep, n, nonw)
json.dump({k: [[list(r), [list(map(list, T)) for T in nw], n] for r, nw, n in v] for k, v in out.items()},
          open('/mnt/project-files/zero-sum-c6-4/remainders85.json', 'w'))
