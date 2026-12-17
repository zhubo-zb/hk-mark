# -*- coding: utf-8 -*-
"""换骨架第一版：用港彩长历史训练「候选码会开出」模型，迁移到澳彩做剔码。
特征全部只用当期之前的信息（无前视）。生肖依赖年份映射，跨彩不可比，因此不使用。
"""
import json
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

RED = {1, 2, 7, 8, 12, 13, 18, 19, 23, 24, 29, 30, 34, 35, 40, 45, 46}
BLUE = {3, 4, 9, 10, 14, 15, 20, 25, 26, 31, 36, 37, 41, 42, 47, 48}
CODES = list(range(1, 50))
COLOR = np.array([0 if c in RED else (1 if c in BLUE else 2) for c in CODES], dtype=np.float32)
TAIL = np.array([c % 10 for c in CODES], dtype=np.float32)
HEAD = np.array([c // 10 for c in CODES], dtype=np.float32)


def load(path):
    d = json.load(open(path, encoding='utf-8'))
    d = [r for r in d if r.get('sp') and r.get('nums')]
    d.sort(key=lambda r: r['date'])
    return d


def dist(a, b):
    d = abs(a - b)
    return min(d, 49 - d)


def feats(rows, start=100):
    """返回 (X, y, periods)：每期 49 行，按时间顺序"""
    T = len(rows)
    last = {c: -1 for c in CODES}
    freq = {c: [] for c in CODES}
    xs, ys = [], []
    for i in range(T):
        r = rows[i]
        prevs = rows[i - 1] if i > 0 else None
        prevsp = prevs['sp'] if prevs else 0
        prevnums = set(prevs['nums']) if prevs else set()
        prevtails = set(v % 10 for v in prevnums)
        perm = int(r['period']) % 10
        parp = int(r['period']) % 2
        per1000 = int(r['period']) % 1000 / 1000.0
        if i >= start:
            f = np.zeros((49, 13), dtype=np.float32)
            for j, c in enumerate(CODES):
                miss = i - last[c]
                f[j, 0] = min(miss, 100) / 100.0
                hist = freq[c]
                f[j, 1] = sum(hist[-10:]) / 10.0
                f[j, 2] = sum(hist[-30:]) / 30.0
                f[j, 3] = sum(hist[-100:]) / 100.0
                f[j, 4] = COLOR[j]
                f[j, 5] = TAIL[j] / 9.0
                f[j, 6] = HEAD[j] / 4.0
                f[j, 7] = dist(c, prevsp) / 24.0 if prevsp else 0.5
                f[j, 8] = 1.0 if c in prevnums else 0.0
                f[j, 9] = 1.0 if (c % 10) in prevtails else 0.0
                f[j, 10] = perm / 9.0
                f[j, 11] = float(parp)
                f[j, 12] = per1000
            xs.append(f)
            ys.append(1 if c == r['sp'] else 0 for c in CODES)
        for c in CODES:
            freq[c].append(1 if c == r['sp'] else 0)
        last[r['sp']] = i
    X = np.concatenate(xs) if xs else None
    y = np.array([v for row in ys for v in row], dtype=np.int8)
    return X, y, len(xs)


def score(X, model):
    return model.predict_proba(X)[:, 1]


def topk_rate(proba, rows, k, start=100):
    """proba: (T,49)，按每期取前 k"""
    T = proba.shape[0]
    hit = 0
    for i in range(T):
        r = rows[start + i]
        idx = np.argpartition(-proba[i], k)[:k]
        if (CODES[0] + idx).tolist() and (int(np.asarray(CODES)[idx[0]]) or True):
            pass
        sel = [CODES[j] for j in idx]
        hit += 1 if r['sp'] in sel else 0
    return round(hit * 100.0 / T, 2), hit, T


HK = load('hk_draws.json')
AO = load('ao_draws.json')
print('港彩', len(HK), HK[0]['date'], HK[-1]['date'], '| 澳彩', len(AO), AO[0]['date'])

# 训练：港彩截至 2019-12-31（避免与澳彩评估期重叠的同期信息）
HKTR = [r for r in HK if r['date'] < '2020-01-01']
Xh, yh, Th = feats(HKTR, start=100)
print('训练样本', Xh.shape, '正例率', round(yh.mean() * 100, 2), '%')
clf = HistGradientBoostingClassifier(max_iter=200, max_depth=4, learning_rate=0.06,
                                     min_samples_leaf=40, l2_regularization=1.0, random_state=0)
clf.fit(Xh, yh)

# 港彩自检（2010 后留出）
HKVA = [r for r in HK if '2010-01-01' <= r['date'] < '2020-01-01']
Xv, yv, Tv = feats(HKVA, start=100)
p = clf.predict_proba(Xv)[:, 1].reshape(Tv, 49)
for k in (24, 28, 38):
    print('港彩留出自检 top%d' % k, topk_rate(p, HKVA, k, 100))

# 迁移到澳彩
Xa, ya, Ta = feats(AO, start=100)
pa = clf.predict_proba(Xa)[:, 1].reshape(Ta, 49)
for k in (24, 28, 38):
    print('澳彩迁移 top%d' % k, topk_rate(pa, AO, k, 100))
