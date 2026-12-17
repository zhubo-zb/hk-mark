# -*- coding: utf-8 -*-
"""定稿：生肖层「三法投票反向剔 6 肖」。含全段/分段/分年、同网格 LR 对照、347 期当期结论，出 json。"""
import json, math
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
exec(open('num_model.py').read().split("# ---------------- 切分")[0])

N = len(rows)
ORDER = ['鼠', '牛', '虎', '兔', '龙', '蛇', '马', '羊', '猴', '鸡', '狗', '猪']
IX = {z: i for i, z in enumerate(ORDER)}
CMc = [codes_map(l) for l in lys]

heat = []
trans = np.zeros((12, 12))
for t in range(N):
    heat.append({'h10': np.array([pref[i][t] - pref[i][max(0, t - 10)] for i in range(12)], float),
                 'h30': np.array([pref[i][t] - pref[i][max(0, t - 30)] for i in range(12)], float),
                 'tr': trans[IX[zods[t - 1]] if t >= 1 else 0].copy()})
    if t >= 1:
        trans[IX[zods[t - 1]]][IX[zods[t]]] += 1


def rk(a):
    return np.argsort(np.argsort(-a, kind='stable'))


METH = [('h10', 1.0), ('h30', 1.0), ('tr', 1.0)]


def pick_of(t, hh):
    s = np.zeros(12)
    for f, w in METH:
        s += w * rk(hh[f])
    ex = np.argsort(s)[:6].tolist()
    keep = [i for i in range(12) if i not in set(ex)]
    return ex, keep


rows_out = []
for t in range(30, N):
    ex, keep = pick_of(t, heat[t])
    codes = sorted(sum([CMc[t][ORDER[i]] for i in keep], []))
    rows_out.append(dict(t=t, p=per[t], d=dates[t], six=[ORDER[i] for i in keep],
                         out=[ORDER[i] for i in ex], codes=codes,
                         sn=nums[t], sz=zods[t], hit=nums[t] in set(codes)))


def met(rec):
    n = len(rec)
    h = sum(1 for r in rec if r['hit'])
    rate = h / n
    cov = sum(len(r['codes']) for r in rec) / (49 * n)
    z = (rate - cov) * math.sqrt(n / (cov * (1 - cov)))
    ret = sum(46.0 / len(r['codes']) - 1.0 if r['hit'] else -1.0 for r in rec) / n
    return dict(n=n, h=h, rate=rate, cov=cov, z=z, ret=ret,
                nc=sum(len(r['codes']) for r in rec) / n)


SEGS = [(30, 600), (600, 1100), (1100, 1500), (1500, 1900), (1900, 2200), (2200, N)]
allm = met(rows_out)
segm = [dict(a=a, b=b - 1, **met([r for r in rows_out if a <= r['t'] < b])) for a, b in SEGS]
year = [dict(y=yy, **met([r for r in rows_out if int(r['d'][:4]) == yy])) for yy in range(2020, 2027)]

# --- LR 同网格（锚点 60）对照 ---
def walk(anchor=60, stride=50):
    out = []
    lo = anchor - stride
    ps = sorted(set(T.tolist()))
    while lo <= ps[-1]:
        hi = min(lo + stride - 1, ps[-1])
        trm = T < lo
        tem = (T >= lo) & (T <= hi)
        if trm.sum() >= 240:
            mdl = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000, C=0.5))
            mdl.fit(X[trm], y[trm])
            pr = mdl.predict_proba(X[tem])[:, 1]
            tt = T[tem]
            for t in sorted(set(tt.tolist())):
                pos = np.where(tt == t)[0]
                k6 = [ORDER[i] for i in np.argsort(-pr[pos])[:6]]
                codes = sorted(sum([CMc[t][z] for z in k6], []))
                out.append(dict(t=t, six=k6, codes=codes, hit=nums[t] in set(codes)))
        lo += stride
    return out


lrr = walk(60, 50)
lrm = met(lrr)
lrseg = [dict(a=a, b=b - 1, **met([r for r in lrr if a <= r['t'] < b])) for a, b in SEGS]
lryear = [dict(y=yy, **met([r for r in lrr if int(dates[r['t']][:4]) == yy])) for yy in range(2020, 2027)]

# --- 347 ---
NN = N
newh = {'h10': np.array([pref[i][NN] - pref[i][NN - 10] for i in range(12)], float),
        'h30': np.array([pref[i][NN] - pref[i][NN - 30] for i in range(12)], float),
        'tr': trans[IX[zods[NN - 1]]].copy()}
exn, kn = pick_of(None, newh)
cm26 = codes_map(2026)
c347 = sorted(sum([cm26[ORDER[i]] for i in kn], []))
nxt = dict(six=[ORDER[i] for i in kn], out=[ORDER[i] for i in exn], codes=c347,
           detail={ORDER[i]: cm26[ORDER[i]] for i in kn},
           score={ORDER[i]: float(round(np.sum([rk(newh[f])[i] for f, _ in METH]), 2)) for i in range(12)})

json.dump(dict(all=allm, seg=segm, year=year, rows=rows_out, next=nxt,
               lr=dict(all=lrm, seg=lrseg, year=lryear)), open('zod_final.json', 'w'), ensure_ascii=False)
print('三法投票剔6肖 全段: 中%.2f%% 覆盖%.2f%% 超额%+.2f z%+.2f 均%.1f码 每元%+.2f%%'
      % (100 * allm['rate'], 100 * allm['cov'], 100 * (allm['rate'] - allm['cov']), allm['z'],
         allm['nc'], 100 * allm['ret']))
print('LR 同网格    全段: 中%.2f%% 覆盖%.2f%% 超额%+.2f z%+.2f 均%.1f码 每元%+.2f%%  (n=%d)'
      % (100 * lrm['rate'], 100 * lrm['cov'], 100 * (lrm['rate'] - lrm['cov']), lrm['z'],
         lrm['nc'], 100 * lrm['ret'], lrm['n']))
print('347 留:', ' '.join(nxt['six']), '| 剔:', ' '.join(nxt['out']), '|', len(c347), '码')
print('码:', ' '.join('%02d' % c for c in c347))
