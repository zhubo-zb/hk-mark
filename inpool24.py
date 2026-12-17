# -*- coding: utf-8 -*-
"""24 码档的新方向：在「38 池内部」用模型排序，取前 24。

与之前失败的做法不同：
  - 之前是 49 码候选全体重排（破坏结构，78.34%）
  - 这里是固定「38 池」这 38 个码（89.83% 已含真码），只在池内再排一次选出 24 个
样本：2164 期 × 38 码，正例=该码是本期特码（1944 个），类别基本平衡。
滚动训练：前 600 期训练，之后每 200 期重训一次，只用过去数据（无前视）。
"""
import json
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

H38 = json.load(open('m38_auto.json', encoding='utf-8'))['hist']
H28 = json.load(open('m28_auto.json', encoding='utf-8'))['hist']
H24 = json.load(open('m24_auto.json', encoding='utf-8'))['hist']
D = json.load(open('/tmp/dump38.json', encoding='utf-8'))
n = len(H38)

FEATS = ['sc', 'rk', 'tq', 'zq', 'qv', 'd0', 'dh', 'pn', 'hkn', 'last', 'cs', 'pos']
X = []   # 每期一个 (38, F) 数组
Y = []   # 每期 (38,)
codes = []
for i in range(n):
    blk = {x['c']: x for x in D[i * 49:(i + 1) * 49]}
    pool = [int(v) for v in H38[i][3].split()]
    spy = int(H38[i][2])
    X.append(np.array([[blk[c][f] for f in FEATS] for c in pool], dtype=np.float32))
    Y.append(np.array([1 if c == spy else 0 for c in pool], dtype=np.int8))
    codes.append(pool)

def evaluate(start=600, refit=200, use_model=True):
    hits = 0
    tot = 0
    model = None
    for i in range(start, n):
        if use_model and (model is None or (i - start) % refit == 0):
            xs = np.concatenate([X[j] for j in range(0, i)])
            ys = np.concatenate([Y[j] for j in range(0, i)])
            model = HistGradientBoostingClassifier(max_iter=120, learning_rate=0.08,
                                                   max_depth=4, verbose=0, random_state=0)
            model.fit(xs, ys)
        if use_model:
            p = model.predict_proba(X[i])[:, 1]
            top = set(np.array(codes[i])[np.argsort(-p)[:24]].tolist())
        else:
            top = set(codes[i][:24])
        if Y[i][[k for k, c in enumerate(codes[i]) if c in top]].sum() > 0:
            hits += 1
        tot += 1
    return hits * 100.0 / tot, tot

print('对照：38 池按自有顺序取前 24（等价生产 24 之外的朴素取法）')
b, tot = evaluate(use_model=False)
print('  基线 %.2f%%（n=%d）' % (b, tot))
print()
for refit in (100, 200, 400):
    r, tot = evaluate(refit=refit)
    print('  模型排序 top24：%.2f%%（每 %d 期重训，n=%d）%s' % (r, refit, tot, '  ← 超过' if r > 70.93 else ''))
