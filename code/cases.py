# Enumerate all "shapes" for a given remainder type and run shapesat on each.
# Usage: python3 cases.py TYPE   where TYPE in L87, L86a, L86b, L85a, L85b, L85c, L88
# Writes results to /mnt/project-files/zero-sum-c6-4/cases/TYPE.jsonl
import sys, itertools, json, time
import numpy as np
from collections import Counter
sys.path.insert(0, '/mnt/project-files/zero-sum-c6-4/code')
from compat import compatible, TRIPLES
from shapesat import solve_shape, to_seq
from zs import count6

BASE = '/mnt/project-files/zero-sum-c6-4/'
d = json.load(open(BASE + 'v4_orbits4.json'))
V4 = [tuple(p) for p in d['V4']]; W = set(V4)
Gp = json.load(open(BASE + 'v4_stab.json'))
PL = {tuple(map(int, k.split(','))): v for k, v in json.load(open(BASE + 'partlam.json')).items()}
MINL = [0, 0, 0, 1, 1, 1, 2, 4, 8, 15]

def inv3(M):
    A = np.concatenate([M % 3, np.eye(4, dtype=int)], axis=1)
    for c in range(4):
        r = next((r for r in range(c, 4) if A[r, c] % 3), None)
        if r is None: return None
        A[[c, r]] = A[[r, c]]; A[c] = (A[c] * (1 if A[c, c] == 1 else 2)) % 3
        for r2 in range(4):
            if r2 != c and A[r2, c]: A[r2] = (A[r2] - A[r2, c] * A[c]) % 3
    return A[:, 4:]
VA = np.array(V4)
fr = next(c for c in itertools.combinations(range(20), 5)
          if inv3(np.array([VA[c[i]] - VA[c[0]] for i in range(1, 5)]).T) is not None)
Fi = inv3(np.array([VA[fr[i]] - VA[fr[0]] for i in range(1, 5)]).T)
AFF = []
for g in Gp:
    N = np.array([VA[g[fr[i]]] - VA[g[fr[0]]] for i in range(1, 5)]).T
    A = (N @ Fi) % 3; t = (VA[g[fr[0]]] - A @ VA[fr[0]]) % 3
    AFF.append((A, t))
def amap(f, p):
    A, t = f
    return tuple(int(x) for x in (A @ np.array(p) + t) % 3)
# sanity: AFF reproduces the permutations
for f, g in zip(AFF[:50], Gp[:50]):
    assert all(amap(f, V4[i]) == V4[g[i]] for i in range(20))

def remainder_types(typ):
    """yield (name, R Counter, nu)"""
    def reps(k, ordered):
        seen = set(); out = []
        it = itertools.permutations(range(20), k) if ordered else itertools.combinations(range(20), k)
        for c in it:
            key = min((tuple(g[i] for i in c) if ordered else tuple(sorted(g[i] for i in c))) for g in Gp)
            if key not in seen: seen.add(key); out.append(key)
        return out
    full = Counter({w: 2 for w in V4})
    if typ == 'L88':
        yield 'R=2W', full, 16
    elif typ == 'L87':
        for (a,) in reps(1, False):
            R = Counter(full); R[V4[a]] = 1; yield f'R=2W-w{a}', R, 16
    elif typ == 'L86a':
        for (a,) in reps(1, False):
            R = Counter(full); del R[V4[a]]; yield f'R=2(W-w{a})', R, 16
    elif typ == 'L86b':
        for (a, b) in reps(2, False):
            R = Counter(full); R[V4[a]] = 1; R[V4[b]] = 1; yield f'R=2W-w{a}-w{b}', R, 16
    elif typ == 'L85a':
        for (a, b) in reps(2, True):
            R = Counter(full); del R[V4[a]]; R[V4[b]] = 1; yield f'R=2(W-w{a})-w{b}', R, 16
    elif typ == 'L85b':
        for (a, b, c) in reps(3, False):
            R = Counter(full)
            for x in (a, b, c): R[V4[x]] = 1
            yield f'R=2W-w{a}-w{b}-w{c}', R, 16
    elif typ == 'L85c':
        yield 'R=2W (nu=15)', full, 15

def stab_of(R):
    key = sorted(R.items())
    return [f for f in AFF if sorted((amap(f, p), m) for p, m in R.items()) == key]

def shapes(R, nu, comp):
    """All b-multiplicity vectors B = R + sum j_T T (sum j_T = nu) with
    sum_v MINL[c_v] <= 16 and c_v <= 9."""
    pts = sorted(set(p for T in comp for p in T) | set(R))
    tri = [Counter(T) for T in comp]
    out = []
    def budget(c):
        return sum(MINL[x] if x <= 9 else 99 for x in c.values())
    def rec(i, left, c):
        if budget(c) > 16: return   # budget only grows when adding
        if left == 0:
            out.append(+c); return
        if i == len(tri): return
        for j in range(left, -1, -1):
            c2 = Counter(c)
            for p, m in tri[i].items(): c2[p] += j * m
            if any(v > 9 for v in c2.values()): continue
            rec(i + 1, left - j, c2)
    rec(0, nu, Counter(R))
    return out

def partitions(n, maxpart=5):
    if n == 0: yield (); return
    def rec(n, mx):
        if n == 0: yield (); return
        for k in range(min(n, mx), 0, -1):
            for rest in rec(n - k, k): yield (k,) + rest
    yield from rec(n, maxpart)

def configs(c, R=None, tst_used=(), nu=16):
    """All assignments point -> partition with valid partitions, sum PL <= 16,
    and the rigidity condition PL(partition) <= k_v at every point v that lies
    on no T*-triple used by the shape (k_v = number of {v,v,v} triples).
    For points with c_v <= 3 the all-ones partition covers every multiset and
    has the least PL, so it is the only option used there."""
    pts = sorted(c)
    onT = set(p for T in tst_used for p in T)
    opts = []
    for p in pts:
        if R is not None and nu == 16 and R.get(p, 0) >= 1 and c[p] > R.get(p, 0):
            # Lemma A: every element at p has the label of the remainder element(s)
            o = [((c[p],), PL[(c[p],)])] if (c[p],) in PL else []
        elif c[p] <= 3: o = [((1,) * c[p], PL[(1,) * c[p]])]
        else: o = [(q, PL[q]) for q in partitions(c[p]) if q in PL]
        if R is not None and p not in onT:
            base = R.get(p, 0); kv = (c[p] - base) // 3
            assert (c[p] - base) % 3 == 0
            o = [(q, l) for q, l in o if l <= kv + (16 - nu) or c[p] <= 2]
        o.sort(key=lambda x: x[1]); opts.append(o)
        if not o: return []
    out = []
    mins = [o[0][1] for o in opts]
    suffix = [0] * (len(pts) + 1)
    for i in range(len(pts) - 1, -1, -1): suffix[i] = suffix[i + 1] + mins[i]
    def rec(i, used, cur):
        if used + suffix[i] > 16: return
        if i == len(pts): out.append(tuple(cur)); return
        for q, l in opts[i]:
            if used + l + suffix[i + 1] > 16: break
            rec(i + 1, used + l, cur + [(pts[i], q)])
    rec(0, 0, [])
    return out

P3L = [tuple(v) for v in itertools.product(range(3), repeat=4)]
P3I = {p: i for i, p in enumerate(P3L)}
def perm_of(f):
    return np.array([P3I[amap(f, p)] for p in P3L])
PCODE = {}
def pcode(q):
    if q not in PCODE: PCODE[q] = len(PCODE) + 1
    return PCODE[q]
def canon_vec(vec, perms):
    # images: img[f][perm[f][i]] = vec[i]  ->  img[f] = vec[invperm[f]]
    imgs = vec[perms]            # perms holds inverse permutations
    rows = [r.tobytes() for r in imgs]
    k = min(range(len(rows)), key=lambda i: rows[i])
    return rows[k], imgs[k]
def stab_perms(vec, perms):
    imgs = vec[perms]
    return perms[np.all(imgs == vec, axis=1)]

if __name__ == '__main__':
    typ = sys.argv[1]
    only = int(sys.argv[2]) if len(sys.argv) > 2 else None
    part = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    nparts = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    suffix = '' if only is None else f'_r{only}_p{part}of{nparts}'
    outf = open(BASE + f'cases/{typ}{suffix}.jsonl', 'w')
    tot = Counter()
    for ridx, (name, R, nu) in enumerate(remainder_types(typ)):
        if only is not None and ridx != only: continue
        comp = [T for T in TRIPLES if compatible(T, R)]
        H = stab_of(R)
        _outs = [p for T in comp if len(set(T)) > 1 for p in T if p not in W]
        assert len(_outs) == len(set(_outs))
        Hinv = np.array([np.argsort(perm_of(f)) for f in H])
        shp = shapes(R, nu, comp)
        useen = {}
        for c in shp:
            vec = np.zeros(81, dtype=np.int64)
            for p, m in c.items(): vec[P3I[p]] = m
            key, cv = canon_vec(vec, Hinv)
            if key not in useen: useen[key] = cv
        todo = []
        for key, cv in useen.items():
            Hc = stab_perms(cv, Hinv)
            c = Counter({P3L[i]: int(cv[i]) for i in range(81) if cv[i]})
            seen = set()
            tsu = []
            for T in comp:
                if len(set(T)) == 1: continue
                zs_ = [p for p in T if p not in W]
                assert len(zs_) == 1 and R.get(zs_[0], 0) == 0
                if c.get(zs_[0], 0) > 0: tsu.append(T)
            for cfg in configs(c, R, tsu, nu):
                vec = np.zeros(81, dtype=np.int64)
                for p, q in cfg: vec[P3I[p]] = pcode(q)
                k2, _ = canon_vec(vec, Hc)
                if k2 not in seen: seen.add(k2); todo.append(cfg)
        print(f'{typ} {name}: compatible={len(comp)} |H|={len(H)} shapes={len(shp)} (up to H: {len(useen)}) configs={len(todo)}', flush=True)
        for ci, cfg in enumerate(todo):
            if ci % nparts != part: continue
            slots = []
            for p, q in cfg:
                for m in q: slots.append((p, m))
            t = time.time(); r, x = solve_shape(slots)
            rec = {'type': typ, 'R': name, 'nu': nu, 'cfg': [[list(p), list(q)] for p, q in cfg],
                   'length': sum(m for _, m in slots), 'result': r, 'sec': round(time.time() - t, 1)}
            if r == 'SAT':
                seq = to_seq(slots, x); rec['check'] = count6(seq)
                rec['seq'] = [[list(g), m] for g, m in seq.items()]
                print('!!! SAT', rec, flush=True)
            tot[r] += 1
            outf.write(json.dumps(rec) + '\n'); outf.flush()
        print(f'{typ} {name}: done {dict(tot)}', flush=True)
    print('TOTAL', typ, dict(tot))
