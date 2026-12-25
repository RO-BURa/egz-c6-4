# Re-run the 9 orbit cases at K=5 and save every lazily generated zero-sum
# (the justification of each clause) for independent checking.
import sys, json, time
sys.path.insert(0, '/mnt/project-files/zero-sum-c6-4/code')
from capsat import solve
d = json.load(open('/mnt/project-files/zero-sum-c6-4/v4_orbits4.json'))
V4 = [tuple(p) for p in d['V4']]
i = int(sys.argv[1]); K = int(sys.argv[2])
R = d['reps'][i]; C = [V4[j] for j in range(20) if j not in R]
rec = []; t = time.time()
r, it = solve(C, K, record=rec)
out = {'orbit': i, 'R': R, 'C': [list(p) for p in C], 'K': K, 'result': 'UNSAT' if r is None else 'SAT',
       'iterations': it, 'zerosums': rec}
json.dump(out, open(f'/mnt/project-files/zero-sum-c6-4/certs/orbit{i}_K{K}.json', 'w'))
print(i, out['result'], it, len(rec), f'{time.time()-t:.0f}s', flush=True)
