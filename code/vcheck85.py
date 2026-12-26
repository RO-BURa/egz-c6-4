# Independent coverage check for L = 85 (separate from patterns85.py /
# stage2.py).  For every configuration in cases/todo/*.json it recomputes the
# stage-1 reduced pattern (points of W with label partition (5) or (1,1)) and,
# if needed, the stage-2 reduction (all points of W), canonicalises them under
# the stabilizer of V4 computed by indep_reduce.py (linear maps), and checks
# that the canonical form is that of a class representative solved UNSAT.
import sys, json, glob
import numpy as np
sys.path.insert(0, '/mnt/project-files/zero-sum-c6-4/code')
import indep_reduce as IR        # computes its own GROUP (perms of 0..80)
BASE = '/mnt/project-files/zero-sum-c6-4/'
LOCAL = BASE
Vnum = sorted(IR.V4)              # W as integers, fixed order
WI = {p: i for i, p in enumerate(Vnum)}
Gw = np.array([[WI[g[p]] for p in Vnum] for g in IR.GROUP])   # action on W indices
Gwinv = np.argsort(Gw, axis=1)
def pnum(p): return IR.num(list(p))
def canon_rows(A):
    # A: (n, 20) int64 codes; canonical = lexicographically largest image
    out = []
    for s in range(0, len(A), 400):
        imgs = A[s:s + 400][:, Gwinv]          # (m, |G|, 20)
        for im in imgs:
            out.append(max(map(tuple, im.tolist())))
    return out
PART = {}
def pc(q):
    q = tuple(q)
    if q not in PART: PART[q] = len(PART) + 1
    return PART[q]
def s1vec(cfg):
    v = np.zeros(20, dtype=np.int64)
    for p, q in cfg:
        n = pnum(p)
        if n in WI and list(q) in ([5], [1, 1]): v[WI[n]] = 2 if list(q) == [5] else 1
    return v
def s2vec(cfg):
    v = np.zeros(20, dtype=np.int64)
    for p, q in cfg:
        n = pnum(p)
        if n in WI: v[WI[n]] = pc(q)
    return v
if __name__ == '__main__':
    P = json.load(open(BASE + 'cases/patterns85.json'))['classes']
    r1 = {}
    for f in glob.glob(BASE + 'cases/pchunks*/*.jsonl'):
        for l in open(f): r = json.loads(l); r1[r['class']] = r['result']
    S2 = json.load(open(BASE + 'cases/stage2/stage2_classes.json'))
    r2 = {}
    for f in glob.glob(BASE + 'cases/stage2/s2_*.jsonl'):
        for l in open(f): r = json.loads(l); r2[r['class']] = r['result']
    # UNSAT stage-1 representatives (stored as 20-vector over the V4 order of v4_orbits4.json)
    V4order = [pnum(p) for p in json.load(open(BASE + 'v4_orbits4.json'))['V4']]
    def from_v4order(rep):
        v = np.zeros(20, dtype=np.int64)
        for j, c in enumerate(rep): v[WI[V4order[j]]] = c
        return v
    U1 = np.array([from_v4order(P[k]['rep']) for k in r1 if r1[k] == 'UNSAT'])
    U1set = set(canon_rows(U1))
    U2rows = []
    for k, c in enumerate(S2):
        if r2.get(k) != 'UNSAT': continue
        cfg = [(p, q) for p, q in c['rep']]
        U2rows.append(s2vec(cfg))
    U2set = set(canon_rows(np.array(U2rows))) if U2rows else set()
    print('UNSAT stage-1 classes', len(U1set), 'UNSAT stage-2 classes', len(U2set), flush=True)
    total = 0; cov1 = 0; cov2 = 0; uncovered = []
    for f in sorted(glob.glob(BASE + 'cases/todo/*.json')):
        cfgs = json.load(open(f))['configs']; key = f.split('/')[-1][:-5]
        A = np.array([s1vec(c) for c in cfgs]); C1 = canon_rows(A)
        rest = [i for i, c in enumerate(C1) if c not in U1set]
        cov1 += len(cfgs) - len(rest)
        if rest:
            B = np.array([s2vec(cfgs[i]) for i in rest]); C2 = canon_rows(B)
            for i, c in zip(rest, C2):
                if c in U2set: cov2 += 1
                else: uncovered.append((key, i))
        total += len(cfgs)
        print(key, len(cfgs), 'covered so far', cov1 + cov2, 'uncovered', len(uncovered), flush=True)
    print('TOTAL', total, 'stage1', cov1, 'stage2', cov2, 'uncovered', len(uncovered), flush=True)
    json.dump(uncovered, open(BASE + 'checks/vcheck85_uncovered.json', 'w'))
