# Check: is there a complete cap of size 19 (or 17/18 containing ...)?
# SAT: cap of size k in AG(4,3) that is complete (no point can be added).
import sys, itertools
sys.path.insert(0, '/mnt/project-files/zero-sum-c6-4/code')
from fullsat import P3, PI, LINES
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType
def complete_cap(k):
    x = [i + 1 for i in range(81)]; top = 81; cl = []
    for a, b, c in LINES: cl.append([-x[a], -x[b], -x[c]])
    # completeness: each p not in cap is third point of a secant
    sec = {}
    for a, b, c in LINES:
        for (p, q, r) in ((a, b, c), (b, c, a), (c, a, b)):
            top += 1; z = top  # z -> x[q] & x[r]
            cl += [[-z, x[q]], [-z, x[r]]]
            sec.setdefault(p, []).append(z)
    for p in range(81): cl.append([x[p]] + sec[p])
    enc = CardEnc.equals(lits=x, bound=k, top_id=top, encoding=EncType.totalizer); cl += enc.clauses
    for p in [(0,0,0,0),(1,0,0,0),(0,1,0,0),(0,0,1,0),(0,0,0,1)]: cl.append([x[PI[p]]])
    s = Cadical153(bootstrap_with=cl)
    return s.solve()
for k in (17, 18, 19, 20):
    print(k, complete_cap(k), flush=True)
