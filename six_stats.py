# -*- coding: utf-8 -*-
"""六肖逐期统计：全历史走查（每 50 期重训），逐期存下前 6 肖及其 24 码，供统计页回放"""
import json, math
import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

periods = sorted(set(T.tolist()))
def mk():
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000, C=0.5))

START = 100
recs = []
for lo in range(START, periods[-1] + 1, 50):
    hi = min(lo + 49, periods[-1])
    trm = T < lo; tem = (T >= lo) & (T <= hi)
    m = mk().fit(X[trm], y[trm])
    pr = m.predict_proba(X[tem])[:, 1]
    tt = T[tem]
    for t in sorted(set(tt.tolist())):
        idx = np.where(tt == t)[0]
        o = list(np.argsort(-pr[idx])[:6])
        six = [ORDER[i] for i in o]
        codes = sorted(sum([CM[t][z] for z in six], []))
        recs.append({'t': t, 'p': per[t], 'd': dates[t], 'ly': lys[t],
                     'six': six, 'codes': codes, 'sn': nums[t], 'sz': zods[t],
                     'hit': bool(nums[t] in codes),
                     'cov': float(sum(P[t, i] for i in o)), 'nc': len(codes)})

n = len(recs); h = sum(1 for r in recs if r['hit'])
cov = float(np.mean([r['cov'] for r in recs]))
z = (h / n - cov) * math.sqrt(n / (cov * (1 - cov)))
ret = float(np.mean([46.0 / r['nc'] - 1.0 if r['hit'] else -1.0 for r in recs]))
print('逐期记录 %d 条 | 中 %d 未 %d | 命中 %.2f%% | 覆盖 %.2f%% | 超额 %+.2f | z %+.2f | 均 %.1f 码 | 每元 %+.2f%%'
      % (n, h, n - h, 100 * h / n, 100 * cov, 100 * (h / n - cov), z,
         np.mean([r['nc'] for r in recs]), 100 * ret))

by_year = []
for y in range(2020, 2027):
    sub = [r for r in recs if r['ly'] == y]
    if not sub: continue
    hh = sum(1 for r in sub if r['hit'])
    by_year.append({'y': y, 'n': len(sub), 'h': hh, 'rate': hh / len(sub),
                    'cov': float(np.mean([r['cov'] for r in sub]))})

json.dump({'meta': {'n': n, 'h': h, 'rate': h / n, 'cov': cov, 'z': z, 'ret': ret,
                    'avgc': float(np.mean([r['nc'] for r in recs]),), 'start': START,
                    'last': periods[-1]},
           'year': by_year, 'recs': recs},
          open('six_stats.json', 'w'), ensure_ascii=False)
print('写 six_stats.json')
