# -*- coding: utf-8 -*-
"""1) 命中率随肖数梯度 2) 混合打分能否把 6/9 肖推更高"""
import json, math
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
exec(open('num_model.py').read().split("# ---------------- 切分")[0])

N = len(rows)
ORDER = ['鼠', '牛', '虎', '兔', '龙', '蛇', '马', '羊', '猴', '鸡', '狗', '猪']
IX = {z: i for i, z in enumerate(ORDER)}
CMc = [codes_map(l) for l in lys]

P = np.zeros((N, 12))
ok = np.zeros(N, bool)
ps = sorted(set(T.tolist()))
lo = 10
while lo <= ps[-1]:
    hi = min(lo + 49, ps[-1])
    trm, tem = T < lo, (T >= lo) & (T <= hi)
    if trm.sum() >= 240:
        m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000, C=0.5))
        m.fit(X[trm], y[trm])
        pr = m.predict_proba(X[tem])[:, 1]
        for t in sorted(set(T[tem].tolist())):
            P[t] = pr[np.where(T[tem] == t)[0]]
        ok[sorted(set(T[tem].tolist()))] = True
    lo += 50

# 生肖热度票数（三法名次和）
trans = np.zeros((12, 12))
heat = []
for t in range(N):
    heat.append({'h10': np.array([pref[i][t] - pref[i][max(0, t - 10)] for i in range(12)], float),
                 'h30': np.array([pref[i][t] - pref[i][max(0, t - 30)] for i in range(12)], float),
                 'tr': trans[IX[zods[t - 1]] if t >= 1 else 0].copy()})
    if t >= 1:
        trans[IX[zods[t - 1]]][IX[zods[t]]] += 1


def rkc(a):
    return np.argsort(np.argsort(-a, kind='stable')).astype(float)


VT = np.array([rkc(heat[t]['h10']) + rkc(heat[t]['h30']) + rkc(heat[t]['tr']) for t in range(N)])


def codes_at(t, zs):
    return sorted(sum([CMc[t][z] for z in zs], []))


def ev(ts, k, lam=0.0, tag='', quiet=False):
    n = h = 0
    nc = 0
    ret = 0.0
    for t in ts:
        sc = (P[t] - P[t].mean()) / (P[t].std() + 1e-9) - lam * (VT[t] - VT[t].mean()) / (VT[t].std() + 1e-9)
        zs = [ORDER[i] for i in np.argsort(-sc)[:k]]
        codes = codes_at(t, zs)
        nc += len(codes)
        if nums[t] in set(codes):
            h += 1
            ret += 46.0 / len(codes) - 1.0
        else:
            ret -= 1.0
        n += 1
    rate, avgc = h / n, nc / n
    cov = avgc / 49
    z = (rate - cov) * math.sqrt(n / (cov * (1 - cov))) if 0 < cov < 1 else 0
    r = ret / n
    if not quiet:
        print('%s k=%2d λ=%.1f n=%4d 中%5.2f%% 均%4.1f码 覆盖%5.2f%% 超额%+5.2f z%+5.2f 每元%+6.2f%%'
              % (tag, k, lam, n, 100 * rate, avgc, 100 * cov, 100 * (rate - cov), z, 100 * r))
    return dict(k=k, lam=lam, n=n, h=h, rate=rate, nc=avgc, cov=cov, z=z, ret=r)


TS = [t for t in range(100, N) if ok[t]]
SEL = [t for t in TS if t < 1500]
HOLD = [t for t in TS if t >= 1500]
print('=== 命中率梯度（纯 LR 概率排序）===')
lad = [ev(TS, k, 0.0) for k in range(6, 12)]
print('\n=== 混合投票惩罚 λ 扫描（选段 100-1499 定 λ）===')
best = {}
for k in (6, 7, 9):
    for lam in (0.0, 0.3, 0.6, 1.0):
        a = ev(SEL, k, lam, quiet=True)
        b = ev(HOLD, k, lam, quiet=True)
        print('k=%2d λ=%.1f 选段 中%5.2f%% 超额%+5.2f | 留出 中%5.2f%% 超额%+5.2f 每元%+6.2f%%'
              % (k, lam, 100 * a['rate'], 100 * (a['rate'] - a['cov']), 100 * b['rate'],
                 100 * (b['rate'] - b['cov']), 100 * b['ret']))
        key = k
        if key not in best or (a['rate'] - a['cov']) > best[key][1]:
            best[key] = (lam, a['rate'] - a['cov'])
print('\n按选段选 λ：', {k: (v[0], round(100 * v[1], 2)) for k, v in best.items()})
print('\n=== 定稿（按选段 λ）全段 ===')
fin = []
for k, v in best.items():
    fin.append(ev(TS, k, v[0], '全段'))
print('\n=== 近 500 期 ===')
for k, v in best.items():
    ev([t for t in TS if t >= N - 500], k, v[0], '近500')

json.dump(dict(lad=lad, best={str(k): v[0] for k, v in best.items()},
               fin=fin), open('zod_ladder2.json', 'w'), ensure_ascii=False)
print('写 zod_ladder2.json')
