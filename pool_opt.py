# -*- coding: utf-8 -*-
"""列向组合优化：6 个打分器按时间切分做权重搜索，OOS 检验"""
import json, numpy as np

mo = json.load(open('mo_hist.json'))['draws']
S = np.array([d['special'] for d in mo], int)
dates = [d['date'] for d in mo]
F9 = json.load(open('final9.json'))
recs = F9['recs']
idx_of = {d: i for i, d in enumerate(dates)}
pool = [(idx_of[r['d']], np.array(r['c'], int), r['sn']) for r in recs if r['d'] in idx_of]
W = 5
NF = 6
N = 49

def build():
    n = len(pool)
    feat = np.zeros((n, N, NF)); pmas = np.zeros((n, N), bool)
    y = np.array([p[2] for p in pool]) - 1
    for t, (i, c, sn) in enumerate(pool):
        hp = np.arange(i) % W
        sel = S[:i][hp == i % W]
        cnt49 = np.bincount(sel - 1, minlength=N).astype(float)
        # 列/行/尾 频
        cc = np.bincount((np.arange(N)) % 7, weights=cnt49, minlength=7)
        rr = np.bincount((np.arange(N)) // 7, weights=cnt49, minlength=7)
        tt = np.bincount((np.arange(N) + 1) % 10, weights=cnt49, minlength=10)
        rec = S[max(0, i - 50):i]
        cold = 50 - np.bincount(rec - 1, minlength=N).astype(float)
        hot = np.bincount(S[max(0, i - 10):i] - 1, minlength=N).astype(float)
        raw = np.stack([cnt49,
                        cc[(np.arange(N)) % 7],
                        rr[(np.arange(N)) // 7],
                        tt[(np.arange(N) + 1) % 10],
                        cold, hot], axis=1)
        # rank 归一化 0..1
        rk = np.argsort(np.argsort(raw, axis=0), axis=0).astype(float) / (N - 1)
        feat[t] = rk
        pmas[t, c - 1] = True
    return feat, pmas, y, n

feat, pmas, y, n = build()
print('期数', n, '特征', feat.shape)
NAMES = ['位置号频', '位置列频', '位置行频', '位置尾频', '冷50', '热10']

split = int(n * 2 / 3)
KS = [8, 16, 20, 28]

def evaluate(w, a, b, ks=KS):
    """在 [a,b) 上，池内按组合分排序取 top k"""
    res = {k: [0, 0] for k in ks}
    for t in range(a, b):
        sc = (feat[t] * w).sum(axis=1)
        sc = np.where(pmas[t], sc, -9)
        order = np.argsort(-sc)
        for k in ks:
            res[k][1] += 1
            if y[t] in order[:k]: res[k][0] += 1
    return {k: res[k][0] / res[k][1] for k in ks}

rng = np.random.default_rng(20261213)
# 单一因子基线（各自权重取 1）
single = {}
for i, nm in enumerate(NAMES):
    w = np.zeros(NF); w[i] = 1
    single[nm] = {k: round(v, 4) for k, v in evaluate(w, 0, n).items()}
# 池内随机基线
rnd = {}
for k in KS:
    h = 0
    for t in range(n):
        c = np.arange(n)[t]
        pm = np.where(pmas[t])[0]
        pick = rng.choice(pm, size=min(k, len(pm)), replace=False)
        if y[t] in pick: h += 1
    rnd[k] = round(h / n, 4)

# 权重搜索（训练段），只优化 20 码档
seeds = rng.dirichlet(np.ones(NF) * 1.2, size=600)
best = []
for w in seeds:
    tr = evaluate(w, 0, split, ks=[20])
    # 目标：训练段 20 码命中率，要求也照顾 8/16
    tr2 = evaluate(w, 0, split, ks=[16])
    score = tr[20] * 1.0 + tr2[16] * 0.5
    best.append((score, w))
best.sort(key=lambda x: -x[0])
top = [w for _, w in best[:8]]
print('训练段最优 score=%.4f' % best[0][0])

out = dict(single=single, rand=rnd, n=n, split=split, names=NAMES, KS=KS,
           train={}, test={}, full={})
# 逐个 top 权重在训练/测试/全样本
rows = []
for j, w in enumerate(top):
    tr = evaluate(w, 0, split); te = evaluate(w, split, n); fl = evaluate(w, 0, n)
    rows.append(dict(idx=j, w=[round(float(x), 3) for x in w], train=tr, test=te, full=fl))
out['cands'] = rows

# 等权组合 & 池内纯列向（因子1）
equal = np.ones(NF) / NF
out['equal'] = dict(train=evaluate(equal, 0, split), test=evaluate(equal, split, n), full=evaluate(equal, 0, n))
json.dump(out, open('colopt.json', 'w'), ensure_ascii=False, indent=1)

print('单一因子（全样本 8/16/20/28）')
for nm in NAMES: print(' %-6s' % nm, {k: round(v, 4) for k, v in single[nm].items()})
print('池内随机', rnd)
print('等权 训练', {k: round(v, 4) for k, v in out['equal']['train'].items()},
      '测试', {k: round(v, 4) for k, v in out['equal']['test'].items()})
print('候选（训练→测试 20码）:')
for r in rows:
    print('  #%d w=%s 训练20=%.4f 测试20=%.4f 测试16=%.4f 全20=%.4f' % (
        r['idx'], r['w'], r['train'][20], r['test'][20], r['test'][16], r['full'][20]))
