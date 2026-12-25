# Minimal |Lambda| over valid label multisets with a given multiplicity
# partition (sizes 1..9).  Writes partlam.json.
import itertools, sys, json
sys.path.insert(0, '/mnt/project-files/zero-sum-c6-4/code')
from collections import Counter
from lmcore import has6zero, lam
best = {}
for c in range(1, 10):
    for comb in itertools.combinations_with_replacement(range(16), c):
        cnt = Counter(comb)
        if max(cnt.values()) > 5 or cnt[0] < max(cnt.values()): continue
        if has6zero(cnt): continue
        p = tuple(sorted(cnt.values(), reverse=True))
        L = len(lam(cnt))
        if p not in best or L < best[p]: best[p] = L
out = {','.join(map(str, p)): v for p, v in sorted(best.items())}
json.dump(out, open('/mnt/project-files/zero-sum-c6-4/partlam.json', 'w'), indent=0)
for c in range(1, 10):
    print(c, {k: v for k, v in out.items() if sum(map(int, k.split(','))) == c})
