# Independent SAT re-check (shapecheck.py: separate enumeration, Glucose) of
# every UNSAT class representative of stage 1 and stage 2 for L = 85.
#   recheck85.py WID NW  -> OUT/r{K}.jsonl
import sys, os, json, glob, time
sys.path.insert(0, '/mnt/project-files/zero-sum-c6-4/code')
from shapecheck import check
BASE = '/mnt/project-files/zero-sum-c6-4/'
OUT = BASE + 'checks/recheck85/'
V4 = [tuple(p) for p in json.load(open(BASE + 'v4_orbits4.json'))['V4']]
P = json.load(open(BASE + 'cases/patterns85.json'))['classes']
r1 = {}
for f in glob.glob(BASE + 'cases/pchunks*/*.jsonl'):
    for l in open(f): r = json.loads(l); r1[r['class']] = r['result']
S2 = json.load(open(BASE + 'cases/stage2/stage2_classes.json'))
r2 = {}
for f in glob.glob(BASE + 'cases/stage2/s2_*.jsonl'):
    for l in open(f): r = json.loads(l); r2[r['class']] = r['result']
jobs = []
for k in sorted(r1):
    if r1[k] == 'UNSAT':
        slots = []
        for i, v in enumerate(P[k]['rep']):
            if v == 2: slots.append((V4[i], 5))
            elif v == 1: slots += [(V4[i], 1), (V4[i], 1)]
        jobs.append(('s1', k, slots))
for k in sorted(r2):
    if r2[k] == 'UNSAT':
        jobs.append(('s2', k, [(tuple(p), m) for p, q in S2[k]['rep'] for m in q]))
if __name__ == '__main__':
    wid, nw = int(sys.argv[1]), int(sys.argv[2]); ch = 40
    os.makedirs(OUT, exist_ok=True)
    n = (len(jobs) + ch - 1) // ch
    for c in range(n):
        if c % nw != wid: continue
        fn = OUT + f'r{c}.jsonl'
        if os.path.exists(fn): continue
        recs = []
        for st, k, slots in jobs[c * ch:(c + 1) * ch]:
            t = time.time(); res = check(slots)
            recs.append({'stage': st, 'class': k, 'result': res, 'sec': round(time.time() - t, 1)})
            if res != 'UNSAT': print('!!! MISMATCH', st, k, res, flush=True)
        with open(fn + '.tmp', 'w') as f:
            for r in recs: f.write(json.dumps(r) + '\n')
        os.replace(fn + '.tmp', fn)
        print('chunk', c, 'of', n, flush=True)
    print('RECHECK DONE', wid, flush=True)
