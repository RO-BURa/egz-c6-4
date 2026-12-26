# s(C_6^4): upper bound work notes (2026-12-25)

Calculation and writing assisted by AI Assistant.

Known before: 85 <= s(C_6^4) <= 89 (lower bound: Wang–Zeng, see Elsholtz,
arXiv 2610.35819; upper bound: subgroup bound 3*16 + s(C_3^4) = 48 + 41).

## Setting

C_6^4 = F_2^4 x F_3^4 via g -> (g mod 2, g mod 3); write a term as (a, b),
a = "label" in F_2^4, b in F_3^4.  A 6-term subsequence is a zero-sum iff its
labels sum to 0 in F_2^4 and its b-parts sum to 0 in F_3^4.
S = sequence of length L with no 6-term zero-sum, B = its F_3^4-projection.

## Step 1 (packings)
A packing = family of disjoint 3-term subsequences of S with b-sum 0.
Two triples of a packing with the same label sum would give a 6-term zero-sum,
so the nu triples of a packing have distinct label sums: nu <= 16.
A maximum packing leaves a remainder with no 3-term b-zero-sum, i.e. every
b-value at most twice and support a cap of AG(4,3); so remainder <= 40.
Hence L <= 3*16 + 40 = 88 (= the subgroup bound minus 1), and

* L = 88: nu = 16, remainder 2W (W a 20-cap),
* L = 87: nu = 16, remainder 2W - w0,
* L = 86: nu = 16, remainder 2(W - w0) or 2W - w0 - w1,
* L = 85: nu = 16, remainder 2(W - w0) - w1 or 2W - w0 - w1 - w2; or nu = 15,
  remainder 2W,

for EVERY maximum packing (remainder of size >= 37 has support >= 19 points,
so it lies in a 20-cap).

Facts on AG(4,3) checked by computer (code/caps19.py, code/cap20_unique.py):
no 21-cap; all 20-caps are affinely equivalent to
V4 = {+-e_i +- e_4 (i<=3)} u {(+-1,+-1,+-1,0)}; no complete 19-cap (so every
19-cap lies in a 20-cap); V4 minus a point has exactly one extension point;
Stab(V4) in AGL(4,3) has order 2880.

## Step 2 (single-triple swaps -> compatible triples)
If T is a triple of a maximum packing P with remainder R and U is a b-zero
triple made of elements of T and R, then P - T + U is again a maximum packing,
so its remainder must again have the shape above.  code/compat.py lists the
b-triples T passing this test.  Results:
* remainder 2W, 2W - w0, 2(W - w0): only {w,w,w}, w in W;
* 2W - w0 - w1: also {w0, w1, third(w0,w1)};
* 2(W - w0) - w1: also one triple through w0, w1;
* 2W - w0 - w1 - w2: also the three triples {wi, wj, third}.

## Step 3 (labels at one b-point)
M_v = multiset of labels of the terms with b = v.  (i) M_v has no 6-subset
with label sum 0.  (ii) For v != v', 3v + 3v' = 0, so the sets
Lambda_v = {sums of 3-subsets of M_v} are pairwise disjoint; hence
sum |Lambda_v| <= 16.  code/labelmult2.py, labelmult3.py, partlam.py: minimal
|Lambda| by size and by multiplicity pattern (size 11 impossible; size 5 has
|Lambda| = 1 only for l^5; size 8 has |Lambda| >= 8).

Lemma A (nu = 16).  If R_v >= 1 and some term at v lies in a triple of P,
all terms at v have the same label (swap that term with a remainder term at v:
the new packing is maximum, so its 16 sums are again all of F_2^4, forcing the
two labels to be equal).
Lemma B.  At a point v on no "extra" triple, with k_v triples {v,v,v}:
every 3-subset of M_v can be one of these triples in a maximum packing, so
|Lambda_v| <= k_v + 16 - nu.

## Step 4 (L = 88) -> s(C_6^4) <= 88
By Steps 2-3, B is supported on W with multiplicities 2 + 3k_w, sum k = 16;
Lambda-disjointness forces 16 points with M_w = l_w^5 (distinct labels) and 4
points with 2 terms.  So S = 16 heavy elements (l, w)^5, w in C (16-subset of
W), plus 8 terms at the 4 points of W \ C.  Up to Stab(V4) there are 9 choices
of C (code/v4stab.py).  All 9 are impossible, even with only 5 light terms
anywhere in Ext(C):
* code/capsat.py (lazy clause generation, CaDiCaL), certificates in certs/,
* code/check_cert.py (independent encoding, Glucose) re-checks them,
* code/shapesat.py (eager encoding of the exact L = 88 shapes, CaDiCaL) and
  code/shapecheck.py (separately written, Glucose) also give UNSAT for all 9.

## Step 5 (L = 87, 86, 85)
code/cases.py enumerates, for every remainder type, all b-multiplicity
vectors B = R + sum of compatible triples with sum |Lambda| <= 16, then all
label-multiplicity patterns allowed by Lemmas A/B, up to the stabilizer of R
in Stab(V4), and runs shapesat on each.  Results in cases/*.jsonl.
* L = 87: 63 configurations, all UNSAT (re-checked with code/shapecheck.py)
  ->  s(C_6^4) <= 87.
* L = 86, type 2(W - w0): 297 configurations, all UNSAT.
* L = 86, type 2W - w0 - w1: two orbits of {w0, w1}; 6438 + 452
  configurations, all UNSAT (files cases/L86b_r*_p*.jsonl).
  Together: no zero-sum-free sequence of length 86, i.e. s(C_6^4) <= 86
  (independent re-check with shapecheck.py: see the summary at the end).
* L = 85, type nu = 15, remainder 2W: 249 configurations, all UNSAT.
* L = 85, types 2(W - w0) - w1 (2 orbits) and 2W - w0 - w1 - w2 (3 orbits):
  276,834 configurations, all UNSAT by the two-stage reduction described in
  "Length 85" below.  Hence no zero-sum-free sequence of length 85, i.e.
  s(C_6^4) = 85.

Label symmetry breaking in shapesat (valid by the affine group of F_2^4
acting on labels): the slots of multiplicity >= 3 have pairwise distinct
labels (forced by the clause from usage 3+3); in their order, the first gets
label 0, then e1, e2, then e1+e2 or e3, and later ones obey the
"first occurrence" rule (the first label outside span{e1,e2} is e3, the first
outside span{e1,e2,e3} is e4).

## Verification summary (2026-12-25)

| length | configurations | result (shapesat, CaDiCaL) | re-check (shapecheck, Glucose) |
|---|---|---|---|
| 88 | 9 | all UNSAT | all UNSAT (also capsat + check_cert, 9/9) |
| 87 | 63 | all UNSAT | all UNSAT |
| 86, 2(W-w0) | 297 | all UNSAT | all UNSAT |
| 86, 2W-w0-w1 (orbit 1) | 6438 | all UNSAT | all UNSAT |
| 86, 2W-w0-w1 (orbit 2) | 452 | all UNSAT | all UNSAT |
| 85, nu=15 | 249 | all UNSAT | all UNSAT |
| 85, other types | 276,834 (via 3964 + 22,120 classes) | all UNSAT | all UNSAT (26,084 classes), coverage and enumeration re-checked |

Logs: checks/.  Conclusion: s(C_6^4) = 85.
The reduction steps (packing argument, compatible triples, Lemmas A and B,
budget pruning, orbit reduction) are implemented once (code/compat.py,
code/cases.py); the SAT part is checked by two independent programs.
The reduction step was re-implemented independently in code/indep_reduce.py
(own AG(4,3) arithmetic, stabilizer computed as the linear stabilizer of V4,
compatible triples tested directly on R + T, own Lambda tables, own orbit
canonical form).  It finds 9 / 63 / 7187 configuration orbits for
L = 88 / 87 / 86, exactly the numbers solved above, and every orbit it finds
is among the solved configurations (logs checks/indep_reduce_L*.log).

## Length 85

Remaining types (counts from code/chunks.py enum, files cases/todo/):
2(W-w0)-w1: 32203 + 2213 configurations; 2W-w0-w1-w2: 39885 + 150987 + 51546,
together 276,834 configurations.  Running them one by one would take about
230 CPU hours, so they are settled through sub-multisets: if a sub-multiset
of the slots of a configuration has no zero-sum-free labelling, neither has
the configuration.

Stage 1 (code/patterns85.py, code/pwork.py, code/pwork2.py): keep only the
points of W whose label partition is (5) (a heavy point) or (1,1) (a pair of
light terms), drop everything else.  The reduced pattern is a vector in
{0,1,2}^20, taken up to Stab(V4) (order 2880).  This gives 7164 classes
(cases/patterns85.json).  3964 of them are UNSAT; they cover 250,706 of the
configurations (results cases/pchunks/, cases/pchunks2/).

Stage 2 (code/stage2.py): for the remaining 26,128 configurations keep the
whole content of every point of W and drop only the points outside W.  Up to
Stab(V4) this gives 22,120 classes, all UNSAT (cases/stage2/).

Independent coverage check (code/vcheck85.py, log checks/vcheck_final.log):
it recomputes both reductions for every configuration, canonicalises them
with the stabilizer computed by code/indep_reduce.py, and finds every
configuration in an UNSAT class: 250,706 via stage 1 + 26,128 via stage 2,
0 uncovered.

Independent enumeration (code/indep85_compare.py, log checks/indep85.log):
the reduction re-implemented in code/indep_reduce.py finds, for nu = 16,
exactly the 276,834 configuration orbits above and none outside them.  For
nu = 15 (code/indep85_nu15.py, the same rules with a feasibility cut, log
checks/indep85_nu15.log) it finds 480,624 raw configurations forming exactly
the 249 orbits of cases/L85c.jsonl, none outside them.

Independent SAT re-check (code/recheck85.py, results checks/recheck85/): every
UNSAT class representative is solved again with code/shapecheck.py (own
enumeration, Glucose): 3964 stage-1 + 22,120 stage-2 representatives, all
26,084 UNSAT, none missing (about 35 CPU hours; checks/recheck85_summary.log).

Together with nu = 15 (249 configurations, all UNSAT) this settles length 85:
s(C_6^4) = 85.
