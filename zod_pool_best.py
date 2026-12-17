# -*- coding: utf-8 -*-
"""定了取法（三法：热10 + 热30 + 转移，投票剔 6 肖）之后：全段指标、逐期记录、347 期当期推荐，
并与同网格 LR 六肖并排对比。"""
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
dec = np.zeros(12)
trans = np.zeros((12, 12))
last = [-1] * 12
for t in range(N):
    rec = {}
    rec['h10'] = np.array([pref[i][t] - pref[i][max(0, t - 10)] for i in range(12)], float)
    rec['h30'] = np.array([pref[i][t] - pref[i][max(0, t - 30)] for i in range(12)], float)
    rec['tr'] = trans[IX[zods[t - 1]] if t >= 1 else 0].copy()
    heat.append(rec)
    z = IX[zods[t]]
    if t >= 1:
        trans[IX[zods[t - 1]]][z] += 1
    last[z] = t


def rk(a):
    return np.argsort(np.argsort(-a, kind='stable'))


METHOD = [('h10', 1.0), ('h30', 1.0), ('tr', 1.0)]


def pick(t):
    """返回 (剔除的 6 肖, 保留的 6 肖)；t 为当期下标，只用到 t 之前"""
    h = {'h10': heat[t]['h10'], 'h30': heat[t]['h30'], 'tr': heat[t]['tr']}
    s = np.zeros(12)
    for f, w in METHOD:
        s += w * rk(h[f])
    ex = np.argsort(s)[:6].tolist()
    keep = [i for i in range(12) if i not in set(ex)]
    return ex, keep


def codes_of(keep, t):
    return sorted(sum([CMc[t][ORDER[i]] for i in keep], []))


rows_out = []
for t in range(30, N):
    ex, keep = pick(t)
    codes = codes_of(keep, t)
    rows_out.append(dict(t=t, p=per[t], d=dates[t], six=[ORDER[i] for i in keep],
                         sixout=[ORDER[i] for i in ex], codes=codes,
                         sn=nums[t], sz=zods[t], hit=nums[t] in set(codes)))


def met(rec, tag=''):
    n = len(rec)
    h = sum(1 for r in rec if r['hit'])
    rate = h / n
    cov = sum(len(r['codes']) for r in rec) / (49 * n)
    z = (rate - cov) * math.sqrt(n / (cov * (1 - cov)))
    ret = sum(46.0 / len(r['codes']) - 1.0 if r['hit'] else -1.0 for r in rec) / n
    if tag:
        print('%-24s n=%4d 中%5.2f%% 覆盖%5.2f%% 超额%+5.2f z%+5.2f 均%4.1f码 每元%+6.2f%%'
              % (tag, n, 100 * rate, 100 * cov, 100 * (rate - cov), z,
                 sum(len(r['codes']) for r in rec) / n, 100 * ret))
    return dict(n=n, h=h, rate=rate, cov=cov, z=z, ret=ret,
                nc=sum(len(r['codes']) for r in rec) / n)

print('=== 三法投票剔 6 肖 ===')
ALL = met(rows_out, '全段 30-2460')
met([r for r in rows_out if r['t'] < 600], '30-599')
met([r for r in rows_out if 600 <= r['t'] < 1100], '600-1099')
met([r for r in rows_out if 1100 <= r['t'] < 1500], '1100-1499')
met([r for r in rows_out if 1500 <= r['t'] < 1900], '1500-1899')
met([r for r in rows_out if 1900 <= r['t'] < 2200], '1900-2199')
met([r for r in rows_out if r['t'] >= 2200], '2200-2460')
print()
YRS = {}
for y in range(2020, 2027):
    sub = [r for r in rows_out if int(r['d'][:4]) == y]
    YRS[y] = met(sub, '年%d' % y)

# --- 同网格 LR 六肖对照 ---
periods = sorted(set(T.tolist()))


def mk():
    return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000, C=0.5))


lr = []
lo = 60 - 50
while lo <= periods[-1]:
    hi = min(lo + 49, periods[-1])
    trm = T < lo
    tem = (T >= lo) & (T <= hi)
    if trm.sum() >= 240:
        m = mk().fit(X[trm], y[trm])
        pr = m.predict_proba(X[tem])[:, 1]
        tt = T[tem]
        for t in sorted(set(tt.tolist())):
            idx = np.where(tt == t)[0]
            k6 = [ORDER[i] for i in np.argsort(-pr[idx])[:6]]
            keep = [IX[z] for z in k6]
            codes = codes_of(keep, t)
            lr.append(dict(t=t, codes=codes, hit=nums[t] in set(codes)))
    lo += 50
print()
print('=== 同网格（锚点 60）LR 六肖对照 ===')
LRA = met(lr, 'LR 全段')
for a, b, tag in [(0, 600, 'LR 早期<600'), (600, 1500, 'LR 600-1499'), (1500, 2461, 'LR 1500+')]:
    met([r for r in lr if a <= r['t'] < b], tag)

# --- 347 期 ---
NEWH = {'h10': np.array([pref[i][N] - pref[i][N - 10] for i in range(12)], float),
        'h30': np.array([pref[i][N] - pref[i][N - 30] for i in range(12)], float),
        'tr': trans[IX[zods[N - 1]]].copy()}
s = np.zeros(12)
for f, w in METHOD:
    s += w * rk(NEWH[f])
exn = np.argsort(s)[:6].tolist()
kn = [i for i in range(12) if i not in set(exn)]
cm26 = codes_map(2026)
codes347 = sorted(sum([cm26[ORDER[i]] for i in kn], []))
print()
print('347 期：剔', ' '.join(ORDER[i] for i in exn), '| 留', ' '.join(ORDER[i] for i in kn))
print('347 码(%d):' % len(codes347), ' '.join('%02d' % c for c in codes347))

json.dump({'meta': ALL, 'seg': [met([r for r in rows_out if 1500 <= r['t']], 'x')],
           'year': YRS, 'rows': rows_out,
           'next': dict(six=[ORDER[i] for i in kn], sixout=[ORDER[i] for i in exn], codes=codes347),
           'lr': LRA}, open('zod_pool_best.json', 'w'), ensure_ascii=False)
print('写 zod_pool_best.json')
