# -*- coding: utf-8 -*-
"""单因子 W5 位置号频的置换基线（公平对照）"""
import json, numpy as np

mo = json.load(open('mo_hist.json'))['draws']
S = np.array([d['special'] for d in mo], int)
dates = [d['date'] for d in mo]
recs = json.load(open('final9.json'))['recs']
idx = {d: i for i, d in enumerate(dates)}
pool = [(idx[r['d']], np.array(r['c'], int), r['sn']) for r in recs if r['d'] in idx]
N = 49; W = 5
split = int(len(pool) * 2 / 3)
KS = [8, 16, 20, 28]

def build5(Sp):
    n = len(pool); F = np.zeros((n, N))
    for t in range(n):
        i = pool[t][0]
        hp = np.arange(i) % W
        cnt = np.bincount(Sp[:i][hp == i % W] - 1, minlength=N).astype(float)
        F[t] = np.argsort(np.argsort(cnt)) / (N - 1)
    return F

def ev5(F, a, b, kk=KS, rng=None):
    h = {k: 0 for k in kk}; n = 0
    for t in range(a, b):
        s = F[t].copy()
        if rng is not None: s = s + rng.normal(0, 1e-9, N)
        s = np.where(pm[t], s, -9)
        o = np.argsort(-s); n += 1
        for k in kk:
            if y[t] in o[:k]: h[k] += 1
    return {k: h[k] / n for k in kk}

pm = np.zeros((len(pool), N), bool)
for t, (_, c, _) in enumerate(pool): pm[t, c - 1] = True
y = np.array([p[2] - 1 for p in pool])
rng = np.random.default_rng(424242)

F = build5(S)
obs = ev5(F, split, len(pool))
print('W5 单因子 测试段', {k: round(v, 4) for k, v in obs.items()})
perm = {k: [] for k in KS}
R = 40
for r in range(R):
    p = S.copy(); rng.shuffle(p)
    o = ev5(build5(p), split, len(pool))
    for k in KS: perm[k].append(o[k])
    if (r + 1) % 10 == 0: print(' perm', r + 1, flush=True)
res = {k: dict(obs=round(obs[k], 4), med=round(float(np.median(perm[k])), 4),
               q95=round(float(np.percentile(perm[k], 95)), 4),
               p=round(float((np.array(perm[k]) >= obs[k]).mean()), 4)) for k in KS}
json.dump(dict(obs=obs, perm=res, raw=perm), open('colopt4.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
