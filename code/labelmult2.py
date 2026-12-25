# Label multisets M over F_2^4 (labels as 0..15, xor), each label <= 5 times,
# with no 6-sub-multiset of xor-sum 0 ("valid").  For |M| = 5: list all |Lambda|
# values and check |Lambda| = 1 iff M = l^5.  For |M| = 8: min |Lambda|.
# For |M| = 11: no valid M.  Lambda(M) = set of xor-sums of 3-sub-multisets.
# Translation by t maps valid to valid and Lambda to Lambda + t, so we may fix
# the most frequent label to be 0 (exhaustive otherwise).
import itertools
from collections import Counter
def has6zero(cnt):
    labs = [l for l in range(16) if cnt[l]]
    def rec(i, k, s):
        if k == 6: return s == 0
        if i == len(labs): return False
        for j in range(0, min(cnt[labs[i]], 6 - k) + 1):
            if rec(i + 1, k + j, s ^ (labs[i] if j % 2 else 0)): return True
        return False
    return rec(0, 0, 0)
def lam(cnt):
    labs = [l for l in range(16) if cnt[l]]; out = set()
    for c in itertools.combinations_with_replacement(labs, 3):
        if all(c.count(l) <= cnt[l] for l in set(c)): out.add(c[0] ^ c[1] ^ c[2])
    return out
for c in (5, 8, 11):
    stats = Counter(); viol = 0; n = 0
    for comb in itertools.combinations_with_replacement(range(16), c):
        cnt = Counter(comb)
        if max(cnt.values()) > 5 or cnt[0] < max(cnt.values()): continue
        if has6zero(cnt): continue
        n += 1; L = len(lam(cnt)); stats[L] += 1
        if c == 5 and (L == 1) != (len(cnt) == 1): viol += 1
    print('size', c, 'valid', n, 'Lambda size distribution', sorted(stats.items()), 'iff-violations', viol, flush=True)
