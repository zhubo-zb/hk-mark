# -*- coding: utf-8 -*-
"""列向开发：把开奖排成矩阵，沿"列"方向做检验与建模"""
import json, numpy as np
from scipy import stats

mo = json.load(open('mo_hist.json'))['draws']
hk = json.load(open('hk_hist.json'))['draws']
S_mo = np.array([d['special'] for d in mo], int)
S_hk = np.array([d['special'] for d in hk], int)

def col7(S):
    return (S - 1) % 7           # 7x7 格盘的列
def row7(S):
    return (S - 1) // 7

def chi_p(cnt):
    cnt = np.asarray(cnt, float)
    e = cnt.sum() / len(cnt)
    if e < 5: return 1.0
    return float(stats.chi2_contingency(np.vstack([cnt, np.full(len(cnt), e)]))[1]) if False else float(stats.chisquare(cnt, np.full(len(cnt), e))[1])

out = {}

# ---- A. 7x7 列序列 ----
for name, S in (('mo', S_mo), ('hk', S_hk)):
    c = col7(S)
    a = {}
    a['col_chi_p'] = round(chi_p(np.bincount(c, minlength=7)), 4)
    a['col_cnt'] = np.bincount(c, minlength=7).tolist()
    # 转移
    T = np.zeros((7, 7))
    for i in range(len(c) - 1): T[c[i], c[i+1]] += 1
    a['trans_p'] = round(float(stats.chi2_contingency(T)[1]), 4)
    a['repeat'] = round(float((c[1:] == c[:-1]).mean()), 4)          # 同列重复率 vs 1/7
    a['diff_cnt'] = np.bincount((c[1:] - c[:-1]) % 7, minlength=7).tolist()
    a['diff_p'] = round(chi_p(np.bincount((c[1:] - c[:-1]) % 7, minlength=7)), 4)
    # 行(位次)方向也测一遍作对照
    r = row7(S)
    a['row_chi_p'] = round(chi_p(np.bincount(r, minlength=7)), 4)
    # 自相关 lag 1..30
    cc = []
    cs = c - c.mean()
    v = (cs ** 2).sum()
    for L in range(1, 31):
        cc.append(round(float((cs[:-L] * cs[L:]).sum() / v), 4))
    a['autocorr'] = cc
    a['autocorr_max'] = max(cc)
    a['autocorr_arg'] = int(np.argmax(np.abs(cc))) + 1
    out[name] = a

# ---- B/C. 期号位置（期号 mod W）条件分布 + 选号回测 ----
res_b = {}
for name, S in (('mo', S_mo), ('hk', S_hk)):
    b = {}
    for W in (5, 7, 9, 12, 15):
        pos = np.arange(len(S)) % W
        tab = np.zeros((W, 49))
        for i, s in enumerate(S): tab[pos[i], s - 1] += 1
        e = tab.sum(axis=1, keepdims=True) / 49.0
        exp = np.repeat(e, 49, axis=1)
        small = exp < 5
        keep = tab.sum(axis=0).sum() * 0
        # 卡方只在单元格足够大时可信；仅取期望>=5 的单元格做合并近似
        mask = (exp >= 5) & (tab >= 0)
        stat = ((tab[mask] - exp[mask]) ** 2 / exp[mask]).sum()
        df = int(mask.sum()) - (W - 1) - 1
        p = float(1 - stats.chi2.cdf(stat, max(df, 1)))
        b['W%d' % W] = dict(p=round(p, 4), df=df, cells=int(mask.sum()),
                            emin=round(float(exp.min()), 2))
    out['pos_' + name] = b

# ---- C. 位置条件选号器 walk-forward（无泄漏）----
def walk(S, W, topk=36, prior=200.0):
    n = len(S); hits = 0; used = 0; tot = 0
    for i in range(60, n):
        pos = i % W
        hist = S[:i]
        hp = np.arange(i) % W
        cnt = np.zeros(W * 49).reshape(W, 49)
        sel = hist[hp == pos]
        for s in sel: cnt[pos, s - 1] += 1
        p = (cnt[pos] + 0.5) / (len(sel) + 0.5 * 49)
        top = np.argsort(-p)[:topk] + 1
        used += 1
        if S[i] in top: hits += 1
    return dict(hits=hits, n=used, rate=round(hits / used, 4), k=topk)

out['wf'] = {}
for name, S in (('mo', S_mo), ('hk', S_hk)):
    for W in (5, 7, 9, 12, 15):
        out['wf']['%s_W%d' % (name, W)] = walk(S, W)

# ---- D. 列转移选号：预测列 -> 该列 7 码 ----
def colpred(S):
    c = col7(S); n = len(c); hit = 0; use = 0
    for i in range(60, n):
        prev = c[i - 1]
        # 历史中 prev 之后落到哪列
        nxt = c[1:]
        sel = nxt[np.array([c[j] for j in range(n - 1)]) == prev]
        if len(sel) == 0: use += 1; continue
        mode = np.bincount(sel, minlength=7).argmax()
        nums = np.array([mode + 1 + 7 * k for k in range(7)])
        use += 1
        if S[i] in nums: hit += 1
    return dict(hits=hit, n=use, rate=round(hit / use, 4))

out['colpred_mo'] = colpred(S_mo)
out['colpred_hk'] = colpred(S_hk)

# ---- 置换：打乱号码序列后重跑最优统计量 ----
rng = np.random.default_rng(20261213)
def best_stat(S):
    c = col7(S)
    p1 = chi_p(np.bincount(c, minlength=7))
    p2 = float(stats.chi2_contingency(np.array([[np.sum((c[:-1] == i) & (c[1:] == j)) for j in range(7)] for i in range(7)]))[1]) if len(c) > 50 else 1.0
    return min(p1, p2)

obs_mo = best_stat(S_mo); obs_hk = best_stat(S_hk)
null_mo = []; null_hk = []
for _ in range(300):
    perm = S_mo.copy(); rng.shuffle(perm); null_mo.append(best_stat(perm))
    perm = S_hk.copy(); rng.shuffle(perm); null_hk.append(best_stat(perm))
null_mo = np.array(null_mo); null_hk = np.array(null_hk)
out['perm'] = dict(
    obs_mo=round(obs_mo, 4), obs_hk=round(obs_hk, 4),
    med_mo=round(float(np.median(null_mo)), 4), med_hk=round(float(np.median(null_hk)), 4),
    q5_mo=round(float(np.percentile(null_mo, 5)), 4), q5_hk=round(float(np.percentile(null_hk, 5)), 4),
    adj_mo=round(float((null_mo <= obs_mo).mean()), 4),
    adj_hk=round(float((null_hk <= obs_hk).mean()), 4))

json.dump(out, open('coldev.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
