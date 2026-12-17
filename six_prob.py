# -*- coding: utf-8 -*-
"""存下每期 LR 六个生肖概率（走查口径），供融合实验用"""
import json
import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

periods = sorted(set(T.tolist()))
def mk(): return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000, C=0.5))
out = {}
for lo in range(30, periods[-1] + 1, 50):
    hi = min(lo + 49, periods[-1])
    trm = T < lo; tem = (T >= lo) & (T <= hi)
    if trm.sum() < 12 * 20: continue
    m = mk().fit(X[trm], y[trm])
    pr = m.predict_proba(X[tem])[:, 1]
    tt = T[tem]
    for t in sorted(set(tt.tolist())):
        idx = np.where(tt == t)[0]
        out[str(t)] = [float(x) for x in pr[idx]]
json.dump(out, open('six_prob.json', 'w'))
print('期数', len(out), '首', min(out, key=int), '末', max(out, key=int))
