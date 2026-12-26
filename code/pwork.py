# Solve the reduced W-pattern classes (patterns85.json) in resumable chunks.
#   pwork.py WID NW [CH]  -> cases/pchunks/p{K}.jsonl
import sys, os, json, time
sys.path.insert(0, '/mnt/project-files/zero-sum-c6-4/code')
from shapesat import solve_shape
BASE = '/mnt/project-files/zero-sum-c6-4/'
d = json.load(open(BASE + 'v4_orbits4.json')); V4 = [tuple(p) for p in d['V4']]
P = json.load(open(BASE + 'cases/patterns85.json'))['classes']
wid, nw = int(sys.argv[1]), int(sys.argv[2]); ch = int(sys.argv[3]) if len(sys.argv) > 3 else 25
os.makedirs(BASE + 'cases/pchunks', exist_ok=True)
n = (len(P) + ch - 1) // ch
for c in range(n):
    if c % nw != wid: continue
    fn = BASE + f'cases/pchunks/p{c}.jsonl'
    if os.path.exists(fn): continue
    recs = []
    for k in range(c * ch, min(len(P), (c + 1) * ch)):
        rep = P[k]['rep']
        slots = []
        for i, v in enumerate(rep):
            if v == 2: slots.append((V4[i], 5))
            elif v == 1: slots += [(V4[i], 1), (V4[i], 1)]
        t = time.time(); r, x = solve_shape(slots)
        recs.append({'class': k, 'rep': rep, 'length': sum(m for _, m in slots), 'result': r,
                     'sec': round(time.time() - t, 1), 'nmembers': len(P[k]['members'])})
    with open(fn + '.tmp', 'w') as f:
        for r in recs: f.write(json.dumps(r) + '\n')
    os.replace(fn + '.tmp', fn)
    print('chunk', c, 'of', n, flush=True)
print('PWORK DONE', wid, flush=True)
