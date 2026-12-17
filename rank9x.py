# -*- coding: utf-8 -*-
"""9 肖 v11：把问题当成排序任务（每期 12 肖为一个 group），用 LightGBM
lambdarank 直接优化 top9 的排序，而不是二分类后再聚合。"""
import json

import lightgbm as lgb
import numpy as np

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
dump = json.load(open('/tmp/dump38.json', encoding='utf-8'))
by = {}
for x in dump:
    by.setdefault(x['d'], []).append(x)
preds = dict(np.load('preds9x_100.npz'))
ao_idx = {dt: i for i, dt in enumerate(dates)}
periods = [p for p in sorted(by) if p in preds and p in ao_idx and p >= '2021-11-08']

hk = json.load(open('hk_draws.json', encoding='utf-8'))
HKMAP = {}
for r in hk:
    ds = str(r['date']).replace('/', '-')
    if len(ds) == 10:
        try:
            HKMAP[ds] = zod(int(r['sp']), int(ds[:4]))
        except Exception:
            pass

FE = ['gmax', 'gsum', 'gtop2', 'gtop3', 'gstd', 'gent', 'gmin', 'gcnt',
      'om', 'c3', 'c5', 'c10', 'c30', 'c60', 'c120',
      'pm5', 'pm20', 'pm60', 'yearhit', 'd_prev1', 'd_prev2', 'd_prev3',
      'ph', 'yd', 'hk', 'rank_om']

X, Y, groups, meta = [], [], [], []
for dt in periods:
    i = ao_idx[dt]
    off = offset(int(dt[:4]))
    bag = {}
    act = None
    for k, x in enumerate(by[dt]):
        s = Z[(((x['c'] - 1) % 12) + off) % 12]
        bag.setdefault(s, []).append(float(preds[dt][k]))
        if x['hit']:
            act = s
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
    yr = {s: 0 for s in Z}
    for j in range(i):
        if dates[j][:4] == dt[:4]:
            yr[SY[j]] += 1
    p1 = SY[i - 1] if i else Z[0]
    p2 = SY[i - 2] if i > 1 else Z[0]
    p3 = SY[i - 3] if i > 2 else Z[0]
    ph = int(ao[i]['period']) % 12
    yd = int(dt.replace('-', '')) % 12
    hkz = HKMAP.get(dt)
    oms = np.array([float(om[s]) for s in Z])
    rank_om = np.argsort(np.argsort(-oms)).astype(float)
    for s in Z:
        idx = Z.index(s)
        v = bag.get(s, [0.0])
        gmax = max(v)
        gsum = sum(v)
        gtop2 = sum(sorted(v)[-2:])
        gtop3 = sum(sorted(v)[-3:])
        gstd = float(np.std(v))
        pr = np.array(v, dtype=np.float64)
        p = pr / pr.sum() if pr.sum() > 0 else np.ones_like(pr) / len(pr)
        gent = float(-(p * np.log(p + 1e-12)).sum())
        X.append([gmax, gsum, gtop2, gtop3, gstd, gent, min(v), len(v),
                  om[s], c[3][s], c[5][s], c[10][s], c[30][s], c[60][s], c[120][s],
                  pm[5][s], pm[20][s], pm[60][s], yr[s],
                  (idx - Z.index(p1)) % 12, (idx - Z.index(p2)) % 12, (idx - Z.index(p3)) % 12,
                  (idx - ph) % 12, (idx - yd) % 12, 1.0 if hkz == s else 0.0, rank_om[idx]])
        Y.append(1 if s == act else 0)
    groups.append(12)
    meta.append((dt, act))

X = np.array(X, dtype=np.float32)
Y = np.array(Y, dtype=np.int32)
print('样本', X.shape, '期数', len(groups))

START, STEP = 200, 100
hit = tot = 0
py = {}
model = None
for ti in range(START, len(meta)):
    if (ti - START) % STEP == 0:
        tr = ti * 12
        model = lgb.LGBMRanker(objective='lambdarank', n_estimators=180, learning_rate=0.05,
                               num_leaves=15, min_child_samples=30, subsample=0.9,
                               colsample_bytree=0.8, reg_lambda=1.0, random_state=13,
                               label_gain=[0, 1], verbose=-1)
        model.fit(X[:tr], Y[:tr], group=groups[:ti])
    p = model.predict(X[ti * 12:(ti + 1) * 12])
    order = np.argsort(-p)[:9]
    ok = meta[ti][1] in [Z[k] for k in order]
    hit += ok
    tot += 1
    y = int(meta[ti][0][:4])
    t = py.setdefault(y, [0, 0])
    t[0] += ok
    t[1] += 1
print('v11 lambdarank top9：%d/%d = %.2f%%' % (hit, tot, hit * 100.0 / tot))
for y in sorted(py):
    a, b = py[y]
    print('  %d: %d/%d = %.2f%%' % (y, a, b, a * 100.0 / b))
