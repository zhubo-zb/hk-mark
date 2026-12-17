# -*- coding: utf-8 -*-
"""列向开发 v2：修掉列转移规则的未来泄漏，加置换检验"""
import json, numpy as np
from scipy import stats

mo = json.load(open('mo_hist.json'))['draws']
hk = json.load(open('hk_hist.json'))['draws']
S_mo = np.array([d['special'] for d in mo], int)
S_hk = np.array([d['special'] for d in hk], int)
col7 = lambda S: (S - 1) % 7

def colpred(S, start=60):
    """只用 i 之前的历史：看历史里 c[j]==prev 时下一期列是啥（j 最大到 i-2）"""
    c = col7(S); n = len(c); hit = 0; use = 0
    for i in range(start, n):
        prev = c[i - 1]
        back = c[1:i]                       # 下一期列只取到 i-1，即 j=0..i-2
        prevs = c[0:i - 1]
        sel = back[prevs == prev]
        if len(sel) < 10:
            use += 1; continue              # 样本太少就当成放弃（不计命中）
        mode = np.bincount(sel, minlength=7).argmax()
        nums = mode + 1 + 7 * np.arange(7)
        use += 1
        if S[i] in nums: hit += 1
    return hit, use

h_mo, n_mo = colpred(S_mo); h_hk, n_hk = colpred(S_hk)
base_mo = h_mo / n_mo; base_hk = h_hk / n_hk
rng = np.random.default_rng(20261213)

def null_rate(S, R=200):
    out = []
    p = S.copy()
    for _ in range(R):
        rng.shuffle(p)
        h, n = colpred(p)
        out.append(h / n)
    return np.array(out)

nl_mo = null_rate(S_mo); nl_hk = null_rate(S_hk)
res = dict(
    mo=dict(hits=h_mo, n=n_mo, rate=round(base_mo, 4), rand=round(1 / 7, 4),
            breakeven=round(7 / 46, 4),
            null_med=round(float(np.median(nl_mo)), 4),
            null_q95=round(float(np.percentile(nl_mo, 95)), 4),
            null_max=round(float(nl_mo.max()), 4),
            p=round(float((nl_mo >= base_mo).mean()), 4)),
    hk=dict(hits=h_hk, n=n_hk, rate=round(base_hk, 4), rand=round(1 / 7, 4),
            breakeven=round(7 / 46, 4),
            null_med=round(float(np.median(nl_hk)), 4),
            null_q95=round(float(np.percentile(nl_hk, 95)), 4),
            null_max=round(float(nl_hk.max()), 4),
            p=round(float((nl_hk >= base_hk).mean()), 4)))

# 同期位置条件选号器（36码）也做置换，确认它不是运气
def walk(S, W, topk=36, start=60):
    n = len(S); hits = 0; used = 0
    pos_all = np.arange(n) % W
    tab = np.zeros((W, 49))
    for i in range(start, n):
        pt = pos_all[i]
        sel = S[:i][pos_all[:i] == pt]
        p = (np.bincount(sel - 1, minlength=49) + 0.5) / (len(sel) + 24.5)
        top = np.argsort(-p)[:topk] + 1
        used += 1
        if S[i] in top: hits += 1
    return hits / used

wfperm = {}
for name, S in (('mo', S_mo), ('hk', S_hk)):
    for W in (5, 7, 9):
        obs = walk(S, W); p = S.copy(); nl = []
        for _ in range(80):
            rng.shuffle(p); nl.append(walk(p, W))
        nl = np.array(nl)
        wfperm['%s_W%d' % (name, W)] = dict(obs=round(obs, 4),
            med=round(float(np.median(nl)), 4), q95=round(float(np.percentile(nl, 95)), 4),
            p=round(float((nl >= obs).mean()), 4))
res['wf_perm'] = wfperm
json.dump(res, open('coldev2.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
