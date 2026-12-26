# Compare the L = 85 configuration lists (cases/todo/*.json and cases/L85c.jsonl)
# with an independent enumeration by indep_reduce.py: same orbit sets?
import sys, json, re
sys.path.insert(0, '/mnt/project-files/zero-sum-c6-4/code')
import indep_reduce as IR
from collections import Counter
BASE = '/mnt/project-files/zero-sum-c6-4/'
Vc = [IR.num(list(p)) for p in json.load(open(BASE + 'v4_orbits4.json'))['V4']]
def R_of(name):
    R = Counter({w: 2 for w in IR.V4})
    m = re.match(r'R=2\(W-w(\d+)\)(?:-w(\d+))?', name)
    if m:
        del R[Vc[int(m.group(1))]]
        if m.group(2): R[Vc[int(m.group(2))]] = 1
    else:
        for x in re.findall(r'-w(\d+)', name): R[Vc[int(x)]] = 1
    return R
# from the main implementation
mine = set()
for key in ['L85a_r0', 'L85a_r1', 'L85b_r0', 'L85b_r1', 'L85b_r2']:
    d = json.load(open(BASE + f'cases/todo/{key}.json')); R = R_of(d['R'])
    for cfg in d['configs']:
        mine.add(IR.jointkey(R, [(IR.num(list(p)), tuple(q)) for p, q in cfg]))
    print(key, len(d['configs']), 'cumulative orbits', len(mine), flush=True)
m15 = set()
for l in open(BASE + 'cases/L85c.jsonl'):
    r = json.loads(l); m15.add(IR.jointkey(R_of(r['R']), [(IR.num(list(p)), tuple(q)) for p, q in r['cfg']]))
# independent enumeration
ind16 = set(); ind15 = set(); seenR = set()
for R, nu in IR.rtypes(85):
    k = IR.rkey(R) + bytes([nu])
    if k in seenR: continue
    seenR.add(k)
    cs = IR.configs_for(R, nu)
    tgt = ind16 if nu == 16 else ind15
    for cfg in cs: tgt.add(IR.jointkey(R, cfg))
    print('indep remainder orbit', len(seenR), 'nu', nu, 'raw', len(cs), 'orbits', len(ind16), len(ind15), flush=True)
print('nu=16: main', len(mine), 'indep', len(ind16), 'indep not in main', len(ind16 - mine), 'main not in indep', len(mine - ind16))
print('nu=15: main', len(m15), 'indep', len(ind15), 'indep not in main', len(ind15 - m15), 'main not in indep', len(m15 - ind15))
