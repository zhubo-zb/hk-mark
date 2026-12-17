# -*- coding: utf-8 -*-
"""38 码池 + LR 生肖：全段（含 334-346 新期）回测，重点看「LR 六肖 ∩ 38 池」能否少码不掉分"""
import json, math
import numpy as np
exec(open('pool1.py').read().split('# ---- 统计 ----')[0])

NEW = [('2026-11-30',334,24),('2026-12-01',335,22),('2026-12-02',336,2),('2026-12-03',337,2),
       ('2026-12-04',338,42),('2026-12-05',339,14),('2026-12-06',340,27),('2026-12-07',341,4),
       ('2026-12-08',342,12),('2026-12-09',343,1),('2026-12-10',344,13),('2026-12-11',345,46),
       ('2026-12-12',346,18)]
for d, p, n in NEW:
    recs.append(dict(d=d, y=int(d[:4]), p=p, sp=n, sn=[], sz=zod(n, int(d[:4]))))
N = len(recs)

ORDER = ['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
PR = {int(k): v for k, v in json.load(open('six_prob.json')).items()}
START = 100

def codes_of(S, y, ps=None):
    out = []
    for z in S:
        for n in range(1, 50):
            if zod(n, y) == z and (ps is None or n in ps): out.append(n)
    return sorted(out)

class M:
    def __init__(self): self.rec = []
    def add(self, codes, sp):
        self.rec.append((len(codes), sp in codes))
    def stat(self, tag=''):
        n = len(self.rec)
        h = sum(1 for c, ok in self.rec if ok)
        cov = sum(c for c, _ in self.rec) / (49 * n)
        rate = h / n
        z = (rate - cov) * math.sqrt(n / (cov * (1 - cov)))
        ret = sum(46.0 / c - 1.0 if ok else -1.0 for c, ok in self.rec) / n
        brk = sum(c for c, _ in self.rec) / n / 46
        if tag:
            print('%-18s n=%d 中%.2f%% 覆盖%.2f%% 超额%+.2f z=%+.2f 均%.1f码 保本%.2f%% 每元%+.2f%%'
                  % (tag, n, 100 * rate, 100 * cov, 100 * (rate - cov), z,
                     sum(c for c, _ in self.rec) / n, 100 * brk, 100 * ret))
        return dict(n=n, rate=rate, cov=cov, z=z, ret=ret, nc=sum(c for c, _ in self.rec) / n)

R = {k: M() for k in ['LR六肖', '38池', 'LR∩池', 'LR∩池(去热尾)', '池前6+LR破平']}
for t in range(START, N - 1):   # 到 2460（含新期，最后一期 2460 是 346）
    pool, ex = build_pool(t); ps = set(pool); y = recs[t]['y']; sp = recs[t]['sp']
    lr = {z: PR[t][i] for i, z in enumerate(ORDER)}
    tot = {z: sum(1 for n in range(1, 50) if zod(n, y) == z) for z in ORDER}
    cnt = {z: sum(1 for n in range(1, 50) if zod(n, y) == z and n in ps) for z in ORDER}
    l6 = sorted(ORDER, key=lambda z: -lr[z])[:6]
    R['LR六肖'].add(codes_of(l6, y), sp)
    R['38池'].add(sorted(ps), sp)
    R['LR∩池'].add(sorted(set(codes_of(l6, y)) & ps), sp)
    p6 = sorted(ORDER, key=lambda z: (-cnt[z], -lr[z]))[:6]
    R['池前6+LR破平'].add(codes_of(p6, y, ps), sp)
    # 交集 + 只保留池内码数 >=2 的肖（防止把整个肖只剩 1 码也算进来）
    l6b = [z for z in l6 if cnt[z] >= 2] or l6
    R['LR∩池(去热尾)'].add(sorted(set(codes_of(l6b, y)) & ps), sp)

print('=== %d 期（%d-%d，全段含 334-346）===' % (N - START - 1, START, N - 2))
out = {}
for k, v in R.items():
    out[k] = v.stat(k)
print()
for k, v in R.items():
    print(k, '分年:', ' '.join('%d:%.2f%%' % (yy, 100 * sum(1 for c, ok in v.rec[a:b] if ok) / (b - a))
        for yy, a, b in [(2020, 0, 231), (2021, 231, 585), (2022, 585, 940)]))
json.dump(out, open('six_fuse.json', 'w'), ensure_ascii=False)
