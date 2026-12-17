# -*- coding: utf-8 -*-
"""9 肖模型 v2：生肖级 GBDT 排序（完全独立于 38 池，不引用任何池成员）。
每期 12 生肖各一条样本，标签=该生肖是否为当期特肖；按预测概率取前 9。
滚动训练：前 600 期训练，之后每 100/200/400 期重训。
"""
import json
import os
import sys
from collections import Counter

import numpy as np

Z = ['马', '蛇', '龙', '兔', '虎', '牛', '鼠', '猪', '狗', '鸡', '猴', '羊']


def offset(y):
    return ((2026 - y) % 12 + 12) % 12


def zod(n, y):
    return Z[((n - 1) % 12 + offset(y)) % 12]


ao = sorted(json.load(open('ao_draws.json', encoding='utf-8')), key=lambda r: (r['date'], int(r['period'])))
hk = sorted(json.load(open('hk_draws.json', encoding='utf-8')), key=lambda r: (r['date'], int(r['period'])))
N = len(ao)
Y = [int(str(r['date'])[:4]) for r in ao]
SP = [int(r['sp']) for r in ao]
NUMS = [list(r['nums']) for r in ao]
SY = [zod(SP[i], Y[i]) for i in range(N)]
PMZ = [[zod(n, Y[i]) for n in NUMS[i]] for i in range(N)]

# 港彩特肖（按日期对齐，同日港彩生肖）
HK = {}
for r in hk:
    d = str(r['date'])[:4]
    HK[r['date']] = zod(int(r['sp']), int(d))


def build(i):
    """第 i 期（开奖前）的 12×特征"""
    rows = []
    om = {}
    last = {}
    for s in Z:
        k = 0
        j = i - 1
        while j >= 0 and SY[j] != s:
            k += 1
            j -= 1
        om[s] = k
        last[s] = i - 1 - j if j >= 0 else i
    c5 = Counter(SY[max(0, i - 5):i])
    c10 = Counter(SY[max(0, i - 10):i])
    c30 = Counter(SY[max(0, i - 30):i])
    c60 = Counter(SY[max(0, i - 60):i])
    c120 = Counter(SY[max(0, i - 120):i])
    call = Counter(SY[:i])
    pm5 = Counter()
    pm20 = Counter()
    pm60 = Counter()
    for j in range(max(0, i - 5), i):
        pm5.update(PMZ[j])
    for j in range(max(0, i - 20), i):
        pm20.update(PMZ[j])
    for j in range(max(0, i - 60), i):
        pm60.update(PMZ[j])
    prev1 = SY[i - 1] if i >= 1 else None
    prev2 = SY[i - 2] if i >= 2 else None
    ph = int(ao[i]['period']) % 12
    yday = int(str(ao[i]['date']).replace('-', '')) % 12
    hkz = HK.get(ao[i]['date'])
    prevsp = SP[i - 1] if i >= 1 else 25
    for s in Z:
        idx = Z.index(s)
        rows.append([
            om[s],                                   # 遗漏
            c5.get(s, 0), c10.get(s, 0), c30.get(s, 0), c60.get(s, 0), c120.get(s, 0),
            call.get(s, 0) / max(1, i),              # 全历史频率
            pm5.get(s, 0), pm20.get(s, 0), pm60.get(s, 0),
            (idx - Z.index(prev1)) % 12 if prev1 else 0,   # 与上期特肖距离
            (idx - Z.index(prev2)) % 12 if prev2 else 0,   # 与前二期距离
            (idx - ph) % 12,                         # 期号对位
            (idx - yday) % 12,                       # 日期数字对位
            1.0 if hkz == s else 0.0,                # 港彩同肖
            (idx - (prevsp - 1) % 12) % 12,          # 上期特码尾位距离
            last[s] / max(1, i),                     # 上次出现位置比例
        ])
    return np.array(rows, dtype=np.float32)


def target(i):
    return np.array([1.0 if s == SY[i] else 0.0 for s in Z], dtype=np.int8)


xs, ys = [], []
for i in range(N):
    xs.append(build(i))
    ys.append(target(i))
print('特征矩阵', len(xs), '期')

from sklearn.ensemble import HistGradientBoostingClassifier

STEP = int(os.environ.get('STEP', 200))
START = 600
hit = tot = 0
per_year = {}
preds = {}
for i in range(START, N):
    if (i - START) % STEP == 0:
        X = np.concatenate(xs[:i])
        Yt = np.concatenate(ys[:i])
        m = HistGradientBoostingClassifier(max_iter=120, learning_rate=0.08, max_depth=4,
                                           min_samples_leaf=20, l2_regularization=0.5,
                                           random_state=7)
        m.fit(X, Yt)
    p = m.predict_proba(build(i))[:, 1]
    order = np.argsort(-p)[:9]
    act = SY[i]
    ok = act in [Z[k] for k in order]
    hit += ok
    tot += 1
    dy = per_year.setdefault(Y[i], [0, 0])
    dy[0] += ok
    dy[1] += 1

print('9 肖 top9 命中 %d/%d = %.2f%%' % (hit, tot, hit * 100.0 / tot))
for y in sorted(per_year):
    a, b = per_year[y]
    print('  %d: %d/%d = %.2f%%' % (y, a, b, a * 100.0 / b))
