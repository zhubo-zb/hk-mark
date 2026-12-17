# -*- coding: utf-8 -*-
import json, math, statistics
from collections import Counter

A = json.load(open('ao_draws.json'))
n = len(A)
S = [r['sp'] for r in A]
F = [r['nums'][:6] for r in A]
PR = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47}
U = set(range(1, 50))


def ring(c, d):
    return {((c - 1 + d) % 49) + 1, ((c - 1 - d) % 49) + 1}


def tail(v):
    return {x for x in U if x % 10 == v % 10}


def head(v):
    return {x for x in U if x // 10 == v // 10}


def dist(a, b):
    d = abs(a - b)
    return min(d, 49 - d)


def top_hot(W, i, k):
    c = Counter(x for r in A[max(0, i - W):i] for x in r['nums'][:6] + [r['sp']])
    return {x for x, v in c.most_common(k)}


def top_cold(W, i, k):
    c = Counter(x for r in A[max(0, i - W):i] for x in r['nums'][:6] + [r['sp']])
    return set(sorted(U, key=lambda x: (c[x], x))[:k])


def long_miss(W, i, k):
    last = {}
    for j in range(max(0, i - W), i):
        for x in A[j]['nums'][:6] + [A[j]['sp']]:
            last[x] = j
    return set(sorted(U, key=lambda x: (last.get(x, 0), x))[:k])


R = {}
R['特同头'] = lambda i: head(S[i - 1])
R['特同尾'] = lambda i: tail(S[i - 1])
R['特镜像'] = lambda i: {50 - S[i - 1]}
for d in range(1, 13):
    R['特±%d' % d] = lambda i, d=d: ring(S[i - 1], d)
for d in (1, 2, 3, 4):
    R['平码±%d' % d] = lambda i, d=d: {y for x in F[i - 1] for y in ring(x, d)}
R['七号±1'] = lambda i: {y for x in F[i - 1] + [S[i - 1]] for y in ring(x, 1)}
R['七号同头'] = lambda i: {y for x in F[i - 1] + [S[i - 1]] for y in head(x)}
R['七号同尾'] = lambda i: {y for x in F[i - 1] + [S[i - 1]] for y in tail(x)}
R['特大小反'] = lambda i: {x for x in U if (x >= 25) != (S[i - 1] >= 25)}
R['特单双反'] = lambda i: {x for x in U if (x % 2) != (S[i - 1] % 2)}
R['特质合反'] = lambda i: {x for x in U if (x in PR) != (S[i - 1] in PR)}
R['特距1-2'] = lambda i: {x for x in U if dist(x, S[i - 1]) in (1, 2)}
R['特距3-5'] = lambda i: {x for x in U if dist(x, S[i - 1]) in (3, 4, 5)}
R['特距6-9'] = lambda i: {x for x in U if 6 <= dist(x, S[i - 1]) <= 9}
for d in (1, 2, 3):
    R['最大±%d' % d] = lambda i, d=d: ring(max(F[i - 1] + [S[i - 1]]), d)
    R['最小±%d' % d] = lambda i, d=d: ring(min(F[i - 1] + [S[i - 1]]), d)
R['均值±1'] = lambda i: ring(round(sum(F[i - 1] + [S[i - 1]]) / 7), 1)
R['均值±2'] = lambda i: ring(round(sum(F[i - 1] + [S[i - 1]]) / 7), 2)
R['中位±1'] = lambda i: ring(sorted(F[i - 1] + [S[i - 1]])[3], 1)
R['和值尾'] = lambda i: tail(sum(F[i - 1] + [S[i - 1]]))
R['和值模49'] = lambda i: {(sum(F[i - 1] + [S[i - 1]]) - 1) % 49 + 1}
R['和值模49±1'] = lambda i: ring((sum(F[i - 1] + [S[i - 1]]) - 1) % 49 + 1, 1)
R['跨度'] = lambda i: {max(F[i - 1] + [S[i - 1]]) - min(F[i - 1] + [S[i - 1]])}
R['平尾同'] = lambda i: {y for x in F[i - 1] for y in tail(x)}
R['平头同'] = lambda i: {y for x in F[i - 1] for y in head(x)}
R['特+平1'] = lambda i: {(S[i - 1] + F[i - 1][0] - 1) % 49 + 1}
R['特+平均'] = lambda i: {max(1, min(49, round((S[i - 1] + sum(F[i - 1]) / 6) / 2)))}
R['热7_10'] = lambda i: top_hot(10, i, 7)
R['热7_30'] = lambda i: top_hot(30, i, 7)
R['冷7_10'] = lambda i: top_cold(10, i, 7)
R['冷7_30'] = lambda i: top_cold(30, i, 7)
R['长漏7'] = lambda i: long_miss(30, i, 7)
R['长漏10'] = lambda i: long_miss(30, i, 10)


def ev(gen, lo=1, hi=None):
    hi = hi or n
    hit = tot = ksum = 0
    psum = vsum = 0.0
    for i in range(lo, hi):
        c = {x for x in gen(i) if 1 <= x <= 49}
        if not c:
            continue
        p = len(c) / 49
        tot += 1; psum += p; vsum += p * (1 - p); ksum += len(c)
        if S[i] in c:
            hit += 1
    if tot < 50 or vsum <= 0:
        return None
    z = (hit - psum) / math.sqrt(vsum)
    k = ksum / tot
    hr = hit * 100 / tot
    return dict(k=k, hr=hr, exp=psum * 100 / tot, z=z, ev=hr * 47 / k - 100, hit=hit, tot=tot)


res = []
for nm, g in R.items():
    r = ev(g)
    if r:
        r['name'] = nm
        res.append(r)

res.sort(key=lambda x: -abs(x['z']))
print('规则 %d 条 / 期数 %d' % (len(res), res[0]['tot']))
print('\n%-12s %7s %8s %8s %8s %8s' % ('规则', '码数', '命中率', '期望', 'z', 'EV'))
for r in res[:18]:
    print('%-12s %7.2f %7.2f%% %7.2f%% %+8.2f %7.1f%%' % (r['name'], r['k'], r['hr'], r['exp'], r['z'], r['ev']))

thr = statistics.NormalDist().inv_cdf(1 - 0.025 / len(res))
sig = [r for r in res if abs(r['z']) > thr]
print('\nBonferroni 阈值 |z| > %.2f  →  过线 %d 条' % (thr, len(sig)))
for r in sig:
    print('   ', r['name'], 'z=%.2f' % r['z'])
json.dump(res, open('scan2_rules.json', 'w'), default=float)
