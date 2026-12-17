# -*- coding: utf-8 -*-
"""六肖 → 十肖 的梯度：命中率随肖数怎么涨，何时追上 38 码池的 78.7%"""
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

# 每期 12 肖的 LR 概率（锚点 60，走查）
P = np.zeros((N, 12))
mask = np.zeros(N, bool)
ps = sorted(set(T.tolist()))
lo = 10
while lo <= ps[-1]:
    hi = min(lo + 49, ps[-1])
    trm = T < lo
    tem = (T >= lo) & (T <= hi)
    if trm.sum() >= 240:
        mdl = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000, C=0.5))
        mdl.fit(X[trm], y[trm])
        pr = mdl.predict_proba(X[tem])[:, 1]
        # 按 T 顺序写入：每个 t 有 12 行，顺序按 ORDER
        for t in sorted(set(T[tem].tolist())):
            pos = np.where(T[tem] == t)[0]
            P[t] = pr[pos]
        mask[sorted(set(T[tem].tolist()))] = True
    lo += 50
print('概率覆盖期数', mask.sum())


def codes_at(t, zs):
    return sorted(sum([CMc[t][z] for z in zs], []))


def ev(ts, k, tag=''):
    n = h = 0
    nc = 0
    ret = 0.0
    for t in ts:
        zs = [ORDER[i] for i in np.argsort(-P[t])[:k]]
        codes = codes_at(t, zs)
        nc += len(codes)
        if nums[t] in set(codes):
            h += 1
            ret += 46.0 / len(codes) - 1.0
        else:
            ret -= 1.0
        n += 1
    rate, avgc = h / n, nc / n
    cov = avgc / 49
    z = (rate - cov) * math.sqrt(n / (cov * (1 - cov)))
    r = ret / n
    print('%s k=%2d  n=%4d 中%5.2f%% 均%4.1f码 覆盖%5.2f%% 超额%+5.2f z%+5.2f 每元%+6.2f%%'
          % (tag, k, n, 100 * rate, avgc, 100 * cov, 100 * (rate - cov), z, 100 * r))
    return dict(k=k, n=n, h=h, rate=rate, nc=avgc, cov=cov, z=z, ret=r)


TS = [t for t in range(100, N) if mask[t]]
print('\n=== 命中率随肖数（LR，100–2460）===')
lad = [ev(TS, k) for k in range(6, 13)]
print('\n=== 近 500 期 ===')
ev([t for t in TS if t >= N - 500], 6, '近500')
ev([t for t in TS if t >= N - 500], 9, '近500')
ev([t for t in TS if t >= N - 500], 10, '近500')
json.dump(lad, open('zod_ladder.json', 'w'), ensure_ascii=False)
