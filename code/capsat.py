# Given a 16-cap C in AG(4,3), decide whether there is a labeling
# lab: C -> F_2^4 (bijection) and light terms (lam,q), q in Ext(C), with
# multiplicities <= 2 and total >= K, such that the sequence
#   prod_{p in C} (lab(p), p)^5 * prod lights
# over C_2^4 x C_3^4 = C_6^4 has no 6-term zero-sum.
# Lazy clause generation: solve, verify by exact enumeration, add clause.
import sys, itertools
sys.path.insert(0, '/mnt/project-files/zero-sum-c6-4/code')
from ag43 import is_cap, ext
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType

LAB = list(itertools.product(range(2), repeat=4))
LIDX = {l: i for i, l in enumerate(LAB)}

def to_g(lam, q):
    # CRT: element of Z6^4 with mod2 = lam, mod3 = q
    return tuple((3 * a + 4 * b) % 6 for a, b in zip(lam, q))

class Problem:
    def __init__(self, C, K, heavy_mult=5, lmax=2, extra_q=None, symbreak=True):
        self.C = list(C); self.K = K; self.hm = heavy_mult; self.lmax = lmax
        Q = ext(C) if extra_q is None else extra_q
        self.Q = Q
        self.nv = 0
        self.cl = []
        def nv():
            self.nv += 1; return self.nv
        self._nv = nv
        n = len(self.C)
        self.E = [[nv() for _ in range(16)] for _ in range(n)]
        self.B = [[nv() for _ in range(4)] for _ in range(n)]
        for i in range(n):
            self.cl.append([self.E[i][a] for a in range(16)])
            for a in range(16):
                for b in range(a + 1, 16):
                    self.cl.append([-self.E[i][a], -self.E[i][b]])
                for j in range(4):
                    self.cl.append([-self.E[i][a], self.B[i][j] if LAB[a][j] else -self.B[i][j]])
        for a in range(16):
            col = [self.E[i][a] for i in range(n)]
            if n == 16: self.cl.append(col)
            for i in range(n):
                for k in range(i + 1, n):
                    self.cl.append([-col[i], -col[k]])
        if symbreak and n >= 4:
            self.cl.append([self.E[0][LIDX[(0,0,0,0)]]])
            self.cl.append([self.E[1][LIDX[(1,0,0,0)]]])
            self.cl.append([self.E[2][LIDX[(0,1,0,0)]]])
            self.cl.append([self.E[3][LIDX[(1,1,0,0)]], self.E[3][LIDX[(0,0,1,0)]]])
        # lights
        self.lights = [(lam, q) for q in Q for lam in LAB]
        self.U = {}
        for y in self.lights:
            u = [nv() for _ in range(lmax)]
            for k in range(1, lmax):
                self.cl.append([-u[k], u[k - 1]])
            self.U[y] = u
        allu = [u for y in self.lights for u in self.U[y]]
        if allu and K > 0:
            enc = CardEnc.atleast(lits=allu, bound=K, top_id=self.nv, encoding=EncType.seqcounter)
            self.nv = max(self.nv, enc.nv)
            self.cl.extend(enc.clauses)
        self.xmemo = {}
        self.solver = Cadical153(bootstrap_with=self.cl)

    def xorvar(self, O, j):
        """Variable equal to XOR of B[p][j] for p in sorted tuple O."""
        key = (O, j)
        if key in self.xmemo: return self.xmemo[key]
        if len(O) == 1:
            v = self.B[O[0]][j]
        else:
            a = self.xorvar(O[:-1], j); b = self.B[O[-1]][j]
            v = self._nv()
            for c in ([-v, a, b], [-v, -a, -b], [v, -a, b], [v, a, -b]):
                self.solver.add_clause(c)
        self.xmemo[key] = v
        return v

    def forbid(self, hmult, ymult):
        """hmult: dict cap-index->mult; ymult: dict light->mult. Add clause
        forbidding this combination (label condition only via parities)."""
        cl = []
        for y, m in ymult.items():
            cl.append(-self.U[y][m - 1])
        lam = [0, 0, 0, 0]
        for y, m in ymult.items():
            if m % 2:
                for j in range(4): lam[j] ^= y[0][j]
        O = tuple(sorted(i for i, m in hmult.items() if m % 2))
        if not O:
            if any(lam):
                return False  # label condition can never hold
            self.solver.add_clause(cl if cl else [])
            return True
        for j in range(4):
            x = self.xorvar(O, j)
            cl.append(-x if lam[j] else x)   # x != lam_j
        self.solver.add_clause(cl)
        return True

    def solution(self, model):
        ms = set(l for l in model if l > 0)
        lab = {}
        for i in range(len(self.C)):
            for a in range(16):
                if self.E[i][a] in ms: lab[i] = LAB[a]
        lights = {}
        for y in self.lights:
            m = sum(1 for u in self.U[y] if u in ms)
            if m: lights[y] = m
        return lab, lights

def build_seq(C, lab, lights, hm=5):
    seq = {}
    origin = {}
    for i, p in enumerate(C):
        g = to_g(lab[i], p); seq[g] = seq.get(g, 0) + hm; origin[g] = ('h', i)
    for y, m in lights.items():
        g = to_g(*y); seq[g] = seq.get(g, 0) + m; origin[g] = ('l', y)
    return seq, origin

def find_zerosums(seq, limit=200):
    """Enumerate 6-term zero-sum sub-multisets, up to limit."""
    pts = list(seq); out = []
    n = len(pts)
    def rec(i, k, s, cur):
        if len(out) >= limit: return
        if k == 6:
            if s == (0, 0, 0, 0): out.append(dict(cur))
            return
        if i == n: return
        p = pts[i]
        for j in range(0, min(seq[p], 6 - k) + 1):
            if j: cur[p] = j
            rec(i + 1, k + j, tuple((s[t] + j * p[t]) % 6 for t in range(4)), cur)
            if j: del cur[p]
    rec(0, 0, (0, 0, 0, 0), {})
    return out

def solve(C, K, hm=5, verbose=False, maxit=100000, extra_q=None, record=None, lmax=2):
    pr = Problem(C, K, hm, lmax=lmax, extra_q=extra_q)
    it = 0
    while it < maxit:
        it += 1
        if not pr.solver.solve():
            return None, it
        lab, lights = pr.solution(pr.solver.get_model())
        seq, origin = build_seq(pr.C, lab, lights, hm)
        if any(v > 5 for v in seq.values()):
            # a light coincides with a heavy point: forbid that light
            for y in lights:
                g = to_g(*y)
                if origin[g][0] == 'h' or seq[g] > 5:
                    i = [k for k, p in enumerate(pr.C) if p == y[1]]
                    # light y=(lam,q) with q in C would coincide; q in Ext so never
            raise RuntimeError('multiplicity overflow')
        from zs import zerosums_fast
        zs = zerosums_fast(seq, limit=300)
        if not zs:
            return (lab, lights, seq), it
        added = 0
        for z in zs:
            hmult = {}; ymult = {}
            for g, m in z.items():
                o = origin[g]
                if o[0] == 'h': hmult[o[1]] = m
                else: ymult[o[1]] = m
            if pr.forbid(hmult, ymult):
                added += 1
                if record is not None:
                    record.append(([[list(pr.C[i]), m] for i, m in hmult.items()], [[list(y[0]), list(y[1]), m] for y, m in ymult.items()]))
        if verbose and it % 20 == 0:
            print('it', it, 'zs', len(zs), file=sys.stderr)
    return 'timeout', it
