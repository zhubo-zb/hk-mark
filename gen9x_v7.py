# -*- coding: utf-8 -*-
"""9 肖 v7：生肖级 stacking —— 把号码级模型的聚合分（gmax/gsum）作为特征，
再与生肖时序特征联合训练，评估 top9。"""
import json

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

Z = ['马', '蛇', '龙', '兔', '虎', '牛', '鼠', '猪', '狗', '鸡', '猴', '羊']
ao = sorted(json.load(open('ao_draws.json', encoding='utf-8')), key=lambda r: (r['date'], int(r['period'])))
dates = [str(r['date']) for r in ao]


def offset(y):
    return ((2026 - y) % 12 + 12) % 12


def zod(n, y):
    return Z[((n - 1) % 12 + offset(y)) % 12]


sp = [int(r['sp']) for r in ao]
nums = [list(r['nums']) for r in ao]
SY = [zod(sp[i], int(dates[i][:4])) for i in range(len(ao))]
PMZ = [[zod(n, int(dates[i][:4])) for n in nums[i]] for i in range(len(ao))]

hk = json.load(open('hk_draws.json', encoding='utf-8'))
HKMAP = {}
for r in hk:
    ds = str(r['date'])
    HKMAP[ds] = zod(int(r['sp']), int(ds[:4]))

dump = json.load(open('/tmp/dump38.json', encoding='utf-8'))
by = {}
for x in dump:
    by.setdefault(x['d'], []).append(x)
preds = dict(np.load('preds9x_100.npz'))
ao_idx = {dt: i for i, dt in enumerate(dates)}


def zn(v):
    m, sd = v.mean(), v.std()
    return (v - m) / sd if sd > 1e-9 else np.zeros_like(v)


periods = [p for p in sorted(by) if p in preds and p in ao_idx and p >= '2021-11-08']
X, Y, meta = [], [], []
for dt in periods:
    i = ao_idx[dt]
    year = int(dt[:4])
    off = offset(year)
    rows = by[dt]
    bag = {}
    act = None
    for k, x in enumerate(rows):
        s = Z[(((x['c'] - 1) % 12) + off) % 12]
        bag.setdefault(s, []).append(float(preds[dt][k]))
        if x['hit']:
            act = s
    gmax = zn(np.array([max(bag.get(s, [0])) for s in Z]))
    gsum = zn(np.array([sum(bag.get(s, [])) for s in Z]))
    gtop2 = zn(np.array([sum(sorted(bag.get(s, [0]))[-2:]) for s in Z]))
    om = {}
    for s in Z:
        k2, j = 0, i - 1
        while j >= 0 and SY[j] != s:
            k2 += 1
            j -= 1
        om[s] = k2
    c = {w: {s: 0 for s in Z} for w in (3, 5, 10, 30, 60, 120)}
    for w in c:
        for j in range(max(0, i - w), i):
            c[w][SY[j]] += 1
    pm = {w: {s: 0 for s in Z} for w in (5, 20, 60)}
    for w in pm:
        for j in range(max(0, i - w), i):
            for s in PMZ[j]:
                pm[w][s] += 1
    yearhit = {s: 0 for s in Z}
    for j in range(len(SY)):
        if dates[j][:4] == dt[:4] and j < i:
            yearhit[SY[j]] += 1
    prev1 = SY[i - 1] if i >= 1 else None
    prev2 = SY[i - 2] if i >= 2 else None
    prev3 = SY[i - 3] if i >= 3 else None
    ph = int(ao[i]['period']) % 12
    yd = int(dt.replace('-', '')) % 12
    hkz = HKMAP.get(dt)
    for s in Z:
        idx = Z.index(s)
        X.append([
            1.0 if act == s else 0.0,          # 占位（label 另存，这里保留以免错位）
            gmax[idx], gsum[idx], gtop2[idx],
            om[s], c[3][s], c[5][s], c[10][s], c[30][s], c[60][s], c[120][s],
            pm[5][s], pm[20][s], pm[60][s],
            yearhit[s],
            (idx - Z.index(prev1)) % 12 if prev1 else 0,
            (idx - Z.index(prev2)) % 12 if prev2 else 0,
            (idx - Z.index(prev3)) % 12 if prev3 else 0,
            (idx - ph) % 12, (idx - yd) % 12,
            1.0 if hkz == s else 0.0,
        ])
        Y.append(1.0 if act == s else 0.0)
    meta.append((dt, act))

X = np.array(X, dtype=np.float32)
X = np.delete(X, 0, axis=1)
Y = np.array(Y, dtype=np.int8)
print('样本', X.shape)

START, STEP = 200, 100
hit = tot = 0
py = {}
for ti in range(START, len(meta)):
    if (ti - START) % STEP == 0:
        m = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.06, max_depth=4,
                                           min_samples_leaf=30, l2_regularization=0.8,
                                           random_state=11)
        m.fit(X[:ti * 12], Y[:ti * 12])
    p = m.predict_proba(X[ti * 12:(ti + 1) * 12])[:, 1]
    order = np.argsort(-p)[:9]
    act = meta[ti][1]
    ok = act in [Z[k] for k in order]
    hit += ok
    tot += 1
    y = int(meta[ti][0][:4])
    t = py.setdefault(y, [0, 0])
    t[0] += ok
    t[1] += 1
print('v7 stacking top9：%d/%d = %.2f%%' % (hit, tot, hit * 100.0 / tot))
for y in sorted(py):
    a, b = py[y]
    print('  %d: %d/%d = %.2f%%' % (y, a, b, a * 100.0 / b))
