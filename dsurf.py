# -*- coding: utf-8 -*-
"""号码级新信号实验：波色 / 单双 / 大小 / 合尾 的「上期特码→本期特码」转移先验，
与 sc 混合后排序，看能否超过纯 sc 基线（38 档 88.7 / 24 档 65.8，120 期起）。
口径：dump38 每 49 行一期，sp 由 hit 行给出。
"""
import json
import numpy as np

D = json.load(open('/tmp/dump38.json', encoding='utf-8'))
T = len(D) // 49
SC = np.array([[D[i * 49 + j]['sc'] for j in range(49)] for i in range(T)], dtype=np.float64)
Y = np.array([[D[i * 49 + j]['hit'] for j in range(49)] for i in range(T)], dtype=np.int8)
C = np.array([D[j]['c'] for j in range(49)])
SP = np.array([C[np.argmax(Y[i])] if Y[i].sum() else 0 for i in range(T)])
RED = {1, 2, 7, 8, 12, 13, 18, 19, 23, 24, 29, 30, 34, 35, 40, 45, 46}
BLUE = {3, 4, 9, 10, 14, 15, 20, 25, 26, 31, 36, 37, 41, 42, 47, 48}
GREEN = {5, 6, 11, 16, 17, 21, 22, 27, 28, 32, 33, 38, 39, 43, 44, 49}


def feat(c, kind):
    if kind == 'color':
        return 0 if c in RED else (1 if c in BLUE else 2)
    if kind == 'par':
        return c % 2
    if kind == 'big':
        return 0 if c <= 24 else 1
    if kind == 'zod':
        return (c - 1) % 12
    if kind == 'he':
        return (c // 10 + c % 10) % 10
    raise ValueError(kind)


def sig(rows, kind, lam, alpha=1.0):
    nstate = {'color': 3, 'par': 2, 'big': 2, 'zod': 12, 'he': 10}[kind]
    cf = np.array([[feat(c, kind) for c in C] for _ in range(1)])[0]
    cnt = np.zeros((nstate, nstate))
    out = {}
    for k in (24, 28, 38):
        h = 0
        cnt_local = cnt.copy()
        for i in rows:
            prev = feat(SP[i - 1], kind)
            tot = cnt_local[prev].sum()
            p = (cnt_local[prev] + alpha) / (tot + alpha * nstate)
            z = np.log(p[cf] / (1.0 / nstate))
            score = SC[i] / (np.abs(SC[i]).std() + 1e-9) - lam * z
            idx = np.argsort(score)[:k]
            h += int(Y[i][idx].sum())
            cnt_local[feat(SP[i - 1], kind), feat(SP[i], kind)] += 1
        out[k] = round(h * 100.0 / len(rows), 2)
    return out


rows = list(range(120, T))
print('基线', {k: round(sum(int(Y[i][np.argsort(SC[i])[:k]].sum()) for i in rows) * 100.0 / len(rows), 2) for k in (24, 28, 38)})
for kind in ('color', 'par', 'big', 'zod', 'he'):
    for lam in (0.05, 0.15, 0.4, 0.8):
        print('%-6s lam=%.2f' % (kind, lam), sig(rows, kind, lam))
