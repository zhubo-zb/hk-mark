# -*- coding: utf-8 -*-
"""9 肖 v4：号码级模型的聚合方式扫描 + 训练步长对比。
预测概率缓存到 preds9x_<step>.npz，避免重复训练。
"""
import json
import os
import sys

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

Z = ['马', '蛇', '龙', '兔', '虎', '牛', '鼠', '猪', '狗', '鸡', '猴', '羊']
FEATS = ['tail', 'seg', 'tq', 'zq', 'qv', 'd0', 'dh', 'last', 'pn', 'hkn']

d = json.load(open('/tmp/dump38.json', encoding='utf-8'))
periods = sorted({x['d'] for x in d})
by = {p: [] for p in periods}
for x in d:
    by[x['d']].append(x)
X_all = np.array([[x[k] for k in FEATS] for x in d], dtype=np.float32)
y_all = np.array([x['hit'] for x in d], dtype=np.int8)
idx, cur = {}, 0
for dt in periods:
    n = len(by[dt])
    idx[dt] = (cur, cur + n)
    cur += n

START = 400


def train_and_pred(step, max_iter=150, depth=5, lr=0.08, decay=False):
    out = {}
    m = None
    for ti, dt in enumerate(periods):
        if ti < START:
            continue
        if (ti - START) % step == 0:
            a, b = idx[periods[0]][0], idx[periods[ti]][0]
            Xs, Ys = X_all[a:b], y_all[a:b]
            m = HistGradientBoostingClassifier(max_iter=max_iter, learning_rate=lr, max_depth=depth,
                                               min_samples_leaf=40, l2_regularization=0.5,
                                               random_state=7)
            m.fit(Xs, Ys, sample_weight=None)
        s0, s1 = idx[dt]
        out[dt] = m.predict_proba(X_all[s0:s1])[:, 1]
    return out


def agg_scores(rows, p, dt, mode):
    year = int(dt[:4])
    off = ((2026 - year) % 12 + 12) % 12
    bag = {}
    for k, x in enumerate(rows):
        s = Z[(((x['c'] - 1) % 12) + off) % 12]
        bag.setdefault(s, []).append(float(p[k]))
    if mode == 'sum':
        return {s: sum(v) for s, v in bag.items()}
    if mode == 'max':
        return {s: max(v) for s, v in bag.items()}
    if mode == 'top2':
        return {s: sum(sorted(v)[-2:]) for s, v in bag.items()}
    if mode == 'top3':
        return {s: sum(sorted(v)[-3:]) for s, v in bag.items()}
    if mode == 'softmax':
        return {s: float(np.log(np.sum(np.exp(np.array(v) * 30.0)) + 1e-12)) for s, v in bag.items()}
    raise SystemExit('bad mode')


def evaluate(preds, mode, k=9, start_date='2021-11-08'):
    hit = tot = 0
    py = {}
    for dt in periods:
        if dt < start_date or dt not in preds:
            continue
        rows = by[dt]
        sc = agg_scores(rows, preds[dt], dt, mode)
        sp = None
        for x in rows:
            if x['hit']:
                y = int(dt[:4])
                off = ((2026 - y) % 12 + 12) % 12
                sp = Z[(((x['c'] - 1) % 12) + off) % 12]
        order = sorted(sc, key=lambda s: -sc[s])[:k]
        ok = sp in order
        hit += ok
        tot += 1
        t = py.setdefault(int(dt[:4]), [0, 0])
        t[0] += ok
        t[1] += 1
    return hit, tot, py


for step in (100, 200, 400):
    f = 'preds9x_%d.npz' % step
    if os.path.exists(f):
        preds = {k: v for k, v in np.load(f).items()}
    else:
        p = train_and_pred(step)
        np.savez_compressed(f, **p)
        preds = p
    print('--- STEP', step)
    for mode in ('sum', 'max', 'top2', 'top3', 'softmax'):
        h, t, py = evaluate(preds, mode)
        print('  %-8s %.2f%% (%d/%d)' % (mode, h * 100.0 / t, h, t))
