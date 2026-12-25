# (a) No cap of size 21 in AG(4,3).  (b) Every 20-cap is affinely equivalent
# to V4: enumerate all 20-caps containing the standard affine frame
# {0,e1,e2,e3,e4} (every 20-cap contains an affine frame, since it spans), and
# test each for equivalence with V4 by mapping frames.
import sys, itertools, json
import numpy as np
sys.path.insert(0, '/mnt/project-files/zero-sum-c6-4/code')
from fullsat import P3, PI, LINES
from pysat.solvers import Glucose4
from pysat.card import CardEnc, EncType
def base(k):
    x = [i + 1 for i in range(81)]; cl = [[-x[a], -x[b], -x[c]] for a, b, c in LINES]
    enc = CardEnc.atleast(lits=x, bound=k, top_id=81, encoding=EncType.totalizer)
    cl += enc.clauses
    return x, cl
x, cl = base(21)
fr = [PI[p] for p in [(0,0,0,0),(1,0,0,0),(0,1,0,0),(0,0,1,0),(0,0,0,1)]]
s = Glucose4(bootstrap_with=cl + [[x[i]] for i in fr])
print('21-cap containing frame:', s.solve())
x, cl = base(20)
s = Glucose4(bootstrap_with=cl + [[x[i]] for i in fr])
caps = []
while s.solve():
    m = s.get_model(); C = [i for i in range(81) if m[i] > 0]
    caps.append(C); s.add_clause([-x[i] for i in C])
print('20-caps containing standard frame:', len(caps))
d = json.load(open('/mnt/project-files/zero-sum-c6-4/v4_orbits4.json'))
V4 = np.array(d['V4']); SV = set(map(tuple, V4.tolist()))
def inv3(M):
    A = np.concatenate([M % 3, np.eye(4, dtype=int)], axis=1)
    for c in range(4):
        r = next((r for r in range(c, 4) if A[r, c] % 3), None)
        if r is None: return None
        A[[c, r]] = A[[r, c]]; A[c] = (A[c] * (1 if A[c, c] == 1 else 2)) % 3
        for r2 in range(4):
            if r2 != c and A[r2, c]: A[r2] = (A[r2] - A[r2, c] * A[c]) % 3
    return A[:, 4:]
F = np.array([P3[i] for i in fr])  # standard frame
allok = True
for C in caps:
    CP = np.array([P3[i] for i in C])
    # find affine map sending C onto V4: send frame F (in C) to some ordered 5-tuple of V4
    found = False
    for img in itertools.permutations(range(20), 5):
        Q = V4[list(img)]
        N = (Q[1:] - Q[0]).T % 3
        if inv3(N) is None: continue
        W = ((N @ (CP - F[0]).T).T + Q[0]) % 3   # F-basis is e1..e4 so M = N
        if set(map(tuple, W.tolist())) == SV: found = True; break
    if not found: allok = False; print('NOT equivalent:', C)
print('all equivalent to V4:', allok)
