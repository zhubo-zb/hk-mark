# -*- coding: utf-8 -*-
"""9 肖每日刷新：把待开期（38 引擎 dump 里最后一天）的号码级概率补进缓存，
再按现行聚合参数生成 9x.json，保证页面上的 9 肖跟着期号走。

用法：PYTHONUTF8=1 python3 refresh9x.py
依赖：/tmp/dump38.json（由 auto28 里 gen38m.py 带 DUMP 生成）、preds9x_100.npz
"""
import json
import os

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

Z = ['马', '蛇', '龙', '兔', '虎', '牛', '鼠', '猪', '狗', '鸡', '猴', '羊']
FEATS = ['tail', 'seg', 'tq', 'zq', 'qv', 'd0', 'dh', 'last', 'pn', 'hkn']
A, W = 0.20, 0.05
NPZ = 'preds9x_100.npz'
DUMP = os.environ.get('DUMP', '/tmp/dump38.json')

ao = sorted(json.load(open('ao_draws.json', encoding='utf-8')), key=lambda r: (r['date'], int(r['period'])))
dates = [str(r['date']) for r in ao]
drawn = set(dates)


def offset(y):
    return ((2026 - y) % 12 + 12) % 12


def zod(n, y):
    return Z[((n - 1) % 12 + offset(y)) % 12]


sp = [int(r['sp']) for r in ao]
SY = [zod(sp[i], int(dates[i][:4])) for i in range(len(ao))]

dump = json.load(open(DUMP, encoding='utf-8'))
by = {}
for x in dump:
    by.setdefault(x['d'], []).append(x)
periods = sorted(by)
pend_date = [d for d in periods if d not in drawn]
pend_date = pend_date[-1] if pend_date else None
if pend_date is None:
    raise SystemExit('dump 里没有待开日期，无法生成下期 9 肖')

# ---- 1 补缓存：待开日期的 49 个号码概率，用全部已开数据训练一次模型预测
preds = {k: v for k, v in np.load(NPZ).items()} if os.path.exists(NPZ) else {}
miss = [d for d in periods if d not in preds and d not in drawn]  # 只补待开期，历史缺失不回填（避免用未来数据训练造成虚高）
if miss:
    tr = [x for x in dump if x['d'] in drawn]
    X = np.array([[x[k] for k in FEATS] for x in tr], dtype=np.float32)
    y = np.array([x['hit'] for x in tr], dtype=np.int8)
    m = HistGradientBoostingClassifier(max_iter=150, learning_rate=0.08, max_depth=5,
                                       min_samples_leaf=40, l2_regularization=0.5,
                                       random_state=7)
    m.fit(X, y)
    for d in miss:
        rows = by[d]
        preds[d] = m.predict_proba(np.array([[x[k] for k in FEATS] for x in rows], dtype=np.float32))[:, 1]
    np.savez_compressed(NPZ, **preds)
    print('补缓存 %d 天：%s' % (len(miss), ','.join(miss)))

# ---- 2 逐期回放（只用已开日期）+ 待开期打分
ao_idx = {dt: i for i, dt in enumerate(dates)}


def zn(v):
    m, sd = v.mean(), v.std()
    return (v - m) / sd if sd > 1e-9 else np.zeros_like(v)


def zodiac_nums(off):
    m = {s: [] for s in Z}
    for c in range(1, 50):
        m[Z[(((c - 1) % 12) + off) % 12]].append(c)
    return m


def score(rows, p, om, zf, y):
    off = offset(y)
    bag = {}
    act = None
    for k, x in enumerate(rows):
        s = Z[(((x['c'] - 1) % 12) + off) % 12]
        bag.setdefault(s, []).append(float(p[k]))
        if x['hit']:
            act = s
    mx = zn(np.array([max(bag.get(s, [0])) for s in Z]))
    su = zn(np.array([sum(bag.get(s, [])) for s in Z]))
    omv = zn(np.array([float(om[s]) for s in Z]))
    sc = A * mx + (1 - A) * su * 0.6 + W * omv
    order = [Z[k] for k in np.argsort(-sc)[:9]]
    return order, act


hist = []
hit = tot = 0
for dt in [d for d in periods if d in drawn and d >= '2021-11-08' and d in preds]:
    i = ao_idx[dt]
    om = {}
    for s in Z:
        k2, j = 0, i - 1
        while j >= 0 and SY[j] != s:
            k2 += 1
            j -= 1
        om[s] = k2
    zf = {s: 0 for s in Z}
    for j in range(max(0, i - 10), i):
        zf[SY[j]] += 1
    order, act = score(by[dt], preds[dt], om, zf, int(dt[:4]))
    if act is not None:
        hit += act in order
        tot += 1
    hist.append([dt, int(by[dt][0]['p']), sp[i], act or '', ' '.join(order),
                 1 if (act and act in order) else 0])

# 待开期：遗漏按全历史算，zf 无信息置 0
om = {}
for s in Z:
    k2, j = 0, len(SY) - 1
    while j >= 0 and SY[j] != s:
        k2 += 1
        j -= 1
    om[s] = k2
order, _ = score(by[pend_date], preds[pend_date], om, {s: 0 for s in Z}, int(pend_date[:4]))
pno = int(by[pend_date][0]['p'])

data = dict(meta=dict(n=tot, hit=hit, rate=round(hit * 100.0 / max(1, tot), 2),
                      a=A, w=W, asof=pend_date, label='号码级模型→生肖聚合 top9'),
            next=dict(p=pno, date=pend_date, list=order,
                      nums=[c for s in order for c in zodiac_nums(offset(int(pend_date[:4])))[s]],
                      byz={s: zodiac_nums(offset(int(pend_date[:4])))[s] for s in order}),
            hist=hist)
json.dump(data, open('9x.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('9 肖回测：%d/%d = %.2f%%' % (hit, tot, hit * 100.0 / max(1, tot)))
print('待开 %s 第%d期 → %s' % (pend_date, pno, '、'.join(order)))
print('覆盖号码 %d 个' % len(data['next']['nums']))
