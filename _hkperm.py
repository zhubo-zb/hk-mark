# -*- coding: utf-8 -*-
"""港彩前向频率选码的置换检验 + 分段稳定性"""
import json, random
import numpy as np

H = json.load(open('hk_draws.json', encoding='utf-8'))
H = sorted([r for r in H if r['date'] >= '2000-01-01'], key=lambda r: r['date'])
SP = [r['sp'] for r in H]
DT = [r['date'] for r in H]


def fwd(sp, start=200, ks=(24, 28, 38)):
    cnt = {c: 0 for c in range(1, 50)}
    w = {k: 0 for k in ks}
    n = 0
    for i, s in enumerate(sp):
        if i >= start:
            for k in ks:
                sel = sorted(cnt, key=lambda c: -cnt[c])[:k]
                if s in sel:
                    w[k] += 1
            n += 1
        cnt[s] += 1
    return {k: w[k] * 100 / n for k in ks}, n


print('真实序列：')
for label, lo, hi in (('2000-2026', '2000', '9999'), ('2020-2026', '2020', '9999')):
    idx = [i for i, d in enumerate(DT) if d[:4] >= lo and d[:4] <= hi]
    sub = [SP[i] for i in idx]
    r, n = fwd(sub, 200)
    print(f'  {label} n={n}  top24 {r[24]:.2f}%  top28 {r[28]:.2f}%  top38 {r[38]:.2f}%')

print('\n置换 30 次（打乱号码序列，保留频率分布）：')
random.seed(0)
res = {k: [] for k in (24, 28, 38)}
sub = SP[200:]
for _ in range(30):
    p = SP[:200] + random.sample(sub, len(sub))
    r, n = fwd(p, 200)
    for k in res:
        res[k].append(r[k])
for k in (24, 28, 38):
    a = np.array(res[k])
    print(f'  top{k} 置换均值 {a.mean():.2f}%  95%区间 [{np.percentile(a,2.5):.2f}, {np.percentile(a,97.5):.2f}]  max {a.max():.2f}%')
