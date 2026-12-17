# -*- coding: utf-8 -*-
"""期尾层单独优化：完全跳出 38/28/24 池，只用原始开奖数据构造 10 个尾的分数，
再取 top7。与生产 7 尾（83.48%，走的是池内尾密度）做对照。

无前视：每期只用第 i 期之前的数据；前 600 期训练，其后每 200 期重训。
"""
import json
import collections
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

ao = json.load(open('ao_draws.json', encoding='utf-8'))
hk = json.load(open('hk_draws.json', encoding='utf-8'))
ao.sort(key=lambda r: (r['date'], r['period']))
hk.sort(key=lambda r: (r['date'], r['period']))

SP = [r['sp'] for r in ao]
N49 = [r['nums'] for r in ao]          # 6 个平码
HKSP = [r['sp'] for r in hk]
HKN = [r['nums'] for r in hk]
# 港彩按期对齐到澳彩：用日期 <= 澳彩当期的最后一期港彩
hk_ptr = 0
HKIDX = []
for r in ao:
    while hk_ptr + 1 < len(hk) and hk[hk_ptr + 1]['date'] <= r['date']:
        hk_ptr += 1
    HKIDX.append(hk_ptr)
# 注意：港彩当日开奖在澳彩之后才可用，这里保守用 < 当日
hk_ptr2 = 0
HKPREV = []
for r in ao:
    while hk_ptr2 + 1 < len(hk) and hk[hk_ptr2 + 1]['date'] < r['date']:
        hk_ptr2 += 1
    HKPREV.append(hk_ptr2 if hk[hk_ptr2]['date'] < r['date'] else max(0, hk_ptr2 - 1))

ZOD = ['马', '蛇', '龙', '兔', '虎', '牛', '鼠', '猪', '狗', '鸡', '猴', '羊']
def zod_of(n):
    return ZOD[(n - 1) % 12]

n = len(SP)
FEAT_NAMES = ['freq10', 'freq30', 'miss', 'dprev', 'hkfreq5', 'hkdprev',
              'p_tail', 'n49hit', 'zod_hit', 'hk_n49hit', 'pos_in_ao', 'prev2d']

def feats(i, t):
    # 该尾在最近若干期特码出现次数
    f10 = sum(1 for j in range(max(0, i - 10), i) if SP[j] % 10 == t)
    f30 = sum(1 for j in range(max(0, i - 30), i) if SP[j] % 10 == t)
    miss = 0
    for j in range(i - 1, max(-1, i - 60), -1):
        if SP[j] % 10 == t:
            break
        miss += 1
    dprev = (t - SP[i - 1] % 10) % 10 if i > 0 else 5
    dprev2 = (t - SP[i - 2] % 10) % 10 if i > 1 else 5
    hi = HKPREV[i]
    hkf = sum(1 for j in range(max(0, hi - 5), hi + 1) if HKSP[j] % 10 == t)
    hkd = (t - HKSP[hi] % 10) % 10
    p_tail = ao[i]['period'] % 10
    # 该尾的 5 个码（t, t+10, t+20, t+30, t+40；0 号特殊）
    codes = [t + 10 * k for k in range(5) if 1 <= t + 10 * k <= 49]
    if t == 0:
        codes = [10, 20, 30, 40]
    recent = set()
    for j in range(max(0, i - 10), i):
        recent |= set(N49[j])
    n49hit = sum(1 for c in codes if c in recent)
    zprev = zod_of(SP[i - 1]) if i > 0 else '马'
    zodhit = sum(1 for c in codes if zod_of(c) == zprev)
    hk_recent = set()
    for j in range(max(0, hi - 5), hi + 1):
        hk_recent |= set(HKN[j])
    hk_n49 = sum(1 for c in codes if c in hk_recent)
    pos = i % 5
    return [f10, f30, miss, dprev, hkf, hkd, p_tail, n49hit, zodhit, hk_n49, pos, dprev2]

X = []
Y = []
for i in range(2, n):
    X.append(np.array([feats(i, t) for t in range(10)], dtype=np.float32))
    Y.append(np.array([1 if SP[i] % 10 == t else 0 for t in range(10)], dtype=np.int8))
X = X; Y = Y
NREAL = len(X)
BASE_I = 2

def evaluate(start, refit, topk=7, use_model=True):
    hits = 0
    tot = 0
    model = None
    for i in range(start, NREAL):
        if use_model and (model is None or (i - start) % refit == 0):
            xs = np.concatenate(X[:i])
            ys = np.concatenate(Y[:i])
            model = HistGradientBoostingClassifier(max_iter=100, learning_rate=0.08,
                                                   max_depth=3, random_state=0)
            model.fit(xs, ys)
        if use_model:
            p = model.predict_proba(X[i])[:, 1]
            idx = np.argsort(-p)[:topk]
        else:
            idx = np.argsort(-np.bincount([SP[j] % 10 for j in range(0, i + BASE_I)], minlength=10))[:topk]
        if Y[i][idx].sum() > 0:
            hits += 1
        tot += 1
    return hits * 100.0 / tot, tot

print('样本期数（可用）:', NREAL)
f, tot = evaluate(600, 200, use_model=False)
print('  对照：按「历史最高频 7 尾」取（无模型）   %.2f%%  n=%d' % (f, tot))
for refit in (100, 200, 400):
    r, tot = evaluate(600, refit)
    print('  模型 top7 尾（每 %3d 期重训）           %.2f%%  n=%d %s' %
          (refit, r, tot, '  ← 超过 83.48' if r > 83.48 else ''))
print('\n生产 7 尾基线 83.48%；随机 7 尾 = 70.00%')
