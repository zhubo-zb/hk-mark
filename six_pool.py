# -*- coding: utf-8 -*-
"""借鉴 38 码池（三法投票排除 11 码）来出六肖：每期算 12 肖在 38 码池里还剩几个码，取剩得最多的 6 肖"""
import json, math
from collections import Counter
src = open('pool1.py').read().split('# ---- 统计 ----')[0]
exec(src)

N = len(recs)
rows = []
for t in range(12, N):
    pool, ex = build_pool(t)
    ps = set(pool)
    y = recs[t]['y']
    cnt = {z: 0 for z in Z26}
    tot = {z: 0 for z in Z26}
    for n in range(1, 50):
        z = zod(n, y)
        tot[z] += 1
        if n in ps: cnt[z] += 1
    # 排序：池内码数降序；同码数时按该肖池内码之和升序（少码肖优先，避免 5 码马虚高）
    rank = sorted(Z26, key=lambda z: (-cnt[z], tot[z], z))
    top6 = rank[:6]
    codes = sorted(n for n in range(1, 50) if zod(n, y) in top6 and n in ps)
    six_pool = set(top6)
    rows.append(dict(t=t, p=recs[t]['p'], d=recs[t]['d'], six=top6, codes=codes,
                     sn=recs[t]['sp'], sz=recs[t]['sz'],
                     hit=recs[t]['sp'] in set(codes), cnt=cnt,
                     nc5=sum(1 for z in Z26 if cnt[z] >= 3),
                     pool_hit=recs[t]['sp'] in ps))

def stats(sub, tag):
    n = len(sub)
    h = sum(1 for r in sub if r['hit'])
    cov = sum(len(r['codes']) for r in sub) / (49 * n)
    z = (h / n - cov) * math.sqrt(n / (cov * (1 - cov)))
    ret = sum(46.0 / len(r['codes']) - 1.0 if r['hit'] else -1.0 for r in sub) / n
    print('%-12s n=%d 中%.2f%% 覆盖%.2f%% 超额%+.2f z=%+.2f 均%.1f码 每元%+.2f%%'
          % (tag, n, 100 * h / n, 100 * cov, 100 * (h / n - cov), z,
             sum(len(r['codes']) for r in sub) / n, 100 * ret))
    return h / n, cov, z, ret

print('=== 38 码池 → 六肖 ===')
stats(rows, '全段')
print('池内码数>=3 的肖个数分布:', Counter(r['nc5'] for r in rows))
print('六肖码数分布:', Counter(len(r['codes']) for r in rows))
print('第 6/7 名码数打平的比例: %.1f%%' % (100 * sum(1 for r in rows if sorted(r['cnt'].values(), reverse=True)[5] == sorted(r['cnt'].values(), reverse=True)[6]) / len(rows)))
print()
for a, b in [(12, 600), (600, 1100), (1100, 1500), (1500, 1900), (1900, 2200), (2200, N)]:
    sub = [r for r in rows if a <= r['t'] < b]
    if sub: stats(sub, '%d-%d' % (a, b - 1))
print()
for y in range(2020, 2027):
    sub = [r for r in rows if int(r['d'][:4]) == y]
    if sub: stats(sub, '年%d' % y)
json.dump(rows, open('six_pool.json', 'w'), ensure_ascii=False)
print('写 six_pool.json')
