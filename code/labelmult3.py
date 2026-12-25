# Lambda-size distribution of valid label multisets of each size c = 1..10,
# with the multisets attaining |Lambda| <= 3 listed (most frequent label = 0).
import itertools, sys
sys.path.insert(0, '/mnt/project-files/zero-sum-c6-4/code')
from collections import Counter
from lmcore import has6zero, lam
for c in range(1, 11):
    stats = Counter(); small = Counter()
    for comb in itertools.combinations_with_replacement(range(16), c):
        cnt = Counter(comb)
        if max(cnt.values()) > 5 or cnt[0] < max(cnt.values()): continue
        if has6zero(cnt): continue
        L = len(lam(cnt)); stats[L] += 1
        if L <= 3: small[(L, tuple(sorted(cnt.values(), reverse=True)))] += 1
    print('c', c, sorted(stats.items()), 'small:', sorted(small.items()), flush=True)
