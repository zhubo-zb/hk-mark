# -*- coding: utf-8 -*-
"""六肖 LR 走查：全历史窗口 + 随机对照 + 分年，验证 759 起那段 +3.64 点是不是窗口巧合"""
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
pk = []
for lo in range(START, periods[-1] + 1, 50):
    hi = min(lo + 49, periods[-1])
    trm = T < lo; tem = (T >= lo) & (T <= hi)
    m = mk().fit(X[trm], y[trm])
    pr = m.predict_proba(X[tem])[:, 1]
    tt = T[tem]
    for t in sorted(set(tt.tolist())):
        idx = np.where(tt == t)[0]
        pk.append((t, list(np.argsort(-pr[idx])[:6])))

def stats(p, quiet=False, tag=''):
    n = len(p)
    h = sum(1 for t, s in p if IX[zods[t]] in s)
    cov = float(np.mean([sum(P[t, i] for i in s) for t, s in p]))
    ret = float(np.mean([46.0 / sum(NC[t, i] for i in s) - 1.0 if IX[zods[t]] in s else -1.0 for t, s in p]))
    z = (h / n - cov) * math.sqrt(n / (cov * (1 - cov)))
    if not quiet:
        print('  %-10s n=%d 中%.2f%% 覆盖%.2f%% 超额%+.2f z=%+.2f 每元%+.2f%%' %
              (tag, n, 100 * h / n, 100 * cov, 100 * (h / n - cov), z, 100 * ret))
    return h / n, cov, z, ret

print('=== LR 六肖 走查（%d 期起，每 50 期重训）===' % START)
stats(pk, tag='全段 %d-%d' % (START, periods[-1]))

print('\n分段：')
for a, b in [(100, 600), (600, 1100), (1100, 1500), (1500, 1900), (1900, 2200), (2200, 2461)]:
    sub = [q for q in pk if a <= q[0] < b]
    if sub: stats(sub, tag='%d-%d' % (a, b - 1))

print('\n分农历年：')
for y in range(2020, 2027):
    sub = [q for q in pk if lys[q[0]] == y]
    if sub: stats(sub, tag='农历%d' % y)

# 随机对照：从 12 肖里按码数权重随机取 6
rng = np.random.default_rng(2026)
nul = []
for it in range(300):
    rpick = []
    for t, _ in pk:
        w = np.array([P[t, i] for i in range(12)])
        s = list(np.argsort(-(rng.random(12) * w))[:6]) if False else None
        s = rng.choice(12, size=6, replace=False, p=w / w.sum())
        rpick.append((t, list(s)))
    nul.append(stats(rpick, quiet=True)[0])
nul = np.array(nul)
hit = stats(pk, quiet=True)[0]
print('\n随机取 6 肖 300 次：中位 %.2f%%  95%%分位 %.2f%%  最好 %.2f%%' %
      (100 * np.median(nul), 100 * np.percentile(nul, 95), 100 * nul.max()))
print('LR 六肖 %.2f%% → 随机百分位 %.1f%%' % (100 * hit, 100 * (nul < hit).mean()))

json.dump({'hit': hit, 'nul': [float(x) for x in nul]}, open('six_num_val.json', 'w'))
