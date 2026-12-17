# -*- coding: utf-8 -*-
"""对标 38 码池：命中率随肖数梯度 + 定稿九肖 + 347 期"""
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

# 逐期走查概率
Pr = np.zeros((N, 12)); ok = np.zeros(N, bool)
ps = sorted(set(T.tolist())); lo = 10
while lo <= ps[-1]:
    hi = min(lo + 49, ps[-1]); trm, tem = T < lo, (T >= lo) & (T <= hi)
    if trm.sum() >= 240:
        m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000, C=0.5))
        m.fit(X[trm], y[trm]); pr = m.predict_proba(X[tem])[:, 1]
        for t in sorted(set(T[tem].tolist())):
            Pr[t] = pr[np.where(T[tem] == t)[0]]
        ok[sorted(set(T[tem].tolist()))] = True
    lo += 50

def ev(ts, k, tag=''):
    n = h = 0; nc = 0; ret = 0.0
    for t in ts:
        zs = [ORDER[i] for i in np.argsort(-Pr[t])[:k]]
        codes = sorted(sum([CMc[t][z] for z in zs], []))
        nc += len(codes)
        if nums[t] in set(codes):
            h += 1; ret += 46.0 / len(codes) - 1.0
        else:
            ret -= 1.0
        n += 1
    rate, avgc = h / n, nc / n
    cov = avgc / 49
    z = (rate - cov) * math.sqrt(n / (cov * (1 - cov))) if 0 < cov < 1 else 0.0
    d = dict(k=k, n=n, h=h, rate=rate, nc=avgc, cov=cov, z=z, ret=ret / n)
    if tag: print('%s k=%2d n=%4d 中%5.2f%% 均%4.1f码 超额%+5.2f z%+5.2f 每元%+6.2f%%'
                  % (tag, k, n, 100 * rate, avgc, 100 * (rate - cov), z, 100 * ret / n))
    return d

TS = [t for t in range(100, N) if ok[t]]
lad = [ev(TS, k, '全段') for k in range(6, 12)]

rows9 = []
for t in TS:
    k = 9
    zs = [ORDER[i] for i in np.argsort(-Pr[t])[:k]]
    codes = sorted(sum([CMc[t][z] for z in zs], []))
    rows9.append(dict(t=t, p=per[t], d=dates[t], six=zs, codes=codes,
                      sn=nums[t], sz=zods[t], hit=nums[t] in set(codes)))
nine = ev(TS, 9, '九肖全段')
seg = []
for a, b in [(100, 600), (600, 1100), (1100, 1500), (1500, 1900), (1900, 2200), (2200, N)]:
    seg.append(ev([t for t in TS if a <= t < b], 9, '  %d-%d' % (a, b - 1)))
year = []
for yy in range(2020, 2027):
    year.append(ev([t for t in TS if int(dates[t][:4]) == yy], 9, '  %d' % yy))

# 347 期：全量训练 + 当期特征
mfull = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000, C=0.5))
mfull.fit(X, y)
F = feat(N, dec, trans, lastseen, cm=codes_map(2026))
pn = mfull.predict_proba(F)[:, 1]
z9 = [ORDER[i] for i in np.argsort(-pn)[:9]]
z6 = [ORDER[i] for i in np.argsort(-pn)[:6]]
cm26 = codes_map(2026)
c9 = sorted(sum([cm26[z] for z in z9], []))
c6 = sorted(sum([cm26[z] for z in z6], []))
print('\n347 九肖:', ' '.join(z9), '| %d 码' % len(c9))
print('347 六肖:', ' '.join(z6), '| %d 码' % len(c6))
print('九肖码:', ' '.join('%02d' % c for c in c9))
print('概率:', {ORDER[i]: round(float(pn[i]), 3) for i in range(12)})

json.dump(dict(lad=lad, nine=nine, seg=seg, year=year, rows=rows9,
               next9=dict(six=z9, codes=c9, prob={ORDER[i]: float(pn[i]) for i in range(12)}),
               next6=dict(six=z6, codes=c6)), open('zod_nine.json', 'w'), ensure_ascii=False)
print('写 zod_nine.json')
