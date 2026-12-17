# -*- coding: utf-8 -*-
"""9 肖 v18：跨日/跨彩对位。
A. 统计检验：港彩（周二/四/六开）前一日特肖·特尾 → 澳彩当天特肖/特尾，是否高于随机。
B. 把这些对位量做成号码级特征，重训 9 肖，看是否提升。
"""
import datetime
import json
from collections import Counter

import numpy as np
from scipy.stats import chi2_contingency
from sklearn.ensemble import HistGradientBoostingClassifier

Z = ['马', '蛇', '龙', '兔', '虎', '牛', '鼠', '猪', '狗', '鸡', '猴', '羊']


def off(y):
    return ((2026 - y) % 12 + 12) % 12


def zod(n, y):
    return Z[((n - 1) % 12 + off(y)) % 12]


def norm(s):
    s = str(s).replace('/', '-').strip()
    return s[:10] if len(s) >= 10 else s


hk = {norm(r['date']): r for r in json.load(open('hk_draws.json', encoding='utf-8'))}
ao = sorted([dict(r, date=norm(r['date'])) for r in json.load(open('ao_draws.json', encoding='utf-8'))],
            key=lambda r: r['date'])
ao_by = {r['date']: r for r in ao}
dates = [r['date'] for r in ao if r['date'] >= '2021-01-01']
wk = lambda d: datetime.date(*map(int, d.split('-'))).weekday()
shift = lambda d, k: (datetime.date(*map(int, d.split('-')))).__add__(datetime.timedelta(days=k)).isoformat()

# ---------- A 统计检验 ----------
rows = []
for d in dates:
    y = int(d[:4])
    p1, p2, p3 = shift(d, -1), shift(d, -2), shift(d, -3)
    hkp = hk.get(p1) or hk.get(p2)
    rows.append(dict(d=d, wk=wk(d), ys=y, z=zod(int(ao_by[d]['sp']), y), t=int(ao_by[d]['sp']) % 10,
                     hkp=None if hkp is None else zod(int(hkp['sp']), int(norm(hkp['date'])[:4])),
                     hkt=None if hkp is None else int(hkp['sp']) % 10,
                     pz=zod(int(ao_by[p1]['sp']), int(p1[:4])) if p1 in ao_by else None,
                     pt=int(ao_by[p1]['sp']) % 10 if p1 in ao_by else None))
R = [r for r in rows if r['hkp']]

print('=== A. 命中率对比（随机基准：同肖 8.33%、同尾 10.00%）')
same_z = sum(1 for r in R if r['hkp'] == r['z'])
same_t = sum(1 for r in R if r['hkt'] == r['t'])
print('港彩前一日特肖 = 澳彩当天特肖：%d/%d = %.2f%%' % (same_z, len(R), same_z * 100.0 / len(R)))
print('港彩前一日特尾 = 澳彩当天特尾：%d/%d = %.2f%%' % (same_t, len(R), same_t * 100.0 / len(R)))
R2 = [r for r in rows if r['pz']]
print('澳彩前一日特肖 = 当天：%d/%d = %.2f%%' % (sum(1 for r in R2 if r['pz'] == r['z']), len(R2),
                                             sum(1 for r in R2 if r['pz'] == r['z']) * 100.0 / len(R2)))
print('澳彩前一日特尾 = 当天：%d/%d = %.2f%%' % (sum(1 for r in R2 if r['pt'] == r['t']), len(R2),
                                             sum(1 for r in R2 if r['pt'] == r['t']) * 100.0 / len(R2)))

# 卡方：港彩前日特肖 → 澳彩当天特肖
tab = np.zeros((12, 12))
for r in R:
    tab[Z.index(r['hkp']), Z.index(r['z'])] += 1
chi = chi2_contingency(tab)
print('\n港彩前肖 12×12 卡方：chi2=%.2f  p=%.4f  dof=%d' % (chi[0], chi[1], chi[2]))
tab2 = np.zeros((10, 12))
for r in R:
    tab2[r['hkt'], Z.index(r['z'])] += 1
chi2_ = chi2_contingency(tab2)
print('港彩前尾 10×12 卡方：chi2=%.2f  p=%.4f' % (chi2_[0], chi2_[1]))
# 星期 × 前日特尾 → 当天特尾
tab3 = np.zeros((7 * 10, 10))
for r in R2:
    if r['pt'] is not None:
        tab3[r['wk'] * 10 + r['pt'], r['t']] += 1
chi3 = chi2_contingency(tab3)
print('（星期，前日尾）× 当天尾 卡方：chi2=%.2f  p=%.4f  dof=%d' % (chi3[0], chi3[1], chi3[2]))

# ---------- B 加特征重训 ----------
d = json.load(open('/tmp/dump38.json', encoding='utf-8'))
periods = sorted({x['d'] for x in d})
by = {}
for x in d:
    by.setdefault(x['d'], []).append(x)
idx, cur = {}, 0
for dt in periods:
    idx[dt] = (cur, cur + len(by[dt]))
    cur += len(by[dt])

FE = ['tail', 'seg', 'tq', 'zq', 'qv', 'd0', 'dh', 'last', 'pn', 'hkn']


def lagfeat(dt):
    y = int(dt[:4])
    p1, p2 = shift(dt, -1), shift(dt, -2)
    hkp = hk.get(p1) or hk.get(p2)
    hz = zod(int(hkp['sp']), int(norm(hkp['date'])[:4])) if hkp else None
    ht = int(hkp['sp']) % 10 if hkp else None
    pz = zod(int(ao_by[p1]['sp']), int(p1[:4])) if p1 in ao_by else None
    pt = int(ao_by[p1]['sp']) % 10 if p1 in ao_by else None
    return hz, ht, pz, pt, wk(dt)


LAG = {dt: lagfeat(dt) for dt in periods}

X, Y = [], []
for dt in periods:
    y = int(dt[:4])
    hz, ht, pz, pt, w = LAG[dt]
    for x in by[dt]:
        c = int(x['c'])
        z = zod(c, y)
        zi = Z.index(z)
        row = [float(x[f]) for f in FE]
        row += [
            (zi - Z.index(hz)) % 12 if hz else 6,
            (zi - Z.index(pz)) % 12 if pz else 6,
            1.0 if (ht is not None and c % 10 == ht) else 0.0,
            1.0 if (pt is not None and c % 10 == pt) else 0.0,
            1.0 if hz == z else 0.0,
            1.0 if pz == z else 0.0,
            1.0 if w == 1 else 0.0,   # 周二
            1.0 if w == 3 else 0.0,   # 周四
            1.0 if w == 5 else 0.0,   # 周六
        ]
        X.append(row)
        Y.append(int(x['hit']))

X = np.array(X, dtype=np.float32)
Y = np.array(Y, dtype=np.int8)
print('\n特征数', X.shape)

START, STEP = 400, 100
hit = tot = 0
per = {}
for ti in range(START, len(periods)):
    dt = periods[ti]
    if (ti - START) % STEP == 0:
        m = HistGradientBoostingClassifier(max_iter=150, learning_rate=0.08, max_depth=5,
                                           min_samples_leaf=40, l2_regularization=0.5, random_state=7)
        m.fit(X[:idx[dt][0]], Y[:idx[dt][0]])
    s0, s1 = idx[dt]
    p = m.predict_proba(X[s0:s1])[:, 1]
    y = int(dt[:4])
    off_ = off(y)
    bag, act = {}, None
    for k, x in enumerate(by[dt]):
        s = Z[(((x['c'] - 1) % 12) + off_) % 12]
        bag.setdefault(s, []).append(float(p[k]))
        if int(x['hit']):
            act = s
    mx = np.array([max(bag[s]) for s in sorted(bag)])
    su = np.array([sum(bag[s]) for s in sorted(bag)])


    def zn(v):
        return (v - v.mean()) / (v.std() + 1e-9)

    sc = 0.20 * zn(mx) + 0.48 * zn(su)
    order = [sorted(bag)[j] for j in np.argsort(-sc)[:9]]
    ok = act in order
    hit += ok
    tot += 1
    q = per.setdefault(y, [0, 0])
    q[0] += ok
    q[1] += 1
print('v18（含港彩/前日/星期对位特征）top9 = %d/%d = %.2f%%' % (hit, tot, hit * 100.0 / tot))
for y in sorted(per):
    a, b = per[y]
    print('  %d: %d/%d = %.2f%%' % (y, a, b, a * 100.0 / b))
