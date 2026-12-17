# -*- coding: utf-8 -*-
"""9 肖 v12：模型容量网格。构建与聚合沿用 num9x/sweep9x2 的口径
（号码级 10 特征 → 生肖 top2 聚合 → 0.20*max + 0.80*0.6*sum + 0.05*遗漏），
STEP=100，只换 HistGB 超参。"""
import json

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

Z = ['马', '蛇', '龙', '兔', '虎', '牛', '鼠', '猪', '狗', '鸡', '猴', '羊']
FEATS = ['tail', 'seg', 'tq', 'zq', 'qv', 'd0', 'dh', 'last', 'pn', 'hkn']
A, W = 0.20, 0.05
d = json.load(open('/tmp/dump38.json', encoding='utf-8'))
periods = sorted({x['d'] for x in d})
by = {}
for x in d:
    by.setdefault(x['d'], []).append(x)

X_all = np.array([[x[k] for k in FEATS] for x in d], dtype=np.float32)
y_all = np.array([x['hit'] for x in d], dtype=np.int8)
idx = {}
cur = 0
for dt in periods:
    n = len(by[dt])
    idx[dt] = (cur, cur + n)
    cur += n

ao = sorted(json.load(open('ao_draws.json', encoding='utf-8')), key=lambda r: (r['date'], int(r['period'])))
dates = [str(r['date']) for r in ao]
ao_idx = {dt: i for i, dt in enumerate(dates)}


def offset(y):
    return ((2026 - y) % 12 + 12) % 12


def zod(n, y):
    return Z[((n - 1) % 12 + offset(y)) % 12]


SY = [zod(int(r['sp']), int(dates[i][:4])) for i, r in enumerate(ao)]


def zn(v):
    m, sd = v.mean(), v.std()
    return (v - m) / sd if sd > 1e-9 else np.zeros_like(v)


START, STEP = 400, 100


def run(params, seeds=(7,)):
    hit = tot = 0
    for ti in range(START, len(periods)):
        dt = periods[ti]
        if dt not in ao_idx or not any(x['hit'] for x in by[dt]):
            continue
        if (ti - START) % STEP == 0:
            a, b = 0, idx[dt][0]
            ms = [HistGradientBoostingClassifier(random_state=sd, **params).fit(X_all[a:b], y_all[a:b]) for sd in seeds]
        s0, s1 = idx[dt]
        p = np.mean([m.predict_proba(X_all[s0:s1])[:, 1] for m in ms], axis=0)
        i = ao_idx[dt]
        off = offset(int(dt[:4]))
        bag = {}
        act = None
        for k, x in enumerate(by[dt]):
            s = Z[(((x['c'] - 1) % 12) + off) % 12]
            bag.setdefault(s, []).append(float(p[k]))
            if x['hit']:
                act = s
        keys = sorted(bag)
        mx = zn(np.array([max(bag[s]) for s in keys]))
        su = zn(np.array([sum(bag[s]) for s in keys]))
        t2 = zn(np.array([sum(sorted(bag[s])[-2:]) for s in keys]))
        om = []
        for s in keys:
            k2, j = 0, i - 1
            while j >= 0 and SY[j] != s:
                k2 += 1
                j -= 1
            om.append(k2)
        om = zn(np.array(om, float))
        sc = A * mx + 0.8 * 0.6 * t2 + W * om
        order = [keys[j] for j in np.argsort(-sc)[:9]]
        hit += act in order
        tot += 1
    return hit, tot


GRID = {
    'base(it150 d5 lr08)': dict(max_iter=150, learning_rate=0.08, max_depth=5, min_samples_leaf=40, l2_regularization=0.5),
    'it400 d5 lr05': dict(max_iter=400, learning_rate=0.05, max_depth=5, min_samples_leaf=40, l2_regularization=0.5),
    'it300 d7 lr05 l2=1': dict(max_iter=300, learning_rate=0.05, max_depth=7, min_samples_leaf=60, l2_regularization=1.0),
    'it300 d3 lr10': dict(max_iter=300, learning_rate=0.10, max_depth=3, min_samples_leaf=25, l2_regularization=0.3),
    'it500 d4 lr03 l2=2': dict(max_iter=500, learning_rate=0.03, max_depth=4, min_samples_leaf=80, l2_regularization=2.0),
}
for name, kw in GRID.items():
    h, t = run(kw)
    print('%-24s %d/%d = %.2f%%' % (name, h, t, h * 100.0 / t), flush=True)
h, t = run(GRID['base(it150 d5 lr08)'], seeds=(7, 17, 27))
print('%-24s %d/%d = %.2f%%' % ('3 seed ensemble', h, t, h * 100.0 / t), flush=True)
