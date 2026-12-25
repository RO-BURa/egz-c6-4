# Stabilizer of the 20-cap V4 in AGL(4,3), and orbits on its 4-subsets.
import sys, itertools, json
import numpy as np
sys.path.insert(0, '/mnt/project-files/zero-sum-c6-4/code')
from ag43 import is_cap
V4 = []
for i in range(3):
    for s in (1, -1):
        for t in (1, -1):
            v = [0, 0, 0, 0]; v[i] = s; v[3] = t; V4.append(tuple(x % 3 for x in v))
for s in itertools.product((1, -1), repeat=3): V4.append(tuple(x % 3 for x in s) + (0,))
V = np.array(V4); S = set(V4)
def inv3(M):
    # inverse mod 3 via adjugate brute force (Gauss)
    A = np.concatenate([M % 3, np.eye(4, dtype=int)], axis=1)
    for c in range(4):
        r = next((r for r in range(c, 4) if A[r, c] % 3), None)
        if r is None: return None
        A[[c, r]] = A[[r, c]]
        A[c] = (A[c] * (1 if A[c, c] == 1 else 2)) % 3
        for r2 in range(4):
            if r2 != c and A[r2, c]: A[r2] = (A[r2] - A[r2, c] * A[c]) % 3
    return A[:, 4:]
# fixed frame in V4
fr = None
for c in itertools.combinations(range(20), 5):
    M = np.array([V[c[i]] - V[c[0]] for i in range(1, 5)]).T
    if inv3(M) is not None: fr = c; break
Mi = inv3(np.array([V[fr[i]] - V[fr[0]] for i in range(1, 5)]).T)
G = []
for img in itertools.permutations(range(20), 5):
    N = np.array([V[img[i]] - V[img[0]] for i in range(1, 5)]).T
    A = (N @ Mi) % 3
    W = ((A @ (V - V[fr[0]]).T).T + V[img[0]]) % 3
    if all(tuple(w) in S for w in W):
        perm = [V4.index(tuple(w)) for w in W]
        if sorted(perm) == list(range(20)): G.append(perm)
print('stabilizer order', len(G))
orbs = {}
for R in itertools.combinations(range(20), 4):
    key = min(tuple(sorted(g[i] for i in R)) for g in G)
    orbs.setdefault(key, 0); orbs[key] += 1
print('orbits on 4-subsets', len(orbs), sorted(orbs.values()))
json.dump(G, open("/mnt/project-files/zero-sum-c6-4/v4_stab.json", "w"))
json.dump({'V4': V4, 'reps': [list(k) for k in orbs], 'sizes': list(orbs.values())},
          open('/mnt/project-files/zero-sum-c6-4/v4_orbits4.json', 'w'))
