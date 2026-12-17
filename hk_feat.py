# -*- coding: utf-8 -*-
"""港彩细节维度实验：不只港特码，把港彩当期 6 平码的结构也用起来。
候选码特征（全部来自同日港彩，港彩先开，信息合法可用）：
  A 该码就是港彩开出的 7 个号之一
  B 该码的尾出现在港彩 6 平码尾集合
  C 与港特码同生肖（模 12 相同）
  D 与港特码同波色
  E 该码的头出现在港彩 6 平码头集合
  F 与港特码同尾（已有 dh 的粗版）
做法：与现有引擎 sc 混合后取 top k，看 38 档 / 24 档命中率变化。
"""
import json
import numpy as np

D = json.load(open('/tmp/dump38.json', encoding='utf-8'))
T = len(D) // 49
SC = np.array([[D[i * 49 + j]['sc'] for j in range(49)] for i in range(T)], dtype=np.float64)
Y = np.array([[D[i * 49 + j]['hit'] for j in range(49)] for i in range(T)], dtype=np.int8)
C = np.array([D[j]['c'] for j in range(49)])
AO = json.load(open('ao_draws.json', encoding='utf-8'))
HK = json.load(open('hk_draws.json', encoding='utf-8'))
HK = sorted([r for r in HK if r['date'] >= '2020-03-01'], key=lambda r: r['date'])
HKD = [r['date'] for r in HK]
import bisect

RED = {1, 2, 7, 8, 12, 13, 18, 19, 23, 24, 29, 30, 34, 35, 40, 45, 46}
BLUE = {3, 4, 9, 10, 14, 15, 20, 25, 26, 31, 36, 37, 41, 42, 47, 48}

FE = np.zeros((T, 49, 6), dtype=np.float32)
cover = 0
for i in range(T):
    if i >= len(AO):
        break
    d = AO[i]['date']
    j = bisect.bisect_right(HKD, d) - 1
    if j < 0:
        continue
    h = HK[j]
    sp = int(h['sp'])
    nums = [int(x) for x in h['nums']]
    all7 = set(nums) | {sp}
    tset = set(v % 10 for v in nums)
    hset = set(v // 10 for v in nums)
    col_sp = 0 if sp in RED else (1 if sp in BLUE else 2)
    feats = np.zeros((49, 6), dtype=np.float32)
    for k, c in enumerate(C):
        feats[k, 0] = 1.0 if c in all7 else 0.0
        feats[k, 1] = 1.0 if (c % 10) in tset else 0.0
        feats[k, 2] = 1.0 if (c - sp) % 12 == 0 else 0.0
        feats[k, 3] = 1.0 if (0 if c in RED else (1 if c in BLUE else 2)) == col_sp else 0.0
        feats[k, 4] = 1.0 if (c // 10) in hset else 0.0
        feats[k, 5] = 1.0 if c % 10 == sp % 10 else 0.0
    FE[i] = feats
    cover += 1
print('港彩覆盖期', cover, '/', T)

rows = list(range(120, min(T, len(AO))))
zsc = SC / (np.abs(SC).std(axis=1, keepdims=True) + 1e-9)

def ev(score, k):
    h = 0
    for i in rows:
        h += int(Y[i][np.argsort(score[i])[:k]].sum())
    return round(h * 100.0 / len(rows), 2)

print('基线', {k: ev(zsc, k) for k in (24, 28, 38)})
names = ['港彩开出的号', '尾在港平码尾', '同港特生肖', '同港特波色', '头在港平码头', '同港特尾']
for m in range(6):
    for lam in (0.1, 0.3, 0.6):
        print('%-12s lam=%.1f' % (names[m], lam), {k: ev(zsc - lam * FE[:, :, m], k) for k in (24, 28, 38)})
for lam in (0.1, 0.2, 0.3):
    print('六项合计 lam=%.1f' % lam, {k: ev(zsc - lam * FE.sum(axis=2), k) for k in (24, 28, 38)})
