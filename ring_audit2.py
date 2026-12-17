# -*- coding: utf-8 -*-
import json, numpy as np
from scipy.stats import chisquare
H = json.load(open('mo_hist.json'))['draws']
ORDER = ['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
sp = np.array([r['special'] for r in H], dtype=int)
ring = (sp - 1) % 12 + 1
N = len(H)
mp = {}
for r in H[-100:]:
    for n, z in zip(list(r['numbers']) + [r['special']], r['zodiac']): mp[n] = z
# 各环码数（2026 表）
codes = {k: [n for n in range(1, 50) if (n - 1) % 12 + 1 == k] for k in range(1, 13)}
print("=== 各环的码数（2026）===")
for k in range(1, 13):
    print(f"  环 {k:>2} {mp.get(k,'?')}  {len(codes[k])} 码  {codes[k]}")

cnt = np.bincount(ring, minlength=13)[1:]
expect = np.array([len(codes[k]) for k in range(1, 13)]) / 49 * N
print(f"\n=== 环位分布 vs 码数隐含 ===")
print(f"{'环':>3}{'生肖':>5}{'实际':>7}{'占比':>8}{'隐含':>7}{'隐含%':>8}{'超':>7}")
for k in range(1, 13):
    print(f"{k:>3}{mp.get(k,'?'):>5}{cnt[k-1]:>7}{cnt[k-1]/N*100:>7.2f}%{expect[k-1]:>7.1f}{expect[k-1]/N*100:>7.2f}%{(cnt[k-1]-expect[k-1])/N*100:>+6.2f}")
print(f"卡方 p = {chisquare(cnt, expect).pvalue:.4f}")

# 从 6 环（牛，本期）之后
for src in [6]:
    nxt = ring[1:][ring[:-1] == src]
    c = np.bincount(nxt, minlength=13)[1:]
    print(f"\n=== 从环 {src}（{mp.get(src)}）之后跳到哪（{len(nxt)} 次）===")
    for k in range(1, 13):
        print(f"   → 环 {k:>2} {mp.get(k,'?'):>3}  {c[k-1]:>3} 次 {c[k-1]/len(nxt)*100:>5.1f}%")

# 最近 30 期
print("\n=== 最近 24 期：期号 特码 环位 生肖 跳 ===")
seq = []
for i in range(N-24, N):
    dd = (ring[i] - ring[i-1]) % 12
    seq.append(dict(issue=H[i]['issue'], date=H[i]['date'], n=int(sp[i]), r=int(ring[i]),
                    sx=mp.get(int(ring[i]), ''), d=int(dd)))
    print(f"  {H[i]['issue']} {H[i]['date']} 特{sp[i]:>2} 环{ring[i]:>2} {mp.get(int(ring[i]),''):>2} Δ{dd:>2}")

json.dump(dict(cnt=cnt.tolist(), expect=[float(x) for x in expect],
               p_ring=float(chisquare(cnt, expect).pvalue), mp={str(k): mp.get(k) for k in range(1,13)},
               codes={str(k): codes[k] for k in range(1, 13)}, seq=seq,
               after6=np.bincount(ring[1:][ring[:-1]==6], minlength=13)[1:].tolist()),
          open('ring_audit2.json','w'), ensure_ascii=False)
print("\nsaved ring_audit2.json")
