# -*- coding: utf-8 -*-
"""9 肖 v5：号码级特征扩充（波色/大小/单双/合数/遗漏/平码频率/尾与生肖近频），
join 已有 dump，再训练号码级模型 → 生肖聚合 top9。
"""
import json

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

Z = ['马', '蛇', '龙', '兔', '虎', '牛', '鼠', '猪', '狗', '鸡', '猴', '羊']
RED = {1,2,7,8,12,13,18,19,23,24,29,30,34,35,40,45,46}
BLUE = {3,4,9,10,14,15,20,25,26,31,36,37,41,42,47,48}
FEATS = ['tail', 'seg', 'tq', 'zq', 'qv', 'd0', 'dh', 'last', 'pn', 'hkn',
         'wave', 'big', 'odd', 'hsh', 'omnum', 'pm10', 'pm30', 'tf10', 'zf10', 'dfp', 'zw']

ao = sorted(json.load(open('ao_draws.json', encoding='utf-8')), key=lambda r: (r['date'], int(r['period'])))
dates = [str(r['date']) for r in ao]
sp = [int(r['sp']) for r in ao]
nums = [list(r['nums']) for r in ao]

# 滚动派生
omnum = {c: 0 for c in range(1, 50)}
pm10 = {c: 0 for c in range(1, 50)}
pm30 = {c: 0 for c in range(1, 50)}
tf10, zf10 = {t: 0 for t in range(10)}, {z: 0 for z in Z}
derived = {}
for i in range(len(ao)):
    year = int(dates[i][:4])
    off = ((2026 - year) % 12 + 12) % 12
    rows = []
    for c in range(1, 50):
        t = c % 10
        z = Z[(((c - 1) % 12) + off) % 12]
        rows.append([1 if c in RED else (2 if c in BLUE else 0),
                     1 if c >= 25 else 0, c % 2, (c // 10) + (c % 10),
                     min(omnum[c], 999), pm10[c], pm30[c], tf10[t], zf10[z],
                     min((c - sp[i - 1]) % 49 if i else 25, 49), zf10[z]])
    derived[dates[i]] = np.array(rows, dtype=np.float32)
    # 更新计数（用本期结果）
    for c in range(1, 50):
        omnum[c] += 1
    omnum[sp[i]] = 0
    for c in nums[i]:
        pm10[c] += 1
        pm30[c] += 1
    for j in range(len(ao) - 30, i + 1):
        pass
    t = sp[i] % 10
    tf10[t] += 1
    z = Z[(((sp[i] - 1) % 12) + off) % 12]
    zf10[z] += 1
    # 简单滚动：每 10/30 期把窗口外的计数清掉用重算（这里用轻量衰减近似）
    if i % 10 == 9:
        for c in range(1, 50):
            pm10[c] = sum(1 for j in range(max(0, i - 9), i + 1) for c2 in nums[j] if c2 == c)
    if i % 30 == 29:
        for c in range(1, 50):
            pm30[c] = sum(1 for j in range(max(0, i - 29), i + 1) for c2 in nums[j] if c2 == c)
        tf10 = {k: sum(1 for j in range(max(0, i - 9), i + 1) if sp[j] % 10 == k) for k in range(10)}
        zf10 = {q: sum(1 for j in range(max(0, i - 9), i + 1)
                       if Z[(((sp[j] - 1) % 12) + ((2026 - int(dates[j][:4])) % 12 + 12) % 12) % 12] == q)
                for q in Z}

d = json.load(open('/tmp/dump38.json', encoding='utf-8'))
periods = sorted({x['d'] for x in d})
periods = [x for x in periods if x in derived]
by = {p: [] for p in periods}
for x in d:
    if x['d'] in by: by[x['d']].append(x)
X_list, Y_list = [], []
for dt in periods:
    base = []
    for x in by[dt]:
        base.append([x[k] for k in ['tail', 'seg', 'tq', 'zq', 'qv', 'd0', 'dh', 'last', 'pn', 'hkn']])
        base[-1].extend(derived[dt][int(x['c']) - 1].tolist())
    X_list.append(np.array(base, dtype=np.float32))
    Y_list.append(np.array([x['hit'] for x in by[dt]], dtype=np.int8))
X_all = np.concatenate(X_list)
y_all = np.concatenate(Y_list)
print('样本', X_all.shape, '特征', len(FEATS))

idx, cur = {}, 0
for dt in periods:
    idx[dt] = (cur, cur + len(by[dt]))
    cur += len(by[dt])

START, STEP = 400, 100
hit = tot = s_hit2 = t2_hit = 0
py = {}
for ti, dt in enumerate(periods):
    if ti < START:
        continue
    if (ti - START) % STEP == 0:
        a, b = 0, idx[dt][0]
        m = HistGradientBoostingClassifier(max_iter=150, learning_rate=0.08, max_depth=5,
                                           min_samples_leaf=40, l2_regularization=0.5,
                                           random_state=7)
        m.fit(X_all[a:b], y_all[a:b])
    s0, s1 = idx[dt]
    p = m.predict_proba(X_all[s0:s1])[:, 1]
    year = int(dt[:4])
    off = ((2026 - year) % 12 + 12) % 12
    bag = {}
    act = None
    for k, x in enumerate(by[dt]):
        s = Z[(((x['c'] - 1) % 12) + off) % 12]
        bag.setdefault(s, []).append(float(p[k]))
        if x['hit']:
            act = s
    for mode in ('sum', 'max', 'top2'):
        sc = {'sum': {s: sum(v) for s, v in bag.items()},
              'max': {s: max(v) for s, v in bag.items()},
              'top2': {s: sum(sorted(v)[-2:]) for s, v in bag.items()}}[mode]
        order = sorted(sc, key=lambda s: -sc[s])[:9]
        ok = act in order
        if mode == 'sum':
            hit += ok
            t = py.setdefault(year, [0, 0])
            t[0] += ok
            t[1] += 1
        elif mode == 'max':
            s_hit2 += ok
        elif mode == 'top2':
            t2_hit += ok
    tot += 1

print('v5 sum  %.2f%% (%d/%d)' % (hit * 100.0 / tot, hit, tot))
print('v5 max  %.2f%% (%d/%d)' % (s_hit2 * 100.0 / tot, s_hit2, tot))
print('v5 top2 %.2f%% (%d/%d)' % (t2_hit * 100.0 / tot, t2_hit, tot))
for y in sorted(py):
    a, b = py[y]
    print('  %d: %d/%d = %.2f%%' % (y, a, b, a * 100.0 / b))
