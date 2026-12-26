# Reduced W-patterns of the L = 85 configurations: keep only the points of W
# whose label partition is (5) (heavy) or (1,1) (light pair) and drop every
# other term.  The reduced slots form a sub-multiset of the configuration, so
# if the reduced pattern has no zero-sum-free labelling, neither has the
# configuration.  Patterns are reduced up to Stab(V4).
#   patterns85.py classes   -> cases/patterns85.json (classes + config map)
import sys, json, glob
import numpy as np
BASE = '/mnt/project-files/zero-sum-c6-4/'
d = json.load(open(BASE + 'v4_orbits4.json')); V4 = [tuple(p) for p in d['V4']]; VI = {p: i for i, p in enumerate(V4)}
G = np.array(json.load(open(BASE + 'v4_stab.json')))   # G[g][i] = image index of V4[i]
Ginv = np.argsort(G, axis=1)
def reduce(cfg):
    v = np.zeros(20, dtype=np.int8)
    for p, q in cfg:
        p = tuple(p)
        if p in VI:
            if q == [5]: v[VI[p]] = 2
            elif q == [1, 1]: v[VI[p]] = 1
    return v
if __name__ == '__main__':
    raw = {}; cmap = []
    for f in sorted(glob.glob(BASE + 'cases/todo/*.json')):
        dd = json.load(open(f)); key = f.split('/')[-1][:-5]
        for i, cfg in enumerate(dd['configs']):
            b = reduce(cfg).tobytes()
            raw.setdefault(b, []).append((key, i))
    print('raw patterns', len(raw), flush=True)
    canon = {}
    keys = list(raw)
    arr = np.frombuffer(b''.join(keys), dtype=np.int8).reshape(len(keys), 20)
    for s in range(0, len(keys), 2000):
        A = arr[s:s + 2000]
        imgs = A[:, Ginv]               # (n, |G|, 20): image vector under g
        # lexicographic max as canonical: encode base-3 as int64
        w = (3 ** np.arange(19, -1, -1)).astype(np.int64)
        codes = (imgs.astype(np.int64) * w).sum(axis=2)
        best = codes.max(axis=1)
        for k, c in zip(keys[s:s + 2000], best): canon.setdefault(int(c), []).append(k)
    print('classes', len(canon), flush=True)
    out = {'classes': []}
    for c, ks in canon.items():
        rep = np.frombuffer(ks[0], dtype=np.int8)
        members = [m for k in ks for m in raw[k]]
        out['classes'].append({'code': c, 'rep': rep.tolist(), 'members': members})
    json.dump(out, open(BASE + 'cases/patterns85.json', 'w'))
