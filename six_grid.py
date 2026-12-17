# -*- coding: utf-8 -*-
"""网格稳健性：重训锚点换 5 个位置，看 LR 六肖与「LR∩38池」的每元/超额会不会翻脸"""
import json, math
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
exec(open('pool1.py').read().split('# ---- 统计 ----')[0])

NEW = [('2026-11-30',334,24),('2026-12-01',335,22),('2026-12-02',336,2),('2026-12-03',337,2),
       ('2026-12-04',338,42),('2026-12-05',339,14),('2026-12-06',340,27),('2026-12-07',341,4),
       ('2026-12-08',342,12),('2026-12-09',343,1),('2026-12-10',344,13),('2026-12-11',345,46),
       ('2026-12-12',346,18)]
for d, p, n in NEW:
    if recs and (d, p) > (recs[-1]['d'], recs[-1]['p']):
        recs.append(dict(d=d, y=int(d[:4]), p=p, sp=n, sn=[], sz=zod(n, int(d[:4]))))
ORDER = ['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
periods = sorted(set(T.tolist()))
def mk(): return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000, C=0.5))

def walk(anchor, stride=50):
    out = {}
    lo = anchor
    while lo <= periods[-1]:
        hi = min(lo + stride - 1, periods[-1])
        trm = T < lo; tem = (T >= lo) & (T <= hi)
        if trm.sum() >= 240:
            m = mk().fit(X[trm], y[trm])
            pr = m.predict_proba(X[tem])[:, 1]
            tt = T[tem]
            for t in sorted(set(tt.tolist())):
                idx = np.where(tt == t)[0]
                out[t] = pr[idx]
        lo += stride
    return out

def codes_of(S, yy, ps=None):
    o = [n for n in range(1, 50) if zod(n, yy) in S and (ps is None or n in ps)]
    return sorted(o)

def evaluate(PR, t0=150):
    acc = {k: [] for k in ['LR六肖', 'LR∩池', '池前6+LR']}
    for t in range(t0, len(recs) - 1):
        if t not in PR: continue
        pool, _ = build_pool(t); ps = set(pool); yy = recs[t]['y']; sp = recs[t]['sp']
        lr = {z: PR[t][i] for i, z in enumerate(ORDER)}
        tot = {z: sum(1 for n in range(1, 50) if zod(n, yy) == z) for z in ORDER}
        cnt = {z: sum(1 for n in range(1, 50) if zod(n, yy) == z and n in ps) for z in ORDER}
        l6 = sorted(ORDER, key=lambda z: -lr[z])[:6]
        acc['LR六肖'].append((len(codes_of(l6, yy)), sp in set(codes_of(l6, yy))))
        ic = set(codes_of(l6, yy)) & ps
        acc['LR∩池'].append((len(ic), sp in ic))
        p6 = sorted(ORDER, key=lambda z: (-cnt[z], -lr[z]))[:6]
        c6 = set(codes_of(p6, yy, ps)); acc['池前6+LR'].append((len(c6), sp in c6))
    res = {}
    for k, rec in acc.items():
        n = len(rec); h = sum(1 for c, ok in rec if ok)
        cov = sum(c for c, _ in rec) / (49 * n); rate = h / n
        z = (rate - cov) * math.sqrt(n / (cov * (1 - cov)))
        ret = sum(46.0 / c - 1.0 if ok else -1.0 for c, ok in rec) / n
        res[k] = dict(n=n, rate=rate, cov=cov, z=z, ret=ret, nc=sum(c for c, _ in rec) / n)
    return res

print('锚点   方法          n     命中     覆盖     超额     z     均码   每元')
summary = {k: [] for k in ['LR六肖', 'LR∩池', '池前6+LR']}
for anchor in (10, 30, 60, 90, 120):
    r = evaluate(walk(anchor))
    for k, v in r.items():
        summary[k].append(v)
        print('%-6d %-12s %4d %6.2f%% %6.2f%% %+6.2f %+5.2f %5.1f %+6.2f%%'
              % (anchor, k, v['n'], 100 * v['rate'], 100 * v['cov'],
                 100 * (v['rate'] - v['cov']), v['z'], v['nc'], 100 * v['ret']))
print()
for k, vs in summary.items():
    print('%-12s 命中 %.2f~%.2f%% 每元 %+.2f~%+.2f%% 超额 %+.2f~%+.2f'
          % (k, 100 * min(v['rate'] for v in vs), 100 * max(v['rate'] for v in vs),
             100 * min(v['ret'] for v in vs), 100 * max(v['ret'] for v in vs),
             100 * min(v['rate'] - v['cov'] for v in vs), 100 * max(v['rate'] - v['cov'] for v in vs)))
json.dump(summary, open('six_grid.json', 'w'), ensure_ascii=False)
