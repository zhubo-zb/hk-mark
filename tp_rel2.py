# -*- coding: utf-8 -*-
"""补：同期生肖重叠结构（正确零假设：49 码无放回抽 7 个）+ 12x12 转移明细"""
import json, numpy as np
from scipy import stats

mo = json.load(open('mo_hist.json'))['draws']
ORDER = ['鼠', '牛', '虎', '兔', '龙', '蛇', '马', '羊', '猴', '鸡', '狗', '猪']
zs = np.array([[ORDER.index(z) for z in d['zodiac']] for d in mo], int)
n = len(zs)

diff_cnt = np.array([len(set(z.tolist())) for z in zs])
dist = np.bincount(diff_cnt, minlength=8)

rng = np.random.default_rng(7)
zmap = np.array([i % 12 for i in range(49)])
sim = []
for _ in range(4000):
    pick = rng.choice(49, size=7, replace=False)
    sim.append(len(set(zmap[pick].tolist())))
simd = np.bincount(np.array(sim), minlength=8)
sim_mean = float(np.mean(sim))

in_plain = np.array([zs[i, 6] in set(zs[i, :6].tolist()) for i in range(n)])
rnd = rng.integers(0, 7, size=n)
in_plain_null = np.array([zs[i, rnd[i]] in set(np.delete(zs[i], rnd[i]).tolist()) for i in range(n)])

T = np.zeros((12, 12))
for i in range(n - 1): T[zs[i, 6], zs[i + 1, 6]] += 1
p_trans = float(stats.chi2_contingency(T)[1])
ji, niu = ORDER.index('鸡'), ORDER.index('牛')
cell_ji_niu = int(T[ji, niu])
exp_cell = float(T.sum() / 144)

d345, d346 = mo[-2], mo[-1]
out = dict(
    n=n, diffdist=dist.tolist(), simdist=simd.tolist(),
    mean_diff=round(float(diff_cnt.mean()), 3), mean_sim=round(sim_mean, 3),
    in_plain=round(float(in_plain.mean()), 4), in_plain_null=round(float(in_plain_null.mean()), 4),
    trans=T.astype(int).tolist(), trans_p=round(p_trans, 4),
    cell_ji_niu=cell_ji_niu, exp_cell=round(exp_cell, 2),
    d345=dict(issue=d345['issue'], date=d345['date'], nums=d345['numbers'], sp=d345['special'],
              zod=d345['zodiac'][:6], spz=d345['zodiac'][6]),
    d346=dict(issue=d346['issue'], date=d346['date'], nums=d346['numbers'], sp=d346['special'],
              zod=d346['zodiac'][:6], spz=d346['zodiac'][6]),
)
json.dump(out, open('tprel2.json', 'w'), ensure_ascii=False, indent=1)
print('实测不同肖', out['mean_diff'], '无放回模拟', out['mean_sim'])
print('分布 实测', dist.tolist())
print('分布 模拟', simd.tolist())
print('特肖在平码肖里', out['in_plain'], '随机标签', out['in_plain_null'])
print('转移 p', p_trans, '鸡->牛', cell_ji_niu, '期望', round(exp_cell, 2))
