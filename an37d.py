# -*- coding: utf-8 -*-
import json, numpy as np
R = [x for x in json.load(open('final9.json'))['recs'] if 'c' in x and 'sn' in x]
N = len(R); sn = np.array([x['sn'] for x in R], int)
def rc(n): return (n - 1) % 12 + 1, (n - 1) // 12 + 1
r_ = np.array([rc(n)[0] for n in range(50)]); q_ = np.array([rc(n)[1] for n in range(50)])
P0 = 0.0216; AL = 25.0
def dist(a, b):
    ra, qa = rc(a); rb, qb = rc(b)
    return max(min(abs(ra - rb), 12 - abs(ra - rb)), abs(qa - qb))
DD = np.array([[dist(a, b) for b in range(50)] for a in range(50)])
pools = [np.array(R[i]['c']) for i in range(1, N)]; sns = sn[1:]
rng = np.random.default_rng(20261213)
res = []
for t in range(400):
    h = 0
    for p, y in zip(pools, sns):
        ncut = len(p) - 34
        cut = rng.choice(p, ncut, replace=False)
        h += int((y in p) and (y not in cut))
    res.append(h / len(pools) * 100)
res = np.array(res)
print(f'随机砍3: 中位 {np.median(res):.2f}%  95%区间 [{np.percentile(res,2.5):.2f},{np.percentile(res,97.5):.2f}] 最大 {res.max():.2f}%')
print(f'实测 73.22% → 分位 {(res<73.22).mean()*100:.1f}%')

# 复现每期砍码，记录 only37
k_n = np.zeros(50); h_n = np.zeros(50); k_r = np.zeros(13); h_r = np.zeros(13)
k_q = np.zeros(6); h_q = np.zeros(6); k_d = np.zeros(8); h_d = np.zeros(8)
rows = []
for i in range(1, N):
    pool = np.array(R[i]['c']); prev = sn[i - 1]; y = sn[i]
    rr = r_[pool]; qq = q_[pool]; dd = DD[prev][pool]
    sc = (0.5 * ((h_n + AL * P0) / (k_n + AL))[pool] + 0.2 * ((h_r + AL * P0) / (k_r + AL))[rr]
          + 0.2 * ((h_q + AL * P0) / (k_q + AL))[qq] + 0.1 * ((h_d + AL * P0) / (k_d + AL))[dd])
    order = np.argsort(-sc, kind='stable')
    ncut = len(pool) - 34
    cut = pool[order[::-1][:ncut]]
    rows.append(dict(p=int(R[i]['p']), d=R[i]['d'], y=int(y), cut=[int(v) for v in cut],
                     hit=int(y in pool and y not in cut)))
    k_n[pool] += 1; h_r[rr] += 1; h_q[qq] += 1; h_d[dd] += 1
    k_r[rr] += 1; k_q[qq] += 1; k_d[dd] += 1
    h_n[y] += int(y in pool)

o37 = [x for x in rows if x['d'].startswith('2026') and x['cut'] and x['y'] in x['cut']]
print(f'\n2026 年 only37 共 {len(o37)} 期')
from collections import Counter
cc = Counter()
for x in o37: cc[x['y']] += 1
print('2026 被砍后开出的号：', dict(cc.most_common()))
print('\n2026-03 明细：')
for x in o37:
    if x['d'].startswith('2026-03'):
        print(f"  第{x['p']}期 {x['d']} 特{x['y']:02d}  砍掉 {x['cut']}")
print('\n全部 only37（2026）期号：', [x['p'] for x in o37])
# 3月 37 码未中的期
m37 = [x for x in rows if x['d'].startswith('2026-03')]
print(f'\n2026-03 共 {len(m37)} 期，37池中 {sum(1 for x in m37 if x["y"] not in x["cut"])} ... 34中 {sum(x["hit"] for x in m37)}')
F = json.load(open('final9.json'))
print('\nnext9 codes', F['next9']['codes'])
print('next9 zs', F['next9']['zs'])
