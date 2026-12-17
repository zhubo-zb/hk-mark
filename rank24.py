# -*- coding: utf-8 -*-
"""24/28/38 档专用重排：按 dump38 的 49 码/期切块，训练「候选会开出」模型。
切块口径：dump 按时间顺序每 49 行一期（已验证 len%49==0，每期恰 1 个 hit）。
"""
import json
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier, HistGradientBoostingClassifier

D = json.load(open('/tmp/dump38.json', encoding='utf-8'))
assert len(D) % 49 == 0
T = len(D) // 49
print('期数', T)

F = ['sc', 'rk', 'pool', 'cs', 'pos', 'tq', 'zq', 'qv', 'd0', 'dh', 'last', 'pn', 'hkn']
X = np.array([[float(D[i * 49 + j][f]) for f in F] for i in range(T) for j in range(49)], dtype=np.float32)
Y = np.array([float(D[i * 49 + j]['hit']) for i in range(T) for j in range(49)], dtype=np.int8)
# 期内派生：分数名次、与同期最大值差
X2 = X.reshape(T, 49, len(F))
rk2 = np.array([[np.argsort(np.argsort(-X2[i][:, 0]))[j] for j in range(49)] for i in range(T)], dtype=np.float32)
gap = np.array([[X2[i][j][0] - X2[i][:, 0].max() for j in range(49)] for i in range(T)], dtype=np.float32)
base_rank = X2[:, :, 1]
Z = np.concatenate([X2, rk2[:, :, None], gap[:, :, None], base_rank[:, :, None]], axis=2).reshape(T * 49, -1)
print('特征数', Z.shape[1])

def evaluate(proba, rows, ks):
    res = {}
    for k in ks:
        h = 0
        for i in rows:
            pr = proba[i]
            idx = np.argpartition(-pr, k)[:k]
            h += int(Y[i * 49:(i + 1) * 49][idx].sum())
        res[k] = (h, len(rows), round(h * 100.0 / len(rows), 2))
    return res

sp = T // 3 * 2
tr = list(range(int(sp * 0.7)))
va = list(range(int(sp * 0.7), T))
clf = GradientBoostingClassifier(n_estimators=160, max_depth=3, learning_rate=0.08,
                                 subsample=0.85, random_state=0)
clf.fit(Z[np.isin(np.arange(T * 49) // 49, tr)], Y[np.isin(np.arange(T * 49) // 49, tr)])
pr = clf.predict_proba(Z)[:, 1].reshape(T, 49)
print('训练段样本内', evaluate(pr, tr, (24, 28, 38)))
print('留出段(后30%)', evaluate(pr, va, (24, 28, 38)))
print('后1/3', evaluate(pr, list(range(sp, T)), (24, 28, 38)))

# 基线：同段内 s c 排序（即现有引擎排序）取 top k
pr0 = X2[:, :, 0]
print('基线 sc 排序 后30%', evaluate(pr0.reshape(T, 49), va, (24, 28, 38)))
print('基线 sc 排序 后1/3', evaluate(pr0.reshape(T, 49), list(range(sp, T)), (24, 28, 38)))
