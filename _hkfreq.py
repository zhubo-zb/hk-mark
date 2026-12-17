# -*- coding: utf-8 -*-
"""港彩号码频率偏差：分年段卡方 + 前向频率选码命中率"""
import json, numpy as np
from collections import Counter
from scipy import stats

A = json.load(open('hk_all.json', encoding='utf-8'))
A = [r for r in A if r.get('ns') and r.get('numberList')]
A.sort(key=lambda r: (r['lotteryDate'], r['period']))
sp = [int(r['ns']) for r in A]
dt = [r['lotteryDate'] for r in A]


def seg_chi(lo, hi, label):
    idx = [i for i, d in enumerate(dt) if lo <= d < hi]
    n = len(idx)
    if n < 200:
        return
    c = Counter(sp[i] for i in idx)
    arr = np.array([c[k] for k in range(1, 50)], dtype=float)
    e = n / 49
    x = float(np.sum((arr - e) ** 2 / e))
    p = 1 - stats.chi2.cdf(x, 48)
    hi_c = max(range(1, 50), key=lambda k: c[k])
    lo_c = min(range(1, 50), key=lambda k: c[k])
    print(f"{label} n={n:4d} 卡方={x:7.2f} p={p:.4f} 最多{hi_c}({c[hi_c]}次) 最少{lo_c}({c[lo_c]}次) 期望{e:.2f}")


seg_chi('1976-01-01', '2000-01-01', '1976-1999')
seg_chi('2000-01-01', '2013-01-01', '2000-2012')
seg_chi('2013-01-01', '2020-01-01', '2013-2019')
seg_chi('2020-01-01', '2030-01-01', '2020-2026')

H = json.load(open('hk_draws.json', encoding='utf-8'))
H = [r for r in H if r['date'] >= '2000-01-01']
H.sort(key=lambda r: r['date'])
print(f"\n前向频率选码 n={len(H)} {H[0]['date']} ~ {H[-1]['date']}")
cnt = {c: 0 for c in range(1, 50)}
wins = {k: 0 for k in (24, 28, 38)}
for i, r in enumerate(H):
    if i >= 200:
        for k in wins:
            sel = sorted(cnt, key=lambda c: -cnt[c])[:k]
            if r['sp'] in sel:
                wins[k] += 1
    cnt[r['sp']] += 1
n = len(H) - 200
for k in (24, 28, 38):
    print(f"  top{k} 命中 {wins[k]*100/n:.2f}%  ({wins[k]}/{n})  随机基准 {k*100/49:.2f}%")

C = Counter(sp)
for k in (24, 28, 38):
    sel = sorted(C, key=lambda c: -C[c])[:k]
    hh = sum(1 for s in sp if s in sel)
    print(f"  事后最优 top{k} 命中 {hh*100/len(sp):.2f}% (前视，仅参考)")

top = sorted(C, key=lambda c: -C[c])
bot = sorted(C, key=lambda c: C[c])
print('\n全历史频次 top8:', top[:8], [C[c] for c in top[:8]])
print('全历史频次 bot8:', bot[:8], [C[c] for c in bot[:8]])
