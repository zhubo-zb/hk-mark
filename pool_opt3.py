# -*- type: utf-8 -*-
"""列向组合优化 v3：8 个因子（多窗口位置号频 + 列/行/尾 + 冷热），时间切分搜索"""
import json, numpy as np

mo = json.load(open('mo_hist.json'))['draws']
S = np.array([d['special'] for d in mo], int)
dates = [d['date'] for d in mo]
recs = json.load(open('final9.json'))['recs']
idx = {d: i for i, d in enumerate(dates)}
pool = [(idx[r['d']], np.array(r['c'], int), r['sn']) for r in recs if r['d'] in idx]
N = 49
NAMES = ['W5 位置号频', 'W7 位置号频', 'W9 位置号频', 'W5 列频', 'W5 行频',
         'W5 尾频', '冷50', '热10']
NF = len(NAMES)

def feat_at(i, Sp):
    cnt = {}
    for W in (5, 7, 9):
        hp = np.arange(i) % W
        cnt[W] = np.bincount(Sp[:i][hp == i % W] - 1, minlength=N).astype(float)
    c5 = cnt[5]
    cc = np.bincount(np.arange(N) % 7, weights=c5, minlength=7)
    rr = np.bincount(np.arange(N) // 7, weights=c5, minlength=7)
    tt = np.bincount((np.arange(N) + 1) % 10, weights=c5, minlength=10)
    cold = 50 - np.bincount(Sp[max(0, i - 50):i] - 1, minlength=N).astype(float)
    hot = np.bincount(Sp[max(0, i - 10):i] - 1, minlength=N).astype(float)
    raw = np.stack([c5, cnt[7], cnt[9], cc[np.arange(N) % 7], rr[np.arange(N) // 7],
                    tt[(np.arange(N) + 1) % 10], cold, hot], axis=1)
    return np.argsort(np.argsort(raw, axis=0), axis=0).astype(float) / (N - 1)

def build(Sp):
    n = len(pool); F = np.zeros((n, N, NF))
    for t in range(n): F[t] = feat_at(pool[t][0], Sp)
    return F

F = build(S)
y = np.array([p[2] - 1 for p in pool])
pm = np.zeros((len(pool), N), bool)
for t, (_, c, _) in enumerate(pool): pm[t, c - 1] = True
split = int(len(pool) * 2 / 3)
KS = [8, 16, 20, 28]

def ev(w, a, b, kk=KS):
    h = {k: 0 for k in kk}; n = 0
    for t in range(a, b):
        s = (F[t] * w).sum(1)
        s = np.where(pm[t], s, -9)
        o = np.argsort(-s)
        n += 1
        for k in kk:
            if y[t] in o[:k]: h[k] += 1
    return {k: h[k] / n for k in kk}

rng = np.random.default_rng(999)
single = {}
for i, nm in enumerate(NAMES):
    w = np.zeros(NF); w[i] = 1
    single[nm] = dict(train={k: round(v, 4) for k, v in ev(w, 0, split).items()},
                      test={k: round(v, 4) for k, v in ev(w, split, len(pool)).items()})
eq = np.ones(NF) / NF
equal = dict(train={k: round(v, 4) for k, v in ev(eq, 0, split).items()},
             test={k: round(v, 4) for k, v in ev(eq, split, len(pool)).items()})

seeds = rng.dirichlet(np.ones(NF) * 1.3, size=800)
cands = []
for w in seeds:
    tr = ev(w, 0, split, kk=[16, 20])
    cands.append((tr[20] + 0.4 * tr[16], w))
cands.sort(key=lambda x: -x[0])
rows = []
for j, (sc, w) in enumerate(cands[:6]):
    rows.append(dict(i=j, w=[round(float(x), 3) for x in w], score=round(float(sc), 4),
                     train={k: round(v, 4) for k, v in ev(w, 0, split).items()},
                     test={k: round(v, 4) for k, v in ev(w, split, len(pool)).items()},
                     full={k: round(v, 4) for k, v in ev(w, 0, len(pool)).items()}))

# 置换：用最优权重
BEST = np.array(cands[0][1])
def ev_sp(Sp, a, b, w=BEST, kk=[8, 16, 20, 28]):
    Fx = build(Sp); h = {k: 0 for k in kk}; n = 0
    for t in range(a, b):
        s = (Fx[t] * w).sum(1)
        s = np.where(pm[t], s, -9); o = np.argsort(-s); n += 1
        for k in kk:
            if y[t] in o[:k]: h[k] += 1
    return {k: h[k] / n for k in kk}

obs = ev_sp(S, split, len(pool))
perm = {k: [] for k in KS}
R = 50
for r in range(R):
    p = S.copy(); rng.shuffle(p)
    o = ev_sp(p, split, len(pool))
    for k in KS: perm[k].append(o[k])
    if (r + 1) % 10 == 0: print('  perm', r + 1, flush=True)
pres = {k: dict(obs=round(obs[k], 4), med=round(float(np.median(perm[k])), 4),
                q95=round(float(np.percentile(perm[k], 95)), 4),
                p=round(float((np.array(perm[k]) >= obs[k]).mean()), 4)) for k in KS}

# 347 期
s_next = (feat_at(len(S), S) * BEST).sum(1)
nxt = np.array(json.load(open('final9.json'))['next9']['codes'], int)
noise = rng.normal(0, 1e-9, len(nxt))
order = nxt[np.argsort(-(s_next[nxt - 1] + noise))]
nextout = dict(pos=[int(len(S) % W) for W in (5, 7, 9)], w=[round(float(x), 3) for x in BEST],
               pool=list(map(int, order)), c8=list(map(int, order[:8])),
               c16=list(map(int, order[:16]), ), c20=list(map(int, order[:20]),
                                                       ) if False else list(map(int, order[:20])))
json.dump(dict(single=single, equal=equal, cands=rows, perm=pres, next=nextout,
               names=NAMES, split=split, n=len(pool)), open('colopt3.json', 'w'),
          ensure_ascii=False, indent=1)
print('单因子测试段20码:', {nm: single[nm]['test']['20'] for nm in NAMES})
print('等权测试20:', equal['test']['20'])
print('最优权重', nextout['w'], '测试20', rows[0]['test']['20'])
print('置换', json.dumps(pres, ensure_ascii=False))
print('top8', nextout['c8'], 'top20', nextout['c20'])
