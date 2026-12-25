# Independent re-check of shapesat results (separately written).
# For each recorded configuration (slots = (b-point in F_3^4, multiplicity)),
# enumerate zero-sum usage vectors by meet-in-the-middle on F_3^4-sums of
# partial usages, encode "labels of the odd-usage slots do not xor to 0" with
# direct clauses (|O| = 2) or a 4-bit parity tree (|O| >= 4), and solve with
# Glucose 4.  Same label symmetry breaking (affine group of F_2^4).
import sys, json, itertools
from collections import defaultdict
from pysat.solvers import Glucose4

def partial_usages(slots, idxs):
    """All partial usage vectors on slot indices idxs with total <= 6:
    yields (total, sum mod 3, frozenset odd slots)."""
    out = defaultdict(set)
    def rec(i, k, s, odd):
        if i == len(idxs):
            out[(k, s)].add(odd); return
        j = idxs[i]; b, m = slots[j]
        for u in range(0, min(m, 6 - k) + 1):
            s2 = tuple((s[t] + u * b[t]) % 3 for t in range(4))
            rec(i + 1, k + u, s2, odd ^ frozenset([j]) if u % 2 else odd)
    rec(0, 0, (0, 0, 0, 0), frozenset())
    return out

def oddsets(slots):
    n = len(slots); h = n // 2
    A = partial_usages(slots, list(range(h))); B = partial_usages(slots, list(range(h, n)))
    res = set(); empty = False
    for (k, s), oa in A.items():
        key = (6 - k, tuple((-x) % 3 for x in s))
        if key not in B: continue
        for a in oa:
            for b in B[key]:
                O = a | b
                if not O: empty = True
                else: res.add(tuple(sorted(O)))
    return res, empty

def check(slots):
    O_set, empty = oddsets(slots)
    if empty: return 'UNSAT'
    n = len(slots); labs = list(itertools.product((0, 1), repeat=4))
    top = [0]
    def v():
        top[0] += 1; return top[0]
    X = [[v() for _ in labs] for _ in range(n)]
    bit = [[v() for _ in range(4)] for _ in range(n)]
    cnf = []
    for s in range(n):
        cnf.append(list(X[s]))
        for a, b in itertools.combinations(range(16), 2): cnf.append([-X[s][a], -X[s][b]])
        for a, l in enumerate(labs):
            for j in range(4): cnf.append([-X[s][a], bit[s][j] if l[j] else -bit[s][j]])
    memo = {}
    def par(O, j):
        if len(O) == 1: return bit[O[0]][j]
        if (O, j) in memo: return memo[(O, j)]
        h = len(O) // 2; a = par(O[:h], j); b = par(O[h:], j); z = v()
        cnf.extend([[-z, a, b], [-z, -a, -b], [z, -a, b], [z, a, -b]])
        memo[(O, j)] = z; return z
    for O in O_set:
        if len(O) == 2:
            for a in range(16): cnf.append([-X[O[0]][a], -X[O[1]][a]])
        else:
            cnf.append([par(O, j) for j in range(4)])
    heavy = [s for s in range(n) if slots[s][1] >= 3]
    if len(heavy) >= 4:
        idx = {l: i for i, l in enumerate(labs)}
        cnf.append([X[heavy[0]][idx[(0, 0, 0, 0)]]]); cnf.append([X[heavy[1]][idx[(1, 0, 0, 0)]]])
        cnf.append([X[heavy[2]][idx[(0, 1, 0, 0)]]])
        cnf.append([X[heavy[3]][idx[(1, 1, 0, 0)]], X[heavy[3]][idx[(0, 0, 1, 0)]]])
        # canonical basis by first occurrence on the heavy labels (bits 3, 4):
        # while no earlier heavy label uses coordinate 3 or 4, a heavy label has
        # coordinate 4 = 0 and, if coordinate 3 = 1, equals e3; while no earlier
        # heavy label uses coordinate 4, a heavy label with coordinate 4 = 1 is e4.
        used34 = []; used4 = []
        for k, s in enumerate(heavy):
            if k >= 4:
                cnf.append(used34 + [-bit[s][3]])
                cnf.append(used34 + [-bit[s][2], X[s][idx[(0, 0, 1, 0)]]])
                cnf.append(used4 + [-bit[s][3], X[s][idx[(0, 0, 0, 1)]]])
            used34 = used34 + [bit[s][2], bit[s][3]]
            used4 = used4 + [bit[s][3]]
    g = Glucose4(bootstrap_with=cnf)
    return 'SAT' if g.solve() else 'UNSAT'

if __name__ == '__main__':
    f = sys.argv[1]; part = int(sys.argv[2]) if len(sys.argv) > 2 else 0; nparts = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    bad = 0; n = 0
    for i, line in enumerate(open(f)):
        if i % nparts != part: continue
        r = json.loads(line)
        slots = [(tuple(p), m) for p, q in r['cfg'] for m in q]
        assert sum(m for _, m in slots) == r['length']
        res = check(slots); n += 1
        if res != r['result'].replace('-trivial', ''):
            bad += 1; print('MISMATCH', i, r['result'], res, flush=True)
    print(f, 'part', part, 'checked', n, 'mismatches', bad, flush=True)
