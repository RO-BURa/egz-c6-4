# Stage 2 for L = 85: for configurations whose stage-1 reduced pattern
# (heavy (5) and pair (1,1) points of W only) was satisfiable, keep the whole
# content of every point of W and drop only the points outside W.  The kept
# slots are a sub-multiset of the configuration, so UNSAT for the reduced
# configuration gives UNSAT for the configuration.  Reduced configurations are
# grouped up to Stab(V4).
#   stage2.py classes DIR...  -> OUT/stage2_classes.json
#   stage2.py work WID NW     -> OUT/s2_{K}.jsonl
import sys, os, json, time, glob
import numpy as np
sys.path.insert(0, '/mnt/project-files/zero-sum-c6-4/code')
BASE = '/mnt/project-files/zero-sum-c6-4/'
OUT = os.environ.get('OUTDIR', BASE + 'cases/stage2/')
d = json.load(open(BASE + 'v4_orbits4.json')); V4 = [tuple(p) for p in d['V4']]; VI = {p: i for i, p in enumerate(V4)}
G = np.array(json.load(open(BASE + 'v4_stab.json'))); Ginv = np.argsort(G, axis=1)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1] == 'classes':
        P = json.load(open(BASE + 'cases/patterns85.json'))['classes']
        res = {}
        for dr in sys.argv[2:]:
            for f in glob.glob(dr + '/*.jsonl'):
                for l in open(f): r = json.loads(l); res[r['class']] = r['result']
        undecided = [k for k in range(len(P)) if k not in res]
        members = [m for k in range(len(P)) if res.get(k) == 'SAT' for m in P[k]['members']]
        print('stage-1 undecided', len(undecided), 'configs to reduce', len(members), flush=True)
        cache = {}; allparts = set()
        for key, i in members:
            if key not in cache: cache[key] = json.load(open(BASE + f'cases/todo/{key}.json'))['configs']
            for p, q in cache[key][i]: allparts.add(tuple(q))
        PART = {q: n + 1 for n, q in enumerate(sorted(allparts))}
        inv = {v: k for k, v in PART.items()}
        raw = {}
        for key, i in members:
            v = np.zeros(20, dtype=np.int64)
            for p, q in cache[key][i]:
                if tuple(p) in VI: v[VI[tuple(p)]] = PART[tuple(q)]
            raw.setdefault(v.tobytes(), []).append([key, i])
        keys = list(raw); arr = np.frombuffer(b''.join(keys), dtype=np.int64).reshape(len(keys), 20)
        classes = {}
        for s in range(0, len(keys), 500):
            imgs = arr[s:s + 500][:, Ginv]
            for k, im in zip(keys[s:s + 500], imgs):
                best = max(tuple(r) for r in im.tolist())
                classes.setdefault(best, []).append(k)
        out = []
        for best, ks in classes.items():
            rep = np.frombuffer(ks[0], dtype=np.int64).tolist()
            out.append({'rep': [[list(V4[j]), list(inv[c])] for j, c in enumerate(rep) if c],
                        'members': [m for k in ks for m in raw[k]]})
        json.dump(out, open(OUT + 'stage2_classes.json', 'w'))
        print('raw', len(keys), 'classes', len(out), flush=True)
    else:
        from shapesat import solve_shape
        wid, nw = int(sys.argv[2]), int(sys.argv[3]); ch = 20
        C = json.load(open(OUT + 'stage2_classes.json'))
        n = (len(C) + ch - 1) // ch
        for c in range(n):
            if c % nw != wid: continue
            fn = OUT + f's2_{c}.jsonl'
            if os.path.exists(fn): continue
            recs = []
            for k in range(c * ch, min(len(C), (c + 1) * ch)):
                slots = [(tuple(p), m) for p, q in C[k]['rep'] for m in q]
                t = time.time(); r, x = solve_shape(slots)
                recs.append({'class': k, 'length': sum(m for _, m in slots), 'result': r,
                             'sec': round(time.time() - t, 1), 'nmembers': len(C[k]['members'])})
            with open(fn + '.tmp', 'w') as f:
                for r in recs: f.write(json.dumps(r) + '\n')
            os.replace(fn + '.tmp', fn)
            print('chunk', c, 'of', n, flush=True)
        print('S2 DONE', wid, flush=True)
