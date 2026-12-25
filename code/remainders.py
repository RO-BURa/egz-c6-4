# Remainder types for L = 87, 86, 85 and their compatible triples.
import sys, itertools, json
from collections import Counter
sys.path.insert(0, '/mnt/project-files/zero-sum-c6-4/code')
from compat import compatible, TRIPLES, ztfree
from ag43 import ext
d = json.load(open('/mnt/project-files/zero-sum-c6-4/v4_orbits4.json'))
V4 = [tuple(p) for p in d['V4']]; W = set(V4)
# stabilizer (recompute quickly from v4stab logic is slow); use orbit reps by brute
# force invariants is unsafe, so just test every choice (20, 190, 1140 cases).
def summary(R, tag):
    comp = [T for T in TRIPLES if compatible(T, R)]
    nonw = [T for T in comp if not (len(set(T)) == 1 and T[0] in W)]
    return len(comp), nonw
print('Ext(V4 minus a point):', sorted(set(len(ext([p for p in V4 if p != w])) for w in V4)))
res = {}
for w0 in V4:
    R = Counter({w: 2 for w in V4}); R[w0] = 1
    n, nonw = summary(R, 'L87'); res.setdefault('L87', set()).add((n, len(nonw)))
for w0 in V4:
    R = Counter({w: 2 for w in V4}); del R[w0]
    n, nonw = summary(R, 'L86a'); res.setdefault('L86a 2(W-w0)', set()).add((n, len(nonw)))
    if nonw: print('86a nonW', w0, nonw)
for w0, w1 in itertools.combinations(V4, 2):
    R = Counter({w: 2 for w in V4}); R[w0] = 1; R[w1] = 1
    n, nonw = summary(R, 'L86b'); res.setdefault('L86b 2W-w0-w1', set()).add((n, len(nonw)))
print({k: sorted(v) for k, v in res.items()}, flush=True)
