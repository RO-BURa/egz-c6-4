# Resumable chunked runner.
#   python3 chunks.py enum TYPE REP            -> cases/todo/TYPE_rREP.json
#   python3 chunks.py work TYPE REP WID NW [CH] -> cases/chunks/TYPE_rREP_cK.jsonl
# A chunk file is written to a temp name and renamed when complete, so a
# restart only loses chunks that were in flight.
import sys, os, json, time
sys.path.insert(0, '/mnt/project-files/zero-sum-c6-4/code')
BASE = '/mnt/project-files/zero-sum-c6-4/cases/'

def enum(typ, rep):
    from cases_inc import enumerate_todo
    from cases import remainder_types
    from compat import compatible, TRIPLES
    name, R, nu = list(remainder_types(typ))[rep]
    comp = [T for T in TRIPLES if compatible(T, R)]
    todo, ns, nsu, nh = enumerate_todo(R, nu, comp)
    os.makedirs(BASE + 'todo', exist_ok=True)
    out = {'type': typ, 'rep': rep, 'R': name, 'nu': nu, 'shapes': ns, 'shapes_upto_H': nsu, 'H': nh,
           'configs': [[[list(p), list(q)] for p, q in cfg] for cfg in todo]}
    json.dump(out, open(BASE + f'todo/{typ}_r{rep}.json.tmp', 'w'))
    os.replace(BASE + f'todo/{typ}_r{rep}.json.tmp', BASE + f'todo/{typ}_r{rep}.json')
    print(typ, rep, name, 'configs', len(todo), flush=True)

def work(typ, rep, wid, nw, ch=50):
    from shapesat import solve_shape, to_seq
    from zs import count6
    d = json.load(open(BASE + f'todo/{typ}_r{rep}.json'))
    cfgs = d['configs']
    os.makedirs(BASE + 'chunks', exist_ok=True)
    nchunks = (len(cfgs) + ch - 1) // ch
    for c in range(nchunks):
        if c % nw != wid: continue
        fn = BASE + f'chunks/{typ}_r{rep}_c{c}.jsonl'
        if os.path.exists(fn): continue
        recs = []
        for i in range(c * ch, min(len(cfgs), (c + 1) * ch)):
            cfg = cfgs[i]
            slots = [(tuple(p), m) for p, q in cfg for m in q]
            t = time.time(); r, x = solve_shape(slots)
            rec = {'type': typ, 'rep': rep, 'R': d['R'], 'nu': d['nu'], 'index': i, 'cfg': cfg,
                   'length': sum(m for _, m in slots), 'result': r, 'sec': round(time.time() - t, 1)}
            if r == 'SAT':
                seq = to_seq(slots, x); rec['check'] = count6(seq)
                rec['seq'] = [[list(g), m] for g, m in seq.items()]
                print('!!! SAT', json.dumps(rec), flush=True)
            recs.append(rec)
        with open(fn + '.tmp', 'w') as f:
            for rec in recs: f.write(json.dumps(rec) + '\n')
        os.replace(fn + '.tmp', fn)
        print(f'{typ} r{rep} chunk {c}/{nchunks} done', flush=True)
    print('WORKER DONE', typ, rep, wid, flush=True)

if __name__ == '__main__':
    if sys.argv[1] == 'enum': enum(sys.argv[2], int(sys.argv[3]))
    else: work(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]) if len(sys.argv) > 6 else 50)
