# Independent checker for the certificates written by run_cert.py.
# Written separately from capsat.py: own Ext computation, own CNF encoding,
# different SAT solver (Glucose 4) and different cardinality encoding.
#
# Model checked: 16 heavy elements (lab(p), p), p in C, each of multiplicity 5,
# lab: C -> F_2^4 a bijection; light elements (l, q), q in Ext(C), l in F_2^4,
# multiplicity 0..2, total light multiplicity >= K.  Element (a, b) of
# F_2^4 x F_3^4 corresponds to 3a + 4b in Z_6^4.
# Each recorded zero-sum is re-verified (size 6, multiplicities, sum 0 mod 3
# of the F_3 parts) and turned into a clause meaning: "not (these lights are
# present with these multiplicities and the xor of the labels of the heavy
# points used an odd number of times equals the xor of the light labels used
# an odd number of times)".  Under that condition the six elements sum to 0 in
# Z_6^4, so each clause is a valid consequence.  Label symmetry breaking:
# lab(C[0]) = 0, lab(C[1]) = 1000, lab(C[2]) = 0100, lab(C[3]) in {1100, 0010}
# (justified by the affine group of F_2^4 acting on labels).
import sys, json, itertools
from pysat.solvers import Glucose4
from pysat.card import CardEnc, EncType

def chk(path):
    d = json.load(open(path))
    C = [tuple(p) for p in d['C']]; K = d['K']
    assert len(set(C)) == 16
    Cs = set(C)
    # cap check and Ext
    sec = set()
    for p, q in itertools.combinations(C, 2):
        r = tuple((-a - b) % 3 for a, b in zip(p, q))
        assert r not in Cs, 'not a cap'
        sec.add(r)
    EXT = [q for q in itertools.product(range(3), repeat=4) if q not in Cs and q not in sec]
    labs = list(itertools.product(range(2), repeat=4))
    top = [0]
    def new():
        top[0] += 1; return top[0]
    X = {(p, a): new() for p in C for a in labs}
    Bt = {(p, j): new() for p in C for j in range(4)}
    Y = {(l, q, m): new() for q in EXT for l in labs for m in (1, 2)}
    cnf = []
    for p in C:
        cnf.append([X[(p, a)] for a in labs])
        for a, b in itertools.combinations(labs, 2): cnf.append([-X[(p, a)], -X[(p, b)]])
        for a in labs:
            for j in range(4):
                cnf.append([-X[(p, a)], (1 if a[j] else -1) * Bt[(p, j)]])
    for a in labs:
        cnf.append([X[(p, a)] for p in C])
        for p, q in itertools.combinations(C, 2): cnf.append([-X[(p, a)], -X[(q, a)]])
    for q in EXT:
        for l in labs: cnf.append([-Y[(l, q, 2)], Y[(l, q, 1)]])
    cnf.append([X[(C[0], (0, 0, 0, 0))]]); cnf.append([X[(C[1], (1, 0, 0, 0))]])
    cnf.append([X[(C[2], (0, 1, 0, 0))]]); cnf.append([X[(C[3], (1, 1, 0, 0))], X[(C[3], (0, 0, 1, 0))]])
    lits = [Y[k] for k in Y]
    enc = CardEnc.atleast(lits=lits, bound=K, top_id=top[0], encoding=EncType.sortnetwrk)
    top[0] = max(top[0], enc.nv); cnf += enc.clauses
    xc = {}
    def xorlit(O, j):
        # variable equivalent to xor of Bt[(p,j)] over p in O (balanced tree)
        key = (O, j)
        if key in xc: return xc[key]
        if len(O) == 1: v = Bt[(O[0], j)]
        else:
            h = len(O) // 2
            a = xorlit(O[:h], j); b = xorlit(O[h:], j); v = new()
            cnf.extend([[-v, a, b], [-v, -a, -b], [v, -a, b], [v, a, -b]])
        xc[key] = v; return v
    nz = 0
    for hm, ym in d['zerosums']:
        tot = sum(m for _, m in hm) + sum(m for _, _, m in ym)
        assert tot == 6
        s3 = [0] * 4
        for p, m in hm:
            p = tuple(p); assert p in Cs and 1 <= m <= 5
            for j in range(4): s3[j] += m * p[j]
        for l, q, m in ym:
            q = tuple(q); assert q in EXT and m in (1, 2)
            for j in range(4): s3[j] += m * q[j]
        assert all(x % 3 == 0 for x in s3), 'not zero mod 3'
        lam = [0] * 4
        cl = []
        for l, q, m in ym:
            cl.append(-Y[(tuple(l), tuple(q), m)])
            if m % 2:
                for j in range(4): lam[j] ^= l[j]
        O = tuple(sorted(tuple(p) for p, m in hm if m % 2))
        if not O:
            if any(lam): continue
            cnf.append(cl); nz += 1; continue
        if len(O) <= 2:
            # enumerate label tuples with the right xor
            for tup in itertools.product(labs, repeat=len(O) - 1):
                last = tuple(lam[j] ^ (sum(t[j] for t in tup) % 2) for j in range(4))
                cnf.append(cl + [-X[(p, a)] for p, a in zip(O, tup + (last,))])
        else:
            cnf.append(cl + [(-1 if lam[j] else 1) * xorlit(O, j) for j in range(4)])
        nz += 1
    s = Glucose4(bootstrap_with=cnf)
    res = s.solve()
    return d['orbit'], K, d['result'], len(d['zerosums']), nz, 'UNSAT' if not res else 'SAT'

if __name__ == '__main__':
    for f in sys.argv[1:]:
        print(*chk(f), flush=True)
