# -*- coding: utf-8 -*-
"""9 肖 v16：换标签。不再只学「哪个号码是特码」（每期 1 个正样本），
而是学「本期哪 7 个号码会被开出」（6 平码 + 特码），样本效率×7，
再按生肖聚合选 9 肖。"""
import json

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

Z = ['马', '蛇', '龙', '兔', '虎', '牛', '鼠', '猪', '狗', '鸡', '猴', '羊']
FEATS = ['tail', 'seg', 'tq', 'zq', 'qv', 'd0', 'dh', 'last', 'pn', 'hkn']
d = json.load(open('/tmp/dump38.json', encoding='utf-8'))
periods = sorted({x['d'] for x in d})
by = {}
for x in d:
    by.setdefault(x['d'], []).append(x)
X_all = np.array([[x[k] for k in FEATS] for x in d], dtype=np.float32)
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
OPEN = {}      # date -> 开出号码集合（平码+特码）
SPN = {}
for r in ao:
    OPEN[str(r['date'])] = set(int(n) for n in list(r['nums'])) | {int(r['sp'])}
    SPN[str(r['date'])] = int(r['sp'])

# 标签：该号码本期是否被开出（7 个正样本）
y_all = np.zeros(len(d), dtype=np.int8)
for dt in periods:
    if dt not in OPEN:
        continue
    s0, s1 = idx[dt]
    for k, x in enumerate(by[dt]):
        if int(x['c']) in OPEN[dt]:
            y_all[s0 + k] = int(x['hit']) * 3 + 1   # 特码权重 3
print('正样本比例 %.3f' % (y_all > 0).mean())
               
def zn(v):
    m, sd = v.mean(), v.std()
    return (v - m) / sd if sd > 1e-9 else np.zeros_like(v)


START, STEP = 400, 100
H = {}
tot = 0
per = {}
for ti in range(START, len(periods)):
    dt = periods[ti]
    if dt not in ao_idx or dt not in OPEN:
        continue
    if (ti - START) % STEP == 0:
        b = idx[dt][0]
        m = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.06, max_depth=5,
                                           min_samples_leaf=40, l2_regularization=0.5,
                                           class_weight='balanced', random_state=7)
        m.fit(X_all[:b], (y_all[:b] > 0).astype(np.int8))
    s0, s1 = idx[dt]
    p = m.predict_proba(X_all[s0:s1])[:, 1]
    i = ao_idx[dt]
    off = offset(int(dt[:4]))
    bag, act = {}, None
    for k, x in enumerate(by[dt]):
        s = Z[(((x['c'] - 1) % 12) + off) % 12]
        bag.setdefault(s, []).append(float(p[k]))
        if int(x['hit']):
            act = s
    keys = sorted(bag)
    su = zn(np.array([sum(bag[s]) for s in keys]))
    mx = zn(np.array([max(bag[s]) for s in keys]))
    om = []
    for s in keys:
        k2, j = 0, i - 1
        while j >= 0 and SY[j] != s:
            k2 += 1
            j -= 1
        om.append(k2)
    for tag, sc in (('sum', su), ('summax', su + 0.2 * mx),
                    ('suom', su + 0.05 * zn(np.array(om, float))), ('max', mx)):
        order = [keys[j] for j in np.argsort(-sc)[:9]]
        ok = act in order
        H[tag] = H.get(tag, 0) + ok
        if tag == 'sum':
            tot += 1
            q = per.setdefault(int(dt[:4]), [0, 0])
            q[0] += ok
            q[1] += 1
for tag in ('sum', 'summax', 'suom', 'max'):
    v = H.get(tag, 0)
    print('v16 7球标签 %-7s top9 = %d/%d = %.2f%%' % (tag, v, tot, v * 100.0 / tot))
for y in sorted(per):
    a, b = per[y]
    print('  %d: %d/%d = %.2f%%' % (y, a, b, a * 100.0 / b))
