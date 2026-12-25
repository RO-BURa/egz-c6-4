# For each orbit representative R (4-subset of V4), C = V4 \ R; find max
# light total K with 16 heavy points of multiplicity 5 on C.
import sys, json, time
sys.path.insert(0, '/mnt/project-files/zero-sum-c6-4/code')
from capsat import solve
from zs import count6
d = json.load(open('/mnt/project-files/zero-sum-c6-4/v4_orbits4.json'))
V4 = [tuple(p) for p in d['V4']]
i = int(sys.argv[1]); K0 = int(sys.argv[2]) if len(sys.argv) > 2 else 5
R = d['reps'][i]
C = [V4[j] for j in range(20) if j not in R]
K = K0
while True:
    t = time.time(); r, it = solve(C, K)
    if r is None:
        print(f'orbit {i} R={R}: K={K} UNSAT it={it} {time.time()-t:.0f}s', flush=True); break
    lab, lights, seq = r
    print(f'orbit {i} R={R}: K={K} SAT it={it} len={sum(seq.values())} check={count6(seq)} lights={lights}', flush=True)
    K += 1
