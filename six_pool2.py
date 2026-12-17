# -*- coding: utf-8 -*-
"""38 码池出六肖的三种取法对比：①池内码数前6 ②与池交集最大(924组合穷举) ③池内码数>=3"""
import json, math
from collections import Counter
from itertools import combinations
exec(open('pool1.py').read().split('# ---- 统计 ----')[0])

N = len(recs)
def mk():
    return dict(n=0, h=0, cov=0.0, ret=0.0, nc=0)
def add(m, codes, sp):
    m['n'] += 1
    m['nc'] += len(codes)
    m['cov'] += len(codes) / 49.0
    if sp in codes:
        m['h'] += 1; m['ret'] += 46.0 / len(codes) - 1.0
    else:
        m['ret'] -= 1.0
def rep(m, tag):
    n = m['n']; cov = m['cov'] / n
    rate = m['h'] / n
    z = (rate - cov) * math.sqrt(n / (cov * (1 - cov)))
    print('%-22s n=%d 中%.2f%% 覆盖%.2f%% 超额%+.2f z=%+.2f 均%.1f码 每元%+.2f%%'
          % (tag, n, 100 * rate, 100 * cov, 100 * (rate - cov), z, m['nc'] / n, 100 * m['ret'] / n))
    return rate, cov, z, m['ret'] / n

V1, V2, V3 = mk(), mk(), mk()
COMB = [set(c) for c in combinations(Z26, 6)]
for t in range(12, N):
    pool, ex = build_pool(t)
    ps = set(pool); y = recs[t]['y']; sp = recs[t]['sp']
    zc = {z: [n for n in range(1, 50) if zod(n, y) == z] for z in Z26}
    tot = {z: len(zc[z]) for z in Z26}
    cnt = {z: sum(1 for n in zc[z] if n in ps) for z in Z26}
    # ① 池内码数前 6（平码时少码肖优先）
    t1 = sorted(Z26, key=lambda z: (-cnt[z], tot[z], z))[:6]
    add(V1, sorted(n for z in t1 for n in zc[z] if n in ps), sp)
    # ② 与池交集最大的 6 肖（并列时取总码数少的）
    best = max(COMB, key=lambda S: (sum(cnt[z] for z in S), -sum(tot[z] for z in S)))
    add(V2, sorted(n for z in best for n in zc[z] if n in ps), sp)
    # ③ 池内码数 >=3 的肖，若多于 6 取码数最高 6，少于 6 补到 6
    b3 = [z for z in Z26 if cnt[z] >= 3]
    if len(b3) > 6: b3 = sorted(b3, key=lambda z: (-cnt[z], tot[z], z))[:6]
    else:
        extra = [z for z in sorted(Z26, key=lambda z: (-cnt[z], tot[z], z)) if z not in b3]
        b3 += extra[:6 - len(b3)]
    add(V3, sorted(n for z in b3 for n in zc[z] if n in ps), sp)

print('=== 三种取法（每期只用当期之前的历史）===')
rep(V1, '①池内码数前6')
rep(V2, '②与池交集最大')
rep(V3, '③池内码数≥3')
print('池命中(38码): %.2f%%' % (100 * sum(1 for t in range(12,N) if recs[t]['sp'] in set(build_pool(t)[0])) / (N-12)))
