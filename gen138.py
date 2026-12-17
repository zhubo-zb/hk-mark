import json
from collections import Counter
ao = json.load(open('ao_draws.json'))
N = len(ao)
S = [d['sp'] for d in ao]
hd = lambda v: min(v//10, 4)
def chi_test(groups):
    base = Counter()
    for c in groups.values(): base.update(c)
    nt = sum(base.values()); out = []
    for name, c in groups.items():
        n = sum(c.values()); chi = 0.0
        for h in range(5):
            e = n*base[h]/nt
            if e > 0: chi += (c[h]-e)**2/e
        out.append((name, n, chi, c))
    return out, base, nt
def show(res, base, nt, label):
    print(label)
    print('  ' + ' '.join(f'{"无条件":>16s}' if False else '') + ' '.join(f'{100*base[h]/nt:5.1f}%' for h in range(5)) + '   <- 无条件基线')
    for name, n, chi, c in res:
        pct = ' '.join(f'{100*c[h]/n:5.1f}%' for h in range(5))
        print(f'  {name:16s} n={n:4d} chi={chi:5.1f}  {pct}')
    print()
g = {f'上期{h}头': Counter() for h in range(5)}
for i in range(1, N): g[f'上期{hd(S[i-1])}头'][hd(S[i])] += 1
res, base, nt = chi_test(g)
show(res, base, nt, '== 上期特码头 → 下期头（df=16，5% 临界 26.30）==')
bands = [(0,5),(6,12),(13,20),(21,40)]
g2 = {f'离25 {lo}-{hi}': Counter() for lo,hi in bands}
for i in range(1, N):
    d_ = abs(S[i-1]-25)
    for lo, hi in bands:
        if lo <= d_ <= hi: g2[f'离25 {lo}-{hi}'][hd(S[i])] += 1; break
show(*chi_test(g2), '== 上期特码离均值 25 多远 → 下期头 ==')
b2 = [(0,0.6),(0.6,0.9),(0.9,1.1),(1.1,1.4),(1.4,9)]
g3 = {f'比值 {lo}-{hi}': Counter() for lo,hi in b2}
for i in range(20, N):
    m = sum(S[i-20:i])/20; r = S[i-1]/m
    for lo, hi in b2:
        if lo <= r < hi: g3[f'比值 {lo}-{hi}'][hd(S[i])] += 1; break
show(*chi_test(g3), '== 上期"特码 ÷ 近20期均值" → 下期头 ==')
print('== 特码 ÷ 均值 的小数部分 → 下期尾（10 组）==')
gt = {k: Counter() for k in range(10)}
for i in range(20, N):
    m = sum(S[i-20:i])/20
    f = (S[i-1]/m) % 1
    gt[int(f*10)][S[i] % 10] += 1
tot = sum(sum(c.values()) for c in gt.values())
b = Counter()
for c in gt.values(): b.update(c)
chi = 0.0
for k in range(10):
    n = sum(gt[k].values())
    for t in range(10):
        e = n*b[t]/tot
        if e > 0: chi += (gt[k][t]-e)**2/e
print(f'  卡方 {chi:.1f}（df=81，5% 临界 101.9）→ {"显著" if chi>101.9 else "不显著"}')
for k in range(10):
    n = sum(gt[k].values())
    row = ' '.join(f'{100*gt[k][t]/n:3.0f}' for t in range(10))
    print(f'  小数.{k} n={n:3d}  下期尾0-9占比%: {row}')
