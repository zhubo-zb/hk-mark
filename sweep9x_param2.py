# -*- coding: utf-8 -*-
"""9 肖 v13：多 seed 集成 × 聚合方式 × 模型容量，带分年，看增益是否真实。"""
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
idx, cur = {}, 0
for dt in periods:
    idx[dt] = (cur, cur + len(by[dt]))
    cur += len(by[dt])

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
P = {
    'base': dict(max_iter=150, learning_rate=0.08, max_depth=5, min_samples_leaf=40, l2_regularization=0.5),
    'big': dict(max_iter=500, learning_rate=0.03, max_depth=4, min_samples_leaf=80, l2_regularization=2.0),
    'shallow': dict(max_iter=300, learning_rate=0.10, max_depth=3, min_samples_leaf=25, l2_regularization=0.3),
}
# 缓存每期概率，避免重复训练
cache = {}


def probs(dt, ti, cfg, seed):
    key = (ti, cfg, seed)
    if key in cache:
        return cache[key]
    a = idx[periods[ti - 1]][1] if ti >= START else 0
    b = idx[dt][0]
    m = HistGradientBoostingClassifier(random_state=seed, **P[cfg]).fit(X_all[:b], y_all[:b])
    s0, s1 = idx[dt]
    p = m.predict_proba(X_all[s0:s1])[:, 1]
    cache[key] = p
    return p


def run(cfg, seeds, agg):
    hit = tot = 0
    per = {}
    for ti in range(START, len(periods)):
        dt = periods[ti]
        if dt not in ao_idx or not any(x['hit'] for x in by[dt]):
            continue
        ps = np.mean([probs(dt, ti, cfg, sd) for sd in seeds], axis=0)
        i = ao_idx[dt]
        off = offset(int(dt[:4]))
        bag, act = {}, None
        for k, x in enumerate(by[dt]):
            s = Z[(((x['c'] - 1) % 12) + off) % 12]
            bag.setdefault(s, []).append(float(ps[k]))
            if x['hit']:
                act = s
        keys = sorted(bag)
        mx = zn(np.array([max(bag[s]) for s in keys]))
        su = zn(np.array([sum(bag[s]) for s in keys]))
        t2 = zn(np.array([sum(sorted(bag[s])[-2:]) for s in keys]))
        if agg == 'sum':
            sc = A * mx + 0.8 * 0.6 * su + W * zn(np.array([next(k2 for k2 in [0]) for s in keys], float))
        else:
            sc = A * mx + 0.8 * 0.6 * t2 + W * 0
        # 遗漏项
        om = []
        for s in keys:
            k2, j = 0, i - 1
            while j >= 0 and SY[j] != s:
                k2 += 1
                j -= 1
            om.append(k2)
        sc = sc + W * zn(np.array(om, float))
        order = [keys[j] for j in np.argsort(-sc)[:9]]
        ok = act in order
        hit += ok
        tot += 1
        y = int(dt[:4])
        q = per.setdefault(y, [0, 0])
        q[0] += ok
        q[1] += 1
    return hit, tot, per


CASES = [
    ('base  s1  sum', 'base', (7,), 'sum'),
    ('base  s3  sum', 'base', (7, 17, 27), 'sum'),
    ('big   s1  sum', 'big', (7,), 'sum'),
    ('big   s3  sum', 'big', (7, 17, 27), 'sum'),
    ('shal  s3  sum', 'shallow', (7, 17, 27), 'sum'),
    ('base  s3  t2', 'base', (7, 17, 27), 't2'),
    ('big   s3  t2', 'big', (7, 17, 27), 't2'),
]
for name, cfg, seeds, agg in CASES:
    h, t, per = run(cfg, seeds, agg)
    ys = ' '.join('%d:%.1f' % (y, per[y][0] * 100.0 / per[y][1]) for y in sorted(per))
    print('%-14s %d/%d = %.2f%%   [%s]' % (name, h, t, h * 100.0 / t, ys), flush=True)
