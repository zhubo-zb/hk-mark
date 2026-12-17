# -*- coding: utf-8 -*-
"""列向开发 v4：给"池内按列向权重压码"做置换检验 + 产出本期列向码组"""
import json, numpy as np

mo = json.load(open('mo_hist.json'))['draws']
S = np.array([d['special'] for d in mo], int)
dates = [d['date'] for d in mo]
F = json.load(open('final9.json'))
recs = F['recs']
idx_of = {d: i for i, d in enumerate(dates)}
W = 5
Ks = [8, 16, 20, 28]

def run(Sp, Klist):
    """滚动位置计数，返回每档命中数"""
    cnt = np.zeros((W, 49)); tot = np.zeros(W)
    hit = {k: 0 for k in Klist}; n = 0
    out = []
    for r in recs:
        i = idx_of.get(r['d'])
        if i is None: continue
        pt = i % W
        w = (cnt[pt] + 0.5) / (tot[pt] + 24.5)
        c = np.array(r['c'], int)
        order = c[np.argsort(-w[c - 1])]
        sn = r['sn']; n += 1
        for k in Klist:
            kk = min(k, len(order))
            if sn in order[:kk]: hit[k] += 1
        # 更新历史（用当期真实开奖）
        cnt[pt, Sp[i] - 1] += 1; tot[pt] += 1
    return {k: hit[k] / n for k in Klist}, n

obs, n = run(S, Ks)
rng = np.random.default_rng(20261213)
null = {k: [] for k in Ks}
R = 120
for t in range(R):
    p = S.copy(); rng.shuffle(p)
    o, _ = run(p, Ks)
    for k in Ks: null[k].append(o[k])
res = {}
for k in Ks:
    nl = np.array(null[k])
    res[k] = dict(obs=round(float(obs[k]), 4), med=round(float(np.median(nl)), 4),
                  q95=round(float(np.percentile(nl, 95)), 4), max=round(float(nl.max()), 4),
                  p=round(float((nl >= obs[k]).mean()), 4), n=n)
print(json.dumps(res, ensure_ascii=False, indent=1))

# ---- 本期（347 期）列向码组：位置 = 下一期在序列中的索引 % W ----
nxt_i = len(S)
pt = nxt_i % W
cnt = np.zeros((W, 49)); tot = np.zeros(W)
for i in range(nxt_i):
    p2 = i % W
    cnt[p2, S[i] - 1] += 1; tot[p2] += 1
w_next = (cnt[pt] + 0.5) / (tot[pt] + 24.5)
pool = np.array(F['next9']['codes'], int)
order = pool[np.argsort(-w_next[pool - 1])]
vals = np.sort(w_next[order])
out = dict(W=W, pos=pt, pool=list(map(int, order)),
           w=dict((int(o), round(float(v), 4)) for o, v in zip(order, vals)),
           codes8=list(map(int, order[:8])), codes16=list(map(int, order[:16])),
           codes20=list(map(int, order[:20]), ), codes36=list(map(int, order[:38])))
json.dump(dict(perm=res, next=out), open('coldev4.json', 'w'), ensure_ascii=False, indent=1)
print('位置', pt, '码', len(order))
print('top8', out['codes8'])
print('top16', out['codes16'])
print('top20', out['codes20'])
# 位置条件历史频率 top 号（不限于池）
lane = np.argsort(-w_next) + 1
print('位置直接 top10 号', lane[:10].tolist())
