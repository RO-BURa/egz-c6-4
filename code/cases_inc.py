# Same enumeration as cases.py, but configurations are grouped by their
# heavy skeleton (slots of multiplicity 5) and solved incrementally: one
# solver per skeleton holds the union of the light slots (multiplicity <= 2)
# (all slots of multiplicity <= 4) of the group, each guarded by a selector; every configuration is a solve
# under assumptions.  Clauses are exactly those of shapesat (a usage clause
# carries -sel for each light slot it uses), so the answers are the same.
# Usage: cases_inc.py TYPE [REPINDEX]
import sys, json, time, itertools
from collections import Counter, defaultdict
import numpy as np
sys.path.insert(0, '/mnt/project-files/zero-sum-c6-4/code')
from cases import *
from pysat.solvers import Cadical153
from zs import count6

LAB = list(itertools.product(range(2), repeat=4))
LI = {l: i for i, l in enumerate(LAB)}

def enumerate_todo(R, nu, comp):
    H = stab_of(R)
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
        tsu = []
        for T in comp:
            if len(set(T)) == 1: continue
            zs_ = [p for p in T if p not in W]
            assert len(zs_) == 1 and R.get(zs_[0], 0) == 0
            if c.get(zs_[0], 0) > 0: tsu.append(T)
        seen = set()
        for cfg in configs(c, R, tsu, nu):
            vec = np.zeros(81, dtype=np.int64)
            for p, q in cfg: vec[P3I[p]] = pcode(q)
            k2, _ = canon_vec(vec, Hc)
            if k2 not in seen: seen.add(k2); todo.append(cfg)
    return todo, len(shp), len(useen), len(H)

def split(cfg):
    heavy = []; light = []
    for p, q in cfg:
        li = 0
        for m in q:
            if m >= 5: heavy.append((p, m))
            else: light.append((p, li, m)); li += 1
    return tuple(sorted(heavy)), light

def solve_group(skel, cfgs):
    heavy = list(skel)
    lights = sorted(set(l for cfg in cfgs for l in split(cfg)[1]))
    slots = [(p, m) for p, m in heavy] + [(l[0], l[2]) for l in lights]
    nh = len(heavy); n = len(slots)
    top = [0]
    def nv():
        top[0] += 1; return top[0]
    E = [[nv() for _ in range(16)] for _ in range(n)]
    B = [[nv() for _ in range(4)] for _ in range(n)]
    sel = {lights[i]: nv() for i in range(len(lights))}
    cl = []
    for s in range(n):
        cl.append(E[s][:])
        for a in range(16):
            for b in range(a + 1, 16): cl.append([-E[s][a], -E[s][b]])
            for j in range(4): cl.append([-E[s][a], B[s][j] if LAB[a][j] else -B[s][j]])
    xm = {}
    def xv(O, j):
        if (O, j) in xm: return xm[(O, j)]
        if len(O) == 1: v = B[O[0]][j]
        else:
            a = xv(O[:-1], j); b = B[O[-1]][j]; v = nv()
            cl.extend([[-v, a, b], [-v, -a, -b], [v, -a, b], [v, a, -b]])
        xm[(O, j)] = v; return v
    # usage enumeration over all slots
    bs = [s[0] for s in slots]; ms = [s[1] for s in slots]
    found = {}
    def rec(i, k, s, odd, used_l):
        if k == 6:
            if s == (0, 0, 0, 0):
                key = (tuple(odd), tuple(used_l))
                found[key] = True
            return
        if i == n: return
        rec(i + 1, k, s, odd, used_l)
        b = bs[i]
        for u in range(1, min(ms[i], 6 - k) + 1):
            s2 = tuple((s[t] + u * b[t]) % 3 for t in range(4))
            ul = used_l + ([i] if i >= nh else [])
            rec(i + 1, k + u, s2, odd + ([i] if u % 2 else []), ul)
    rec(0, 0, (0, 0, 0, 0), [], [])
    for (O, ul) in found:
        guard = [-sel[lights[i - nh]] for i in ul]
        if not O: cl.append(guard)
        elif len(O) == 2:
            for a in range(16): cl.append(guard + [-E[O[0]][a], -E[O[1]][a]])
        else: cl.append(guard + [xv(O, j) for j in range(4)])
    hv = [s for s in range(nh)]
    if len(hv) >= 4:
        cl.append([E[0][LI[(0,0,0,0)]]]); cl.append([E[1][LI[(1,0,0,0)]]])
        cl.append([E[2][LI[(0,1,0,0)]]]); cl.append([E[3][LI[(1,1,0,0)]], E[3][LI[(0,0,1,0)]]])
    S = Cadical153(bootstrap_with=cl)
    out = []
    for cfg in cfgs:
        on = set(split(cfg)[1])
        assum = [sel[l] if l in on else -sel[l] for l in lights]
        t = time.time()
        r = S.solve(assumptions=assum)
        res = 'UNSAT' if not r else 'SAT'
        x = None
        if r:
            m = set(l for l in S.get_model() if l > 0)
            used = list(range(nh)) + [nh + i for i, l in enumerate(lights) if l in on]
            x = [(slots[s], next(LAB[a] for a in range(16) if E[s][a] in m)) for s in used]
        out.append((cfg, res, round(time.time() - t, 2), x))
    return out

if __name__ == '__main__':
    typ = sys.argv[1]
    only = int(sys.argv[2]) if len(sys.argv) > 2 else None
    tot = Counter()
    for idx, (name, R, nu) in enumerate(remainder_types(typ)):
        if only is not None and idx != only: continue
        outf = open(BASE + f'cases/{typ}_inc_{idx}.jsonl', 'w')
        comp = [T for T in TRIPLES if compatible(T, R)]
        t0 = time.time()
        todo, ns, nsu, nh = enumerate_todo(R, nu, comp)
        groups = defaultdict(list)
        for cfg in todo: groups[split(cfg)[0]].append(cfg)
        print(f'{typ} [{idx}] {name}: |H|={nh} shapes={ns} ({nsu} up to H) configs={len(todo)} skeletons={len(groups)} enum {time.time()-t0:.0f}s', flush=True)
        for gi, (skel, cfgs) in enumerate(groups.items()):
            tg = time.time()
            for cfg, res, sec, x in solve_group(skel, cfgs):
                slots = [(p, m) for p, q in cfg for m in q]
                rec = {'type': typ, 'R': name, 'nu': nu, 'cfg': [[list(p), list(q)] for p, q in cfg],
                       'length': sum(m for _, m in slots), 'result': res, 'sec': sec}
                if res == 'SAT':
                    seq = {}
                    for (b, m), l in x:
                        g = tuple((3 * a + 4 * c) % 6 for a, c in zip(l, b)); seq[g] = seq.get(g, 0) + m
                    rec['check'] = count6(seq); rec['seq'] = [[list(g), m] for g, m in seq.items()]
                    print('!!! SAT', rec, flush=True)
                tot[res] += 1
                outf.write(json.dumps(rec) + '\n')
            outf.flush()
            if gi % 20 == 0:
                print(f'  group {gi}/{len(groups)} size {len(cfgs)} {time.time()-tg:.0f}s totals {dict(tot)}', flush=True)
        print(f'{typ} [{idx}] done {dict(tot)} {time.time()-t0:.0f}s', flush=True)
    print('TOTAL', typ, dict(tot))
