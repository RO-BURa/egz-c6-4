# Independent second implementation of the reduction step (written separately
# from compat.py / cases.py / v4stab.py / partlam.py).  For a length L it
# enumerates all (remainder, configuration) pairs up to the stabilizer of V4,
# using the same mathematics (packing remainder types, compatible triples,
# Lambda budget, Lemma A, Lemma B), and checks that every resulting orbit occurs
# among the configurations that cases.py solved (coverage), and reports counts.
# Usage: indep_reduce.py L  (L in 88, 87, 86, 85)  [files of solved configs...]
import sys, itertools, json
from collections import Counter
import numpy as np

# ---- AG(4,3) as integers 0..80 -------------------------------------------
def dig(x): return [(x // 3 ** i) % 3 for i in range(4)]
def num(d): return sum((d[i] % 3) * 3 ** i for i in range(4))
ADD = np.array([[num([a + b for a, b in zip(dig(x), dig(y))]) for y in range(81)] for x in range(81)])
NEG = np.array([num([-a for a in dig(x)]) for x in range(81)])
def third(x, y): return int(NEG[ADD[x, y]])

V4 = []
for i in range(3):
    for s in (1, 2):
        for t in (1, 2):
            d = [0, 0, 0, 0]; d[i] = s; d[3] = t; V4.append(num(d))
for s in itertools.product((1, 2), repeat=3): V4.append(num(list(s) + [0]))
V4set = set(V4)
assert len(V4set) == 20

# ---- stabilizer: linear maps (V4 has barycentre 0) ------------------------
def apply(M, x):
    d = dig(x)
    return num([sum(M[r][c] * d[c] for c in range(4)) for r in range(4)])
def solve_basis():
    # pick 4 linearly independent points of V4
    for B in itertools.combinations(V4, 4):
        M = np.array([dig(b) for b in B]).T % 3
        if round(np.linalg.det(M)) % 3: return B
B = solve_basis()
Bm = np.array([dig(b) for b in B]).T
# inverse mod 3 by brute force adjugate: det in {1,2}
det = int(round(np.linalg.det(Bm))) % 3
adj = np.round(np.linalg.inv(Bm) * np.linalg.det(Bm)).astype(int)
Binv = (adj * (1 if det == 1 else 2)) % 3
assert ((Bm @ Binv) % 3 == np.eye(4, dtype=int)).all()
GROUP = []
for img in itertools.permutations(V4, 4):
    Im = np.array([dig(b) for b in img]).T
    M = (Im @ Binv) % 3
    if int(round(np.linalg.det(M))) % 3 == 0: continue
    perm = [apply(M.tolist(), x) for x in range(81)]
    if all(perm[v] in V4set for v in V4): GROUP.append(perm)
GROUP = np.array(GROUP)
print('stabilizer order (linear):', len(GROUP), flush=True)

# ---- zero-triple-free test and compatible triples --------------------------
def ztfree(cnt):
    pts = [p for p, m in cnt.items() if m > 0]
    if any(m >= 3 for m in cnt.values()): return False
    s = set(pts)
    for a, b in itertools.combinations(pts, 2):
        if third(a, b) in s: return False
    return True
def zero_triples_of(cnt):
    pts = sorted(p for p, m in cnt.items() if m > 0); out = []
    for a, b, c in itertools.combinations_with_replacement(pts, 3):
        if third(a, b) != c: continue
        need = Counter([a, b, c])
        if all(cnt[p] >= m for p, m in need.items()): out.append((a, b, c))
    return out
ALLTRIPLES = sorted(set(tuple(sorted((a, b, third(a, b)))) for a in range(81) for b in range(81)))
def compatible(T, R):
    M = Counter(R); M.update(T)
    for U in zero_triples_of(M):
        M2 = Counter(M); M2.subtract(Counter(U))
        if not ztfree(+M2): return False
    return True

# ---- Lambda tables (own enumeration: injective labels for the parts) ------
def xor3sums(labs):
    out = set()
    for c in itertools.combinations(range(len(labs)), 3): out.add(labs[c[0]] ^ labs[c[1]] ^ labs[c[2]])
    return out
def has_zero6(labs):
    for c in itertools.combinations(range(len(labs)), 6):
        x = 0
        for i in c: x ^= labs[i]
        if x == 0: return True
    return False
PLmin = {}
def partitions(n, mx=5):
    if n == 0: yield (); return
    for k in range(min(n, mx), 0, -1):
        for r in partitions(n - k, k): yield (k,) + r
for c in range(1, 10):
    for q in partitions(c):
        best = None
        # distinct labels for the parts; label 0 is used (translation);
        # every assignment of the multiplicities to the chosen labels
        perms = set(itertools.permutations(q))
        def gen():
            for rest in itertools.combinations(range(1, 16), len(q) - 1):
                ls = (0,) + rest
                for qq in perms: yield ls, qq
        for ls, qq in gen():
            labs = [l for l, m in zip(ls, qq) for _ in range(m)]
            if has_zero6(labs): continue
            L = len(xor3sums(labs))
            if best is None or L < best: best = L
            if best == 1: break
        if best is not None: PLmin[q] = best
MINC = [min([v for q, v in PLmin.items() if sum(q) == c], default=99) for c in range(10)]
MINC[0] = 0
print('min |Lambda| by size:', MINC, flush=True)

# ---- remainder types --------------------------------------------------------
def rtypes(L):
    W2 = Counter({w: 2 for w in V4})
    if L == 88: yield Counter(W2), 16
    if L == 87:
        for a in V4:
            R = Counter(W2); R[a] = 1; yield R, 16
    if L == 86:
        for a in V4:
            R = Counter(W2); del R[a]; yield R, 16
        for a, b in itertools.combinations(V4, 2):
            R = Counter(W2); R[a] = 1; R[b] = 1; yield R, 16
    if L == 85:
        for a in V4:
            for b in V4:
                if a != b:
                    R = Counter(W2); del R[a]; R[b] = 1; yield R, 16
        for a, b, c in itertools.combinations(V4, 3):
            R = Counter(W2); R[a] = 1; R[b] = 1; R[c] = 1; yield R, 16
        yield Counter(W2), 15

def rkey(R):
    v = np.zeros(81, dtype=np.int64)
    for p, m in R.items(): v[p] = m
    imgs = np.zeros((len(GROUP), 81), dtype=np.int64)
    imgs[np.arange(len(GROUP))[:, None], GROUP] = v[None, :]
    return min(r.tobytes() for r in imgs)

PCODES = {}
def pcode(q):
    if q not in PCODES: PCODES[q] = len(PCODES) + 1
    return PCODES[q]
def jointkey(R, cfg):
    # canonical form of (R, cfg) under GROUP: vector entries = 100*R_v + code(partition)
    v = np.zeros(81, dtype=np.int64)
    for p, m in R.items(): v[p] += 100 * m
    for p, q in cfg: v[p] += pcode(tuple(q))
    imgs = np.zeros((len(GROUP), 81), dtype=np.int64)
    imgs[np.arange(len(GROUP))[:, None], GROUP] = v[None, :]
    return min(r.tobytes() for r in imgs)

def configs_for(R, nu):
    comp = [T for T in ALLTRIPLES if compatible(T, R)]
    www = [T for T in comp if T[0] == T[1] == T[2]]
    ext = [T for T in comp if not (T[0] == T[1] == T[2])]
    for T in ext:
        outs = [p for p in T if p not in V4set]
        assert len(outs) == 1 and R[outs[0]] == 0
    assert all(T[0] in V4set for T in www)
    res = []
    # enumerate usage of extra triples, then www counts per point
    for js in itertools.product(range(0, nu + 1), repeat=len(ext)):
        if sum(js) > nu: continue
        base = Counter(R)
        for T, j in zip(ext, js):
            for p in T: base[p] += j
        onT = set(p for T, j in zip(ext, js) if j for p in T)
        left = nu - sum(js)
        pts = sorted(set(base) | set(T[0] for T in www))
        wpts = [T[0] for T in www]
        # per point allowed (k, partition) list
        def opts(p, k):
            c = base[p] + 3 * k
            if c > 9: return []
            if c == 0: return [()]
            Rv = R[p]
            if nu == 16 and Rv >= 1 and c > Rv:
                return [(c,)] if (c,) in PLmin else []
            if c <= 3: qs = [(1,) * c]
            else: qs = [q for q in partitions(c) if q in PLmin]
            if p not in onT and c > 2:
                qs = [q for q in qs if PLmin[q] <= k + 16 - nu]
            return qs
        allp = sorted(set(pts))
        def rec(i, left, budget, cur):
            if i == len(allp):
                if left == 0: res.append(tuple(cur))
                return
            p = allp[i]
            kmax = left if p in wpts else 0
            for k in range(0, kmax + 1):
                for q in opts(p, k):
                    b = budget + (PLmin[q] if q else 0)
                    if b > 16: continue
                    rec(i + 1, left - k, b, cur + ([(p, q)] if q else []))
        rec(0, left, 0, [])
    return res

if __name__ == '__main__':
    L = int(sys.argv[1]); files = sys.argv[2:]
    keys = set(); nconf = 0; seenR = set()
    for R, nu in rtypes(L):
        k = rkey(R)
        if k in seenR: continue
        seenR.add(k)
        cs = configs_for(R, nu)
        nconf += len(cs)
        for cfg in cs: keys.add(jointkey(R, cfg))
        print(f'L={L} remainder orbit {len(seenR)}: configs (raw) {len(cs)}, orbits so far {len(keys)}', flush=True)
    print(f'L={L}: remainder orbits {len(seenR)}, configuration orbits {len(keys)}', flush=True)
    # coverage check against solved configurations
    solved = set()
    for f in files:
        for line in open(f):
            r = json.loads(line)
            if not r['result'].startswith('UNSAT'): print('NON-UNSAT record', f); continue
            # rebuild R from the record's remainder name is fragile; instead use
            # the cfg plus R recomputed by trying all remainder orbits of this L
            solved.add(json.dumps(r['cfg']))
    if files:
        from_cases = []
        for f in files:
            for line in open(f): from_cases.append(json.loads(line))
        sk = set()
        for r in from_cases:
            cfg = [(num(p[::1]) if False else None, None) for p in []]
        # map records: points are given as coordinate lists (a0..a3)
        def pnum(p): return num(list(p))
        Rcache = {}
        for r in from_cases:
            name = r['R']
            if name not in Rcache:
                # parse "R=2W-w{a}-w{b}", "R=2(W-w{a})", "R=2(W-w{a})-w{b}", "R=2W", "R=2W (nu=15)"
                import re
                R = Counter({w: 2 for w in V4})
                m = re.match(r'R=2\(W-w(\d+)\)(?:-w(\d+))?', name)
                Vc = [num(list(p)) for p in json.load(open('/mnt/project-files/zero-sum-c6-4/v4_orbits4.json'))['V4']]
                if m:
                    del R[Vc[int(m.group(1))]]
                    if m.group(2): R[Vc[int(m.group(2))]] = 1
                else:
                    for x in re.findall(r'-w(\d+)', name): R[Vc[int(x)]] = 1
                Rcache[name] = R
            cfg = [(pnum(p), tuple(q)) for p, q in r['cfg']]
            sk.add(jointkey(Rcache[name], cfg))
        missing = keys - sk
        print(f'solved configuration orbits: {len(sk)}; independent orbits not covered: {len(missing)}', flush=True)
