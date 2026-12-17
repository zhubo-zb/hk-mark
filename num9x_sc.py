# -*- coding: utf-8 -*-
"""9 肖 v3：先用「号码级」模型（只用号码自身原始特征，不碰 38 池的 pool/rk）
预测每期 49 个号码的出特概率，再把概率按生肖聚合，取前 9 生肖。
"""
import json

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

Z = ['马', '蛇', '龙', '兔', '虎', '牛', '鼠', '猪', '狗', '鸡', '猴', '羊']
FEATS = ['tail', 'seg', 'tq', 'zq', 'qv', 'd0', 'dh', 'last', 'pn', 'hkn', 'sc']

d = json.load(open('/tmp/dump38.json', encoding='utf-8'))
print('dump 行', len(d), '期', d[0]['p'], d[0]['d'], '->', d[-1]['d'])

# 按期组织
periods = sorted({x['d'] for x in d})
by = {}
for x in d:
    by.setdefault(x['d'], []).append(x)
print('期数', len(periods))

X_all = np.array([[x[k] for k in FEATS] for x in d], dtype=np.float32)
y_all = np.array([x['hit'] for x in d], dtype=np.int8)

# 每期的行索引区间（dump 按期顺序连续）
idx = {}
cur = 0
for dt in periods:
    n = len(by[dt])
    idx[dt] = (cur, cur + n)
    cur += n

START = 400
STEP = 100
hit = tot = 0
_mk = [0, 0]
per_year = {}
for ti, dt in enumerate(periods):
    if ti < START:
        continue
    if (ti - START) % STEP == 0:
        a = idx[periods[0]][0]
        b = idx[periods[ti]][0]
        m = HistGradientBoostingClassifier(max_iter=150, learning_rate=0.08, max_depth=5,
                                           min_samples_leaf=40, l2_regularization=0.5,
                                           random_state=7)
        m.fit(X_all[a:b], y_all[a:b])
    s0, s1 = idx[dt]
    p = m.predict_proba(X_all[s0:s1])[:, 1]
    rows = by[dt]
    year = int(dt[:4])
    off = ((2026 - year) % 12 + 12) % 12
    agg = {}
    for k, x in enumerate(rows):
        s = Z[(((x['c'] - 1) % 12) + off) % 12]
        # 三种聚合：和 / 最大 / top3 和
        agg.setdefault(s, []).append(p[k])
    score_sum = {s: sum(v) for s, v in agg.items()}
    score_max = {s: max(v) for s, v in agg.items()}
    sp = None
    for x in rows:
        if x['hit']:
            sp = Z[(((x['c'] - 1) % 12) + off) % 12]
    for name, sc in (('sum', score_sum), ('max', score_max)):
        order = sorted(sc, key=lambda s: -sc[s])[:9]
        ok = sp in order
        if name == 'sum':
            hit += ok
            dy = per_year.setdefault(year, [0, 0])
            dy[0] += ok
            dy[1] += 1
            tot += 1
        else:
            _mk[0] += ok

print('号码级→生肖 sum 聚合 top9：%d/%d = %.2f%%' % (hit, tot, hit * 100.0 / tot))
print('号码级→生肖 max 聚合 top9：%d/%d = %.2f%%' % (_mk[0], tot, _mk[0] * 100.0 / tot))
for y in sorted(per_year):
    a, b = per_year[y]
    print('  %d: %d/%d = %.2f%%' % (y, a, b, a * 100.0 / b))
