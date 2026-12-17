# -*- coding: utf-8 -*-
"""连错熔断：连错到 N 期就把下一期扩到 M 肖，看能不能把最长连错压到 2"""
import json
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
exec(open('num_model.py').read().split("# ---------------- 切分")[0])

N = len(rows)
ORDER = ['鼠', '牛', '虎', '兔', '龙', '蛇', '马', '羊', '猴', '鸡', '狗', '猪']
CMc = [codes_map(l) for l in lys]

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
np.savez('pr_cache.npz', Pr=Pr, ok=ok)


def bench(base=9, trig=2, wide=11, hold=0, tag=''):
    streak = 0; holdleft = 0; esc = 0; mx = 0
    hits = 0; n = 0; nc = 0; ret = 0.0
    recs = []
    for t in range(100, N):
        if not ok[t]:
            continue
        wideon = (streak >= trig) or holdleft > 0
        k = wide if wideon else base
        if wideon:
            esc += 1
        zs = [ORDER[i] for i in np.argsort(-Pr[t])[:k]]
        codes = sorted(sum([CMc[t][z] for z in zs], []))
        hit = nums[t] in set(codes)
        nc += len(codes); n += 1
        if hit:
            hits += 1; ret += 46.0 / len(codes) - 1.0; streak = 0
        else:
            ret -= 1.0; streak += 1; mx = max(mx, streak)
        recs.append(dict(t=t, p=per[t], d=dates[t], k=k, codes=codes,
                         sn=nums[t], sz=zods[t], hit=hit))
        if streak >= trig and holdleft == 0:
            holdleft = hold
        elif holdleft > 0:
            holdleft -= 1
    rate = hits / n; avgc = nc / n; cov = avgc / 49
    print('%-24s 中%5.2f%% 均%4.1f码 超额%+5.2f 每元%+6.2f%% 最长连错%d 扩期%d'
          % (tag, 100 * rate, avgc, 100 * (rate - cov), 100 * ret / n, mx, esc))
    return dict(rate=rate, nc=avgc, cov=cov, ret=ret / n, mx=mx, esc=esc, n=n,
                hits=hits, recs=recs, base=base, trig=trig, wide=wide, hold=hold)


print('基准（纯九肖，无熔断）')
b0 = bench(9, 99, 9, 0, '  九肖')
print('\n连错 2 期 → 下一期扩肖：')
b10 = bench(9, 2, 10, 0, '  2错→10肖')
b11 = bench(9, 2, 11, 0, '  2错→11肖')
b12 = bench(9, 2, 12, 0, '  2错→全12肖')
print('\n更早触发：')
bench(9, 1, 10, 0, '  1错→10肖')
bench(9, 1, 11, 0, '  1错→11肖')
print('\n扩后维持几期：')
bench(9, 2, 11, 2, '  2错→扩3期11肖')
bench(9, 2, 11, 5, '  2错→扩6期11肖')

# 选中方案的逐期数据供出页
best = b11
json.dump(best, open('zod_break.json', 'w'), ensure_ascii=False)

# 连错分布
import collections
def dist(recs):
    s = []; cur = 0
    for r in recs:
        if r['hit']:
            if cur: s.append(cur); cur = 0
        else:
            cur += 1
    if cur: s.append(cur)
    return dict(sorted(collections.Counter(s).items()))
print('\n连错分布 九肖 :', dist(b0['recs']))
print('连错分布 2错→11肖:', dist(b11['recs']))
