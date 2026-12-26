# Independent enumeration of the L = 85, nu = 15 configurations (remainder 2W)
# and comparison with cases/L85c.jsonl.  Same rules as indep_reduce.configs_for,
# plus one pruning step that changes nothing in the result: a branch stops when
# the triples still to place exceed what the remaining points can take.
import sys, json, re, time
sys.path.insert(0, '/mnt/project-files/zero-sum-c6-4/code')
import indep_reduce as IR
from collections import Counter
BASE = '/mnt/project-files/zero-sum-c6-4/'
def configs_for_pruned(R, nu):
    comp = [T for T in IR.ALLTRIPLES if IR.compatible(T, R)]
    www = [T for T in comp if T[0] == T[1] == T[2]]
    ext = [T for T in comp if not (T[0] == T[1] == T[2])]
    assert not ext, 'this script handles remainders without extra triples only'
    base = Counter(R); onT = set()
    wpts = set(T[0] for T in www)
    allp = sorted(set(base) | wpts)
    def opts(p, k):
        c = base[p] + 3 * k
        if c > 9: return []
        if c == 0: return [()]
        Rv = R[p]
        if nu == 16 and Rv >= 1 and c > Rv:
            return [(c,)] if (c,) in IR.PLmin else []
        if c <= 3: qs = [(1,) * c]
        else: qs = [q for q in IR.partitions(c) if q in IR.PLmin]
        if p not in onT and c > 2:
            qs = [q for q in qs if IR.PLmin[q] <= k + 16 - nu]
        return qs
    O = [[(k, q) for k in range(0, (nu if p in wpts else 0) + 1) for q in opts(p, k)] for p in allp]
    maxk = [max(k for k, q in o) if o else 0 for o in O]
    suf = [0] * (len(allp) + 1)
    for i in range(len(allp) - 1, -1, -1): suf[i] = suf[i + 1] + maxk[i]
    res = []
    def rec(i, left, budget, cur):
        if left > suf[i]: return
        if i == len(allp):
            if left == 0: res.append(tuple(cur))
            return
        for k, q in O[i]:
            if k > left: continue
            b = budget + (IR.PLmin[q] if q else 0)
            if b > 16: continue
            rec(i + 1, left - k, b, cur + ([(allp[i], q)] if q else []))
    rec(0, nu, 0, [])
    return res
R = Counter({w: 2 for w in IR.V4})
t = time.time(); cs = configs_for_pruned(R, 15)
print('nu=15 raw', len(cs), round(time.time() - t, 1), 's', flush=True)
ind15 = set()
for i, c in enumerate(cs):
    ind15.add(IR.jointkey(R, c))
    if i % 50000 == 0: print(i, len(ind15), flush=True)
m15 = set()
for l in open(BASE + 'cases/L85c.jsonl'):
    r = json.loads(l); assert r['R'] == 'R=2W (nu=15)'
    m15.add(IR.jointkey(R, [(IR.num(list(p)), tuple(q)) for p, q in r['cfg']]))
print('nu=15: main', len(m15), 'indep', len(ind15), 'indep not in main', len(ind15 - m15), 'main not in indep', len(m15 - ind15), flush=True)
