# -*- coding: utf-8 -*-
"""数字模型 → 六肖：走查检验 + 347 定稿"""
import json, math
import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

periods = sorted(set(T.tolist()))

def mk(kind):
    if kind == 'LR':
        return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000, C=0.5))
    return GradientBoostingClassifier(n_estimators=160, max_depth=3, learning_rate=0.05,
                                      subsample=0.8, random_state=7)

def ev(picks, tag):
    n = len(picks)
    h = sum(1 for t, s in picks if IX[zods[t]] in s)
    cov = float(np.mean([sum(P[t, i] for i in s) for t, s in picks]))
    nc = float(np.mean([sum(NC[t, i] for i in s) for t, s in picks]))
    ret = float(np.mean([46.0 / sum(NC[t, i] for i in s) - 1.0 if IX[zods[t]] in s else -1.0
                         for t, s in picks]))
    z = (h / n - cov) * math.sqrt(n / (cov * (1 - cov)))
    print('  %-9s n=%d 中%d=%.2f%% 覆盖%.2f%% 超额%+.2f点 z=%+.2f 均%d码 每元%+.2f%%' %
          (tag, n, h, 100 * h / n, 100 * cov, 100 * (h / n - cov), z, round(nc), 100 * ret))
    return dict(n=n, hit=h / n, cov=cov, z=z, ret=ret, codes=nc)

print('=== 走查：759 期起，每 50 期用当时全史重训，取前 6 肖 ===')
res = {}
for kind in ['LR', 'GBDT', 'MIX']:
    pk = []
    for lo in range(759, periods[-1] + 1, 50):
        hi = min(lo + 49, periods[-1])
        trm = T < lo; tem = (T >= lo) & (T <= hi)
        if kind == 'MIX':
            m1 = mk('LR').fit(X[trm], y[trm]); p1 = m1.predict_proba(X[tem])[:, 1]
            m2 = mk('GBDT').fit(X[trm], y[trm]); p2 = m2.predict_proba(X[tem])[:, 1]
            pr = p1 / p1.sum() + p2 / p2.sum()
        else:
            pr = mk(kind).fit(X[trm], y[trm]).predict_proba(X[tem])[:, 1]
        tt = T[tem]
        for t in sorted(set(tt.tolist())):
            idx = np.where(tt == t)[0]
            pk.append((t, list(np.argsort(-pr[idx])[:6])))
    res[kind] = ev(pk, kind)
    res['pk_' + kind] = pk

base = []
for t in range(759, periods[-1] + 1):
    cnt = [pref[i][t] - pref[i][max(0, t - 10)] for i in range(12)]
    s = sorted(range(12), key=lambda i: (cnt[i], i))[:5]
    bm = IX[BM[lys[t]]]
    if bm not in s:
        s = s + [bm]
    base.append((t, s))
res['base'] = ev(base, '旧规则')

print('\n=== MIX 分段 ===')
for a, b in [(759, 1100), (1100, 1500), (1500, 1900), (1900, 2200), (2200, 2461)]:
    sub = [p for p in res['pk_MIX'] if a <= p[0] < b]
    if sub:
        ev(sub, '%d-%d' % (a, b - 1))

# ---------------- 347 ---------------- 
cm = codes_map(2026)
dec = np.zeros(12); trans = np.zeros((12, 12)); lastseen = [-1] * 12
for t in range(1, N):
    z = IX[zods[t]]; trans[IX[zods[t - 1]]][z] += 1
    dec = dec * math.exp(-1 / 12.0); dec[z] += 1; lastseen[z] = t
F = feat(N, dec, trans, lastseen, cm=cm)
p1 = mk('LR').fit(X, y).predict_proba(F)[:, 1]
p2 = mk('GBDT').fit(X, y).predict_proba(F)[:, 1]
prev = np.array(json.load(open('num_final.json'))['ens'])
mix = 0.5 * (p1 / p1.sum() + p2 / p2.sum()) + 0.5 * prev / prev.sum()
mix /= mix.sum()
o = np.argsort(-mix)[:6]
print('\n=== 第 347 期 2026-12-13 六肖 ===')
tot = 0
for i in o:
    nm = ORDER[i]; c = sorted(cm[nm]); tot += len(c)
    print('  %s %d码 %s  %.2f%%' % (nm, len(c), ' '.join('%02d' % x for x in c), 100 * mix[i]))
print('  合计 %d 码 | 覆盖率 %.2f%% | 平衡线 %.2f%%' %
      (tot, 100 * sum(len(cm[ORDER[i]]) for i in o) / 49, 100 * tot / 46))
print('  第7~12名:', ' '.join('%s %.2f%%' % (ORDER[i], 100 * mix[i]) for i in np.argsort(-mix)[6:]))

json.dump({'order': [ORDER[i] for i in o], 'mix': [float(x) for x in mix],
           'codes': {ORDER[i]: sorted(cm[ORDER[i]]) for i in range(12)},
           'total': tot,
           'ev': {k: v for k, v in res.items() if isinstance(v, dict)},
           'target': {'period': 347, 'date': '2026-12-13'}},
          open('six_num.json', 'w'), ensure_ascii=False)
print('\n已写 six_num.json')
