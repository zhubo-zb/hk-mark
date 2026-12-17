# -*- coding: utf-8 -*-
"""池筛六肖的逐期记录：锚点 60、步长 50 的走查，逐期存 交集码 与 中/未中"""
import json, math
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
exec(open('pool1.py').read().split('# ---- 统计 ----')[0])

NEW = [('2026-11-30', 334, 24), ('2026-12-01', 335, 22), ('2026-12-02', 336, 2),
       ('2026-12-03', 337, 2), ('2026-12-04', 338, 42), ('2026-12-05', 339, 14),
       ('2026-12-06', 340, 27), ('2026-12-07', 341, 4), ('2026-12-08', 342, 12),
       ('2026-12-09', 343, 1), ('2026-12-10', 344, 13), ('2026-12-11', 345, 46),
       ('2026-12-12', 346, 18)]
for d, p, nn in NEW:
    if (d, p) > (recs[-1]['d'], recs[-1]['p']):
        recs.append(dict(d=d, y=int(d[:4]), p=p, sp=nn, sn=[], sz=zod(nn, int(d[:4]))))

ORDER = ['鼠', '牛', '虎', '兔', '龙', '蛇', '马', '羊', '猴', '鸡', '狗', '猪']
periods = sorted(set(T.tolist()))
ANCHOR, STRIDE = 60, 50


def mk():
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000, C=0.5))


def codes_of(S, yy, ps=None):
    return sorted(n for n in range(1, 50) if zod(n, yy) in S and (ps is None or n in ps))


lo = ANCHOR - STRIDE
rows = []
while lo <= periods[-1]:
    hi = min(lo + STRIDE - 1, periods[-1])
    trm = T < lo
    tem = (T >= lo) & (T <= hi)
    if trm.sum() >= 240:
        m = mk().fit(X[trm], y[trm])
        pr = m.predict_proba(X[tem])[:, 1]
        tt = T[tem]
        for t in sorted(set(tt.tolist())):
            idx = np.where(tt == t)[0]
            pz = pr[idx]
            pool, _ = build_pool(t)
            ps = set(pool)
            yy = recs[t]['y']
            l6 = [ORDER[i] for i in np.argsort(-pz)[:6]]
            full = codes_of(l6, yy)
            inter = sorted(set(full) & ps)
            rows.append(dict(t=t, p=recs[t]['p'], d=recs[t]['d'], six=l6,
                             full=full, inter=inter,
                             sn=recs[t]['sp'], sz=recs[t]['sz'],
                             hit=recs[t]['sp'] in set(inter),
                             hitLR=recs[t]['sp'] in set(full)))
    lo += STRIDE

n = len(rows)
h = sum(1 for r in rows if r['hit'])
hl = sum(1 for r in rows if r['hitLR'])
cov = sum(len(r['inter']) for r in rows) / (49 * n)
rate = h / n
z = (rate - cov) * math.sqrt(n / (cov * (1 - cov)))
ret = sum(46.0 / len(r['inter']) - 1.0 if r['hit'] else -1.0 for r in rows) / n
court = sum(len(r['full']) for r in rows) / (49 * n)
print('锚点 %d：%d 期 | 池筛六肖 中%d=%.2f%% 覆盖%.2f%% 超额%+.2f z=%+.2f 均%.1f码 每元%+.2f%%'
      % (ANCHOR, n, h, 100 * rate, 100 * cov, 100 * (rate - cov), z,
         sum(len(r['inter']) for r in rows) / n, 100 * ret))
print('        同网格 LR 六肖 中%d=%.2f%% 覆盖%.2f%%' % (hl, 100 * hl / n, 100 * court))
yrs = []
for yy in range(2020, 2027):
    sub = [r for r in rows if int(r['d'][:4]) == yy]
    if not sub:
        continue
    hh = sum(1 for r in sub if r['hit'])
    c2 = sum(len(r['inter']) for r in sub) / (49 * len(sub))
    yrs.append(dict(y=yy, n=len(sub), h=hh, rate=hh / len(sub), cov=c2))
    print('  %d: %d 期 中 %.2f%% 覆盖 %.2f%% 超额 %+.2f' % (yy, len(sub), 100 * hh / len(sub),
                                                        100 * c2, 100 * (hh / len(sub) - c2)))
json.dump({'meta': dict(n=n, h=h, rate=rate, cov=cov, z=z, ret=ret,
                        nc=sum(len(r['inter']) for r in rows) / n, anchor=ANCHOR),
           'year': yrs, 'recs': rows}, open('six_pool_stats.json', 'w'), ensure_ascii=False)
print('写 six_pool_stats.json')
