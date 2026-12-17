# -*- coding: utf-8 -*-
"""列向开发 v5：行×列 双坐标联合（7x7 格盘的行与列同时做位置条件）"""
import json, numpy as np

mo = json.load(open('mo_hist.json'))['draws']
S = np.array([d['special'] for d in mo], int)
dates = [d['date'] for d in mo]
F = json.load(open('final9.json'))
recs = F['recs']
idx_of = {d: i for i, d in enumerate(dates)}
W = 5
Ks = [8, 16, 20, 28]
R7 = (S - 1) // 7
C7 = (S - 1) % 7

def run(Sp, Klist, mode):
    Sr = (Sp - 1) // 7; Sc = (Sp - 1) % 7
    cc = np.zeros((W, 7)); cr = np.zeros((W, 7)); tot = np.zeros(W)
    hit = {k: 0 for k in Klist}; n = 0
    for r in recs:
        i = idx_of.get(r['d'])
        if i is None: continue
        pt = i % W
        pc = (cc[pt] + 0.5) / (tot[pt] + 3.5)
        pr = (cr[pt] + 0.5) / (tot[pt] + 3.5)
        c = np.array(r['c'], int)
        w = pc[(c - 1) % 7]
        if mode == 'rc': w = w * pr[(c - 1) // 7]
        order = c[np.argsort(-w)]
        sn = r['sn']; n += 1
        for k in Klist:
            kk = min(k, len(order))
            if sn in order[:kk]: hit[k] += 1
        cc[pt, Sc[i]] += 1; cr[pt, Sr[i]] += 1; tot[pt] += 1
    return {k: hit[k] / n for k in Klist}, n

out = {}
for mode in ('c', 'rc'):
    obs, n = run(S, Ks, mode)
    rng = np.random.default_rng(20261213)
    nl = {k: [] for k in Ks}
    for t in range(100):
        p = S.copy(); rng.shuffle(p)
        o, _ = run(p, Ks, mode)
        for k in Ks: nl[k].append(o[k])
    d = {}
    for k in Ks:
        a = np.array(nl[k])
        d[k] = dict(obs=round(float(obs[k]), 4), med=round(float(np.median(a)), 4),
                    q95=round(float(np.percentile(a, 95)), 4),
                    p=round(float((a >= obs[k]).mean()), 4))
    out[mode] = d
    print(mode, json.dumps(d))

# 本期行列联合码组
nxt = len(S); pt = nxt % W
cc = np.zeros((W, 7)); cr = np.zeros((W, 7)); tot = np.zeros(W)
for i in range(nxt):
    p2 = i % W
    cc[p2, C7[i]] += 1; cr[p2, R7[i]] += 1; tot[p2] += 1
pc = (cc[pt] + 0.5) / (tot[pt] + 3.5)
pr = (cr[pt] + 0.5) / (tot[pt] + 3.5)
pool = np.array(F['next9']['codes'], int)
w = pc[(pool - 1) % 7] * pr[(pool - 1) // 7]
order = pool[np.argsort(-w)]
nx = dict(pos=int(pt), rc=list(map(int, order)),
          c8=list(map(int, order[:8])), c16=list(map(int, order[:16])),
          c20=list(map(int, order[:20])),
          colw=[round(float(x), 3) for x in pc], roww=[round(float(x), 3) for x in pr])
json.dump(dict(perm=out, next=nx), open('coldev5.json', 'w'), ensure_ascii=False, indent=1)
print('本期 rc top8', nx['c8']); print('top16', nx['c16']); print('top20', nx['c20'])
print('列频', nx['colw']); print('行频', nx['roww'])
