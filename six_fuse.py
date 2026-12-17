# -*- coding: utf-8 -*-
"""把 38 码池的信息与 LR 生肖模型融合，看能不能给六肖加分"""
import json, math
import numpy as np
from collections import Counter
exec(open('pool1.py').read().split('# ---- 统计 ----')[0])

ORDER = ['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
PR = {int(k): v for k, v in json.load(open('six_prob.json')).items()}
N = len(recs)
START = max(100, min(PR))

class M:
    def __init__(self): self.n = 0; self.h = 0; self.cov = 0.0; self.ret = 0.0; self.nc = 0
    def add(self, codes, sp):
        self.n += 1; self.nc += len(codes); self.cov += len(codes) / 49.0
        if sp in codes:
            self.h += 1; self.ret += 46.0 / len(codes) - 1.0
        else: self.ret -= 1.0
    def rep(self, tag):
        n, cov = self.n, self.cov / self.n
        rate = self.h / n
        z = (rate - cov) * math.sqrt(n / (cov * (1 - cov)))
        print('%-24s n=%d 中%.2f%% 覆盖%.2f%% 超额%+.2f z=%+.2f 均%.1f码 每元%+.2f%%'
              % (tag, n, 100 * rate, 100 * cov, 100 * (rate - cov), z, self.nc / n, 100 * self.ret / n))
        return rate, cov

res = {k: M() for k in ['LR', '池前6(码数)', '池前6(码数+LR破平)', '交集:LR∩池', 'rank和融合', '分段打分融合']}

def rank01(a):
    o = np.argsort(np.argsort(a, kind='stable'))
    return o / (len(a) - 1)

for t in range(START, N):
    pool, ex = build_pool(t); ps = set(pool); y = recs[t]['y']; sp = recs[t]['sp']
    zc = {z: [n for n in range(1, 50) if zod(n, y) == z] for z in ORDER}
    tot = {z: len(zc[z]) for z in ORDER}
    cnt = {z: sum(1 for n in zc[z] if n in ps) for z in ORDER}
    lr = {z: PR[t][i] for i, z in enumerate(ORDER)}
    codes_of = lambda S: sorted(n for z in S for n in zc[z] if n in ps)
    allcodes = lambda S: sorted(n for z in S for n in zc[z])

    l6 = sorted(ORDER, key=lambda z: -lr[z])[:6]
    res['LR'].add(allcodes(l6), sp)

    p6 = sorted(ORDER, key=lambda z: (-cnt[z], tot[z], z))[:6]
    res['池前6(码数)'].add(codes_of(p6), sp)

    p6b = sorted(ORDER, key=lambda z: (-cnt[z], -lr[z]))[:6]
    res['池前6(码数+LR破平)'].add(codes_of(p6b), sp)

    inter = sorted(set(allcodes(l6)) & ps)
    res['交集:LR∩池'].add(inter, sp)

    c = np.array([cnt[z] for z in ORDER], float); l = np.array([lr[z] for z in ORDER])
    f1 = rank01(c) + rank01(l)
    f6 = [ORDER[i] for i in np.argsort(-f1)[:6]]
    res['rank和融合'].add(codes_of(f6), sp)

    f2 = 0.5 * (c - c.min()) / max(1e-9, c.max() - c.min()) + 0.5 * (l - l.min()) / max(1e-9, l.max() - l.min())
    f6b = [ORDER[i] for i in np.argsort(-f2)[:6]]
    res['分段打分融合'].add(codes_of(f6b), sp)

print('=== %d 期（%d-%d），同为当期之前训练 ===' % (N - START, START, N - 1))
for k, v in res.items(): v.rep(k)
