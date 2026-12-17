# -*- coding: utf-8 -*-
"""列向开发 v3：拿列向信号给现有 38 码池重排序，扫描档位，看能否压码数仍过保本线"""
import json, numpy as np

mo = json.load(open('mo_hist.json'))['draws']
S = np.array([d['special'] for d in mo], int)
dates = [d['date'] for d in mo]
iss = [int(d['issue']) for d in mo]
F = json.load(open('final9.json'))
recs = F['recs']

# 期号对齐：recs 里 p 是期号后三位? 用日期对齐
idx_of = {d: i for i, d in enumerate(dates)}
pool, act, pos = [], [], []
for r in recs:
    i = idx_of.get(r['d'])
    if i is None: continue
    pool.append((i, r['c'], r['sn']))
print('对齐', len(pool), '期', dates[pool[0][0]], dates[pool[-1][0]])

W = 5   # 澳彩列向最优窗口
def colscore(i, k=49):
    """当前位置 i%W 下，每个号的历史条件频率（只用 i 之前）"""
    hp = np.arange(i) % W
    sel = S[:i][hp == i % W]
    return (np.bincount(sel - 1, minlength=49) + 0.5) / (len(sel) + 24.5)

Ks = [8, 12, 16, 20, 24, 28, 32, 36, 38]
stat = {k: [0, 0, 0] for k in Ks}      # hits, n, 平均码数
dist = []
for i, c, sn in pool:
    w = colscore(i)
    c = np.array(c, int)
    order = c[np.argsort(-w[c - 1])]      # 池内按列向权重排序
    dist.append(len(c))
    for k in Ks:
        kk = min(k, len(order))
        stat[k][1] += 1
        stat[k][2] += kk
        if sn in order[:kk]: stat[k][0] += 1

tab = {}
for k in Ks:
    h, n, tot = stat[k]
    r = h / n; ec = tot / n
    tab[k] = dict(k=k, avg_codes=round(ec, 2), rate=round(r, 4),
                  breakeven=round(ec / 46, 4),
                  edge=round(r - ec / 46, 4),
                  ret=round(r * 46 / ec - 1, 4))

# 基线：池内随机排序（同码数）做对照
rng = np.random.default_rng(7)
base = {}
for trial in range(30):
    bs = {k: [0, 0] for k in Ks}
    for i, c, sn in pool:
        c = np.array(c, int); c = c[rng.permutation(len(c))]
        for k in Ks:
            kk = min(k, len(c)); bs[k][1] += 1
            if sn in c[:kk]: bs[k][0] += 1
    for k in Ks:
        base.setdefault(k, []).append(bs[k][0] / bs[k][1])
for k in Ks:
    tab[k]['rand_rate'] = round(float(np.mean(base[k])), 4)
    tab[k]['rand_q95'] = round(float(np.percentile(base[k], 95)), 4)

json.dump(dict(tab=tab, W=W, n=len(pool)), open('coldev3.json', 'w'), ensure_ascii=False, indent=1)
for k in Ks:
    t = tab[k]
    print('k=%2d 码%5.2f 中%5.1f%% 保本%5.1f%% 差%+5.1f 每元%+6.1f%% 随机%5.1f%%' % (
        k, t['avg_codes'], t['rate'] * 100, t['breakeven'] * 100, t['edge'] * 100,
        t['ret'] * 100, t['rand_rate'] * 100))
print('池均值', np.mean(dist))
