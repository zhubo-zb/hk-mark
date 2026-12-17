# -*- coding: utf-8 -*-
"""7 尾层：池特征 + 独立原始特征 的合并模型，看能否超过生产 83.48%。
对照三档：
  A) 只用池密度（n24/n28）排序取 top7   —— 应接近生产 83.48，作为复现基线
  B) 只用独立原始特征                   —— 上一轮已测约 71%
  C) 两者合并 + 模型排序                —— 本轮要看的
"""
import json
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

ao = json.load(open('ao_draws.json', encoding='utf-8'))
hk = json.load(open('hk_draws.json', encoding='utf-8'))
ao.sort(key=lambda r: (r['date'], r['period']))
hk.sort(key=lambda r: (r['date'], r['period']))
H24 = json.load(open('m24_auto.json', encoding='utf-8'))['hist']
H28 = json.load(open('m28_auto.json', encoding='utf-8'))['hist']
H24T = json.load(open('m24_tail.json', encoding='utf-8'))['hist']
H28T = json.load(open('m28_tail.json', encoding='utf-8'))['hist']

SP = [r['sp'] for r in ao]
N49 = [r['nums'] for r in ao]
HKSP = [r['sp'] for r in hk]
HKN = [r['nums'] for r in hk]
m24 = min(len(SP), len(H24), len(H24T))
n = len(SP)

hk_ptr = 0
HKPREV = []
for r in ao:
    while hk_ptr + 1 < len(hk) and hk[hk_ptr + 1]['date'] < r['date']:
        hk_ptr += 1
    HKPREV.append(hk_ptr if hk[hk_ptr]['date'] < r['date'] else max(0, hk_ptr - 1))

ZOD = ['马', '蛇', '龙', '兔', '虎', '牛', '鼠', '猪', '狗', '鸡', '猴', '羊']
def zod_of(x):
    return ZOD[(x - 1) % 12]

POOL24 = [set(int(v) for v in H24[i][3].split()) for i in range(m24)]
POOL28 = [set(int(v) for v in H28[i][3].split()) for i in range(min(len(H28), n))]
POOL24T = [set(int(v) for v in H24T[i][3].split()) for i in range(len(H24T))]
POOL28T = [set(int(v) for v in H28T[i][3].split()) for i in range(len(H28T))]

def tail_feats(i, t):
    codes = [t + 10 * k for k in range(5) if 1 <= t + 10 * k <= 49]
    if t == 0:
        codes = [10, 20, 30, 40]
    cset = set(codes)
    a = len(cset & POOL24[i]) if i < m24 else 0
    b = len(cset & POOL28[i]) if i < min(len(H28), n) else 0
    c = len(cset & POOL24T[i]) if i < len(H24T) else 0
    d = len(cset & POOL28T[i]) if i < len(H28T) else 0
    # 独立特征
    f10 = sum(1 for j in range(max(0, i - 10), i) if SP[j] % 10 == t)
    f30 = sum(1 for j in range(max(0, i - 30), i) if SP[j] % 10 == t)
    miss = 0
    for j in range(i - 1, max(-1, i - 60), -1):
        if SP[j] % 10 == t:
            break
        miss += 1
    dprev = (t - SP[i - 1] % 10) % 10 if i > 0 else 5
    hi = HKPREV[i]
    hkf = sum(1 for j in range(max(0, hi - 5), hi + 1) if HKSP[j] % 10 == t)
    hkd = (t - HKSP[hi] % 10) % 10
    recent = set()
    for j in range(max(0, i - 10), i):
        recent |= set(N49[j])
    n49hit = sum(1 for x in codes if x in recent)
    zprev = zod_of(SP[i - 1]) if i > 0 else ZOD[0]
    zodhit = sum(1 for x in codes if zod_of(x) == zprev)
    return [a, b, c, d, f10, f30, miss, dprev, hkf, hkd, n49hit, zodhit]

start_i = 2
rows = list(range(start_i, m24))
X = np.array([[tail_feats(i, t) for t in range(10)] for i in rows], dtype=np.float32)  # (N,10,F)
Y = np.array([[1 if SP[i] % 10 == t else 0 for t in range(10)] for i in rows], dtype=np.int8)
N = len(rows)
print('期数 %d，特征数 %d' % (N, X.shape[2]))

def plain(fidx, topk=7):
    """无模型：按指定列之和/单列排序取 top7"""
    hits = 0
    for k in range(N):
        s = X[k][:, fidx].sum(axis=1) if isinstance(fidx, list) else X[k][:, fidx]
        idx = np.argsort(-s)[:topk]
        hits += int(Y[k][idx].sum() > 0)
    return hits * 100.0 / N

print('  A1 只用 24 池尾密度取 top7        %.2f%%' % plain([0]))
print('  A2 只用 28 池尾密度取 top7        %.2f%%' % plain([1]))
print('  A3 24池+28池 尾密度            %.2f%%' % plain([0, 1]))
print('  A4 四路池密度(24/28/24T/28T)   %.2f%%' % plain([0, 1, 2, 3]))
print('  B  只用独立特征                %.2f%%' % plain([4, 5, 6, 7, 8, 9, 10, 11]))

def model_eval(fcols, refit, start_frac=0.28):
    s = int(N * start_frac)
    hits = 0
    tot = 0
    mdl = None
    for k in range(s, N):
        if mdl is None or (k - s) % refit == 0:
            xs = X[:k][:, :, fcols].reshape(-1, len(fcols))
            ys = Y[:k].reshape(-1)
            mdl = HistGradientBoostingClassifier(max_iter=100, learning_rate=0.08,
                                                 max_depth=3, random_state=0).fit(xs, ys)
        p = mdl.predict_proba(X[k][:, fcols])[:, 1]
        idx = np.argsort(-p)[:7]
        hits += int(Y[k][idx].sum() > 0)
        tot += 1
    return hits * 100.0 / tot, tot

for name, cols in (('只用池密度', [0, 1, 2, 3]),
                   ('只用独立特征', [4, 5, 6, 7, 8, 9, 10, 11]),
                   ('池密度+独立特征', list(range(12)))):
    for refit in (100, 200):
        r, tot = model_eval(cols, refit)
        print('  C %-14s 模型 top7（%d 期重训） %.2f%% n=%d %s' %
              (name, refit, r, tot, '  ← 超过 83.48' if r > 83.48 else ''))
print('\n生产基线 83.48%%；随机 70.00%%')
