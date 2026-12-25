# "Shape SAT": the F_3^4-parts of all terms are fixed, grouped into slots
# (b, m) = one element with F_3-part b and unknown label, repeated m times.
# Unknown: the label (in F_2^4) of every slot.  Slots may receive equal labels
# (then they merge into one element of larger multiplicity), so a slot list
# with all m = 1 at a point b covers every label multiset at b.
# The sequence over C_6^4 = F_2^4 x F_3^4 has a 6-term zero-sum iff there is a
# usage vector u (0 <= u_s <= m_s, sum u_s = 6, sum u_s b_s = 0 in F_3^4) whose
# odd part O = {s : u_s odd} has xor of labels = 0.  All such clauses are
# generated up front, so UNSAT means no labelling works.
import sys, itertools
from pysat.solvers import Cadical153

LAB = list(itertools.product(range(2), repeat=4))
LI = {l: i for i, l in enumerate(LAB)}

def usage_oddsets(slots):
    """Set of odd sets O (sorted tuples of slot indices) over all zero-sum
    usage vectors; returns (set_of_O, empty_found)."""
    n = len(slots)
    bs = [s[0] for s in slots]; ms = [s[1] for s in slots]
    res = set(); empty = [False]
    def rec(i, k, s, odd):
        if k == 6:
            if s == (0, 0, 0, 0):
                if odd: res.add(tuple(odd))
                else: empty[0] = True
            return
        if i == n: return
        rec(i + 1, k, s, odd)
        b = bs[i]
        for u in range(1, min(ms[i], 6 - k) + 1):
            s2 = tuple((s[t] + u * b[t]) % 3 for t in range(4))
            if u % 2: rec(i + 1, k + u, s2, odd + [i])
            else: rec(i + 1, k + u, s2, odd)
    rec(0, 0, (0, 0, 0, 0), [])
    return res, empty[0]

def solve_shape(slots, symbreak=True, want_model=False):
    O_set, empty = usage_oddsets(slots)
    if empty: return 'UNSAT-trivial', None
    n = len(slots); top = [0]
    def nv():
        top[0] += 1; return top[0]
    E = [[nv() for _ in range(16)] for _ in range(n)]
    B = [[nv() for _ in range(4)] for _ in range(n)]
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
    for O in O_set:
        if len(O) == 2:
            s, t = O
            for a in range(16): cl.append([-E[s][a], -E[t][a]])
        else:
            cl.append([xv(O, j) for j in range(4)])
    if symbreak:
        heavy = [s for s in range(n) if slots[s][1] >= 3]
        if len(heavy) >= 4:
            h = heavy
            cl.append([E[h[0]][LI[(0,0,0,0)]]]); cl.append([E[h[1]][LI[(1,0,0,0)]]])
            cl.append([E[h[2]][LI[(0,1,0,0)]]])
            cl.append([E[h[3]][LI[(1,1,0,0)]], E[h[3]][LI[(0,0,1,0)]]])
            # first-occurrence rules for e3 and e4 on all later heavy slots
            e3, e4 = LI[(0,0,1,0)], LI[(0,0,0,1)]
            seen34 = None; seen4 = None
            for k in range(len(h)):
                if k >= 4:
                    # if no earlier heavy label has bit3 or bit4: label in span{e1,e2} or = e3
                    cl.append([seen34, -B[h[k]][2], E[h[k]][e3]])
                    cl.append([seen34, -B[h[k]][3]])
                    # if no earlier heavy label has bit4: bit4 = 0 or label = e4
                    cl.append([seen4, -B[h[k]][3], E[h[k]][e4]])
                n34 = nv(); n4 = nv()
                # n34 <-> seen34 or bit3 or bit4 ; n4 <-> seen4 or bit4
                prev34 = [seen34] if seen34 else []
                prev4 = [seen4] if seen4 else []
                cl.append([-n34] + prev34 + [B[h[k]][2], B[h[k]][3]])
                for x in prev34 + [B[h[k]][2], B[h[k]][3]]: cl.append([n34, -x])
                cl.append([-n4] + prev4 + [B[h[k]][3]])
                for x in prev4 + [B[h[k]][3]]: cl.append([n4, -x])
                seen34, seen4 = n34, n4
    S = Cadical153(bootstrap_with=cl)
    r = S.solve()
    if not r: return 'UNSAT', len(O_set)
    m = set(l for l in S.get_model() if l > 0)
    labs = [next(LAB[a] for a in range(16) if E[s][a] in m) for s in range(n)]
    return 'SAT', labs

def to_seq(slots, labs):
    seq = {}
    for (b, m), l in zip(slots, labs):
        g = tuple((3 * a + 4 * c) % 6 for a, c in zip(l, b))
        seq[g] = seq.get(g, 0) + m
    return seq
