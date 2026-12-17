# -*- coding: utf-8 -*-
"""号码级「稳定度」先验实验：候选码近 N 期进入 38 池的频率，
与 sc 混合后重排序，看 38 档 / 24 档命中率。
切块口径同 rank24.py（每 49 行一期，顺序即时间序）。
"""
import json
import numpy as np

D = json.load(open('/tmp/dump38.json', encoding='utf-8'))
T = len(D) // 49
SC = np.array([[D[i * 49 + j]['sc'] for j in range(49)] for i in range(T)], dtype=np.float64)
PL = np.array([[D[i * 49 + j]['pool'] for j in range(49)] for i in range(T)], dtype=np.int8)
Y = np.array([[D[i * 49 + j]['hit'] for j in range(49)] for i in range(T)], dtype=np.int8)


def zs(v, ax):
    m = v.mean(axis=ax, keepdims=True)
    s = v.std(axis=ax, keepdims=True) + 1e-9
    return (v - m) / s


def evaluate(order_score, rows, ks=(24, 28, 38)):
    out = {}
    for k in ks:
        h = 0
        for i in rows:
            idx = np.argsort(order_score[i])[:k]  # score 越小越前
            h += int(Y[i][idx].sum())
        out[k] = round(h * 100.0 / len(rows), 2)
    return out


rows = list(range(120, T))
for N in (10, 30, 60):
    freq = np.zeros_like(SC)
    for i in range(T):
        lo = max(0, i - N)
        freq[i] = PL[lo:i].sum(axis=0) / max(1, i - lo)
    print('\nN=%d 基线sc' % N, evaluate(SC, rows))
    for lam in (0.3, 0.7, 1.2, 2.0):
        print('  lam=%.1f' % lam, evaluate(zs(SC, 1) - lam * freq, rows))
# 反向（惩罚高频）作对照
freq30 = np.zeros_like(SC)
for i in range(T):
    lo = max(0, i - 30)
    freq30[i] = PL[lo:i].sum(axis=0) / max(1, i - lo)
print('\n反向惩罚 lam=0.7', evaluate(zs(SC, 1) + 0.7 * freq30, rows))
