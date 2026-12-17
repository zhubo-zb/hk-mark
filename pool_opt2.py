# -*- coding: utf-8 -*-
"""组合方案 #0 的置换检验 + 347 期码组"""
import json, numpy as np

mo = json.load(open('mo_hist.json'))['draws']
S = np.array([d['special'] for d in mo], int)
dates = [d['date'] for d in mo]
F9 = json.load(open('final9.json'))
recs = F9['recs']
idx_of = {d: i for i, d in enumerate(dates)}
pool = [(idx_of[r['d']], np.array(r['c'], int), r['sn']) for r in recs if r['d'] in idx_of]
O = json.load(open('colopt.json'))
W0 = np.array(O['cands'][0]['w'])
W = 5; N = 49; NF = 6

def feat_at(i, Sp):
    hp = np.arange(i) % W
    sel = Sp[:i][hp == i % W]
    cnt49 = np.bincount(sel - 1, minlength=N).astype(float)
    cc = np.bincount(np.arange(N) % 7, weights=cnt49, minlength=7)
    rr = np.bincount(np.arange(N) // 7, weights=cnt49, minlength=7)
    tt = np.bincount((np.arange(N) + 1) % 10, weights=cnt49, minlength=10)
    cold = 50 - np.bincount(Sp[max(0, i - 50):i] - 1, minlength=N).astype(float)
    hot = np.bincount(Sp[max(0, i - 10):i] - 1, minlength=N).astype(float)
    raw = np.stack([cnt49, cc[np.arange(N) % 7], rr[np.arange(N) // 7],
                    tt[(np.arange(N) + 1) % 10], cold, hot], axis=1)
    return np.argsort(np.argsort(raw, axis=0), axis=0).astype(float) / (N - 1)

def score_at(i, Sp):
    return (feat_at(i, Sp) * W0).sum(axis=1)

split = int(len(pool) * 2 / 3)
Ks = [8, 16, 20, 28]

def ev(Sp, a=split, b=None):
    b = b or len(pool); h = {k: 0 for k in Ks}; n = 0
    for t in range(a, b):
        i, c, sn = pool[t]
        s = score_at(i, Sp)
        s = np.where(np.isin(np.arange(N) + 1, c), s, -9)
        order = np.argsort(-s)
        n += 1
        for k in Ks:
            if sn in (order[:k] + 1): h[k] += 1
    return {k: v / n for k, v in h.items()}, n

obs, ntest = ev(S)
print('实测测试段', {k: round(v, 4) for k, v in obs.items()}, '期数', ntest)

rng = np.random.default_rng(20261213)
R = 60
null = {k: [] for k in Ks}
for r in range(R):
    p = S.copy(); rng.shuffle(p)
    o, _ = ev(p)
    for k in Ks: null[k].append(o[k])
    if (r + 1) % 20 == 0: print('  置换 %d/%d' % (r + 1, R))

res = {}
for k in Ks:
    a = np.array(null[k])
    res[k] = dict(obs=round(obs[k], 4), med=round(float(np.median(a)), 4),
                  q95=round(float(np.percentile(a, 95)), 4), max=round(float(a.max()), 4),
                  p=round(float((a >= obs[k]).mean()), 4))

# 347 期码组：用全历史
i_next = len(S)
s_next = score_at(i_next, S)
nxt = np.array(F9['next9']['codes'], int)
order = nxt[np.argsort(-s_next[nxt - 1])]
nxt_out = dict(pos=int(i_next % W), w=[round(float(x), 3) for x in W0],
               pool=list(map(int, order)),
               c8=list(map(int, order[:8])), c16=list(map(int, order[:16])),
               c20=list(map(int, order[:20]),
                     ) if False else list(map(int, order[:20])),
               c28=list(map(int, order[:28])),
               all_top=[int(x) for x in np.argsort(-s_next)[:12] + 1])
# 全 49 排序前 12（用于说明池外更热的号）
json.dump(dict(perm=res, ntest=ntest, next=nxt_out, w=W0.tolist()), open('colopt2.json', 'w'),
          ensure_ascii=False, indent=1)
print('置换', json.dumps(res, ensure_ascii=False))
print('347 位置', nxt_out['pos'], 'top8', nxt_out['c8'], 'top20', nxt_out['c20'])
print('全49 top12', nxt_out['all_top'])
