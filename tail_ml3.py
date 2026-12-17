# -*- coding: utf-8 -*-
"""尾层换维度：只用开奖历史本身（池外信号）建模，10 类分类取前 7"""
import json
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import log_loss

DR = json.load(open('ao_draws.json', encoding='utf-8'))
HK = json.load(open('hk_draws.json', encoding='utf-8'))
HKD = {x['date']: x['sp'] for x in HK}
DATES = [x['date'] for x in DR]
N = len(DR)

sp = [x['sp'] for x in DR]
pm = [x['nums'] for x in DR]
per = [x['period'] for x in DR]
wk = []
mon = []
day = []
for x in DR:
    y, m, d = x['date'].split('-')
    import datetime
    wk.append(datetime.date(int(y), int(m), int(d)).weekday())
    mon.append(int(m))
    day.append(int(d))
hk_tail = []
j = 0
for x in DR:
    # 取当日或之前最近的港特尾
    s = HKD.get(x['date'])
    if s is None:
        cand = [k for k in HK if k['date'] <= x['date']]
        s = cand[-1]['sp'] if cand else HK[0]['sp']
    hk_tail.append(s % 10)

# 每期 7 个开奖号（6 平码 + 特码）的尾
allnums = [pm[i] + [sp[i]] for i in range(N)]
tailcnt = []
for i in range(N):
    c = [0] * 10
    for v in allnums[i]:
        c[v % 10] += 1
    tailcnt.append(c)
pmsum = [sum(pm[i]) % 10 for i in range(N)]
pmtailcnt = []
for i in range(N):
    c = [0] * 10
    for v in pm[i]:
        c[v % 10] += 1
    pmtailcnt.append(c)

FEATS = 24


def feat(i, d):
    f = [0.0] * FEATS
    f[0] = 1.0 if i >= 1 and sp[i - 1] % 10 == d else 0.0
    f[1] = 1.0 if i >= 2 and sp[i - 2] % 10 == d else 0.0
    f[2] = 1.0 if i >= 3 and sp[i - 3] % 10 == d else 0.0
    f[3] = 1.0 if per[i] % 10 == d else 0.0
    f[4] = 1.0 if day[i] % 10 == d else 0.0
    f[5] = 1.0 if wk[i] == d % 7 else 0.0
    f[6] = float(pmtailcnt[i][d]) / 6.0
    f[7] = 1.0 if pmsum[i] == d else 0.0
    f[8] = 1.0 if i >= 1 and (sp[i - 1] % 10 + per[i] % 10) % 10 == d else 0.0
    f[9] = 1.0 if (pmsum[i] + per[i] % 10) % 10 == d else 0.0
    for k, w in enumerate((10, 30, 60, 120)):
        lo = max(0, i - w)
        cnt = sum(tailcnt[t][d] for t in range(lo, i))
        f[10 + k] = cnt / (7.0 * max(1, i - lo))
    # 遗漏期数
    miss = 0
    t = i - 1
    while t >= 0 and sp[t] % 10 != d:
        miss += 1
        t -= 1
        if miss > 40:
            break
    f[14] = min(miss, 40) / 40.0
    f[15] = 1.0 if i >= 1 and hk_tail[i - 1] == d else 0.0
    lo = max(0, i - 10)
    f[16] = sum(1 for t in range(lo, i) if hk_tail[t] == d) / 10.0
    f[17] = 1.0 if i >= 1 and hk_tail[i - 1] == sp[i - 1] % 10 else 0.0
    f[18] = 1.0 if mon[i] % 10 == d else 0.0
    c3 = sum(1 for t in range(max(0, i - 3), i) if sp[t] % 10 == d)
    f[19] = c3 / 3.0
    f[20] = 1.0 if d <= 4 else 0.0
    f[21] = 1.0 if i >= 1 and (sp[i - 1] % 10 - pmsum[i]) % 10 == d else 0.0
    f[22] = 1.0 if i >= 2 and sp[i - 2] % 10 == sp[i - 1] % 10 == d else 0.0
    f[23] = 1.0 if d in set(v % 10 for v in pm[i]) else 0.0
    return f


X = np.zeros((N * 10, FEATS), dtype=np.float32)
y = np.zeros(N * 10, dtype=np.int32)
for i in range(N):
    for d in range(10):
        X[i * 10 + d] = feat(i, d)
        y[i * 10 + d] = 1 if sp[i] % 10 == d else 0

start = 600
K = 7
seg = 10
bounds = [start + round(k * (N - start) / seg) for k in range(seg + 1)]
pred = np.zeros((N, 10))
for s in range(seg):
    a, b = bounds[s], bounds[s + 1]
    if a == b:
        continue
    rows_tr = np.arange(0, a * 10)
    clf = HistGradientBoostingClassifier(max_iter=120, learning_rate=0.06,
                                         max_depth=4, l2_regularization=1.0,
                                         random_state=7)
    clf.fit(X[rows_tr], y[rows_tr])
    p = clf.predict_proba(X[a * 10:b * 10])[:, 1].reshape(b - a, 10)
    pred[a:b] = p

hit = 0
tot = 0
flags = []
for i in range(start, N):
    order = np.argsort(-pred[i])
    ok = sp[i] % 10 in order[:K]
    flags.append(1 if ok else 0)
    hit += 1 if ok else 0
    tot += 1
print('GBDT 尾层（纯开奖历史特征）: %d/%d = %.2f%%' % (hit, tot, hit * 100.0 / tot))
L = len(flags)
f = lambda a, b: sum(flags[a:b]) * 100.0 / (b - a)
B6 = [(round(k * L / 6), round((k + 1) * L / 6)) for k in range(6)]
print('前半 %.2f 后半 %.2f 最差块 %.2f 留出 %.2f' % (
    f(0, L // 2), f(L // 2, L), min(f(*z) for z in B6), f(L - 364, L)))
json.dump({'pred': pred[start:].tolist(), 'sp': [sp[i] % 10 for i in range(start, N)]},
          open('/tmp/tailml.json', 'w'))
