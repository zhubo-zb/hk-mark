# -*- coding: utf-8 -*-
# 环位审计：环位 r = (特码 - 1) mod 12 + 1（1~12，每年与生肖一一绑定，跨年绑定会变但环编号恒定）
# 研究期与期之间环位怎么跳
import json, numpy as np
from scipy.stats import chisquare
H = json.load(open('mo_hist.json'))['draws']
ORDER = ['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
sp = np.array([r['special'] for r in H], dtype=int)
iss = [r['issue'] for r in H]; dt = [r['date'] for r in H]
ring = (sp - 1) % 12 + 1            # 1..12
sx = [ORDER.index(r['zodiac'][-1]) + 1 for r in H]   # 生肖环位 1..12
N = len(H)
print(f"期数 {N}  {dt[0]} ~ {dt[-1]}")
print(f"最新一期 {iss[-1]} {dt[-1]} 特码 {sp[-1]} 生肖 {H[-1]['zodiac'][-1]} 环位 {ring[-1]}")

# 环位与生肖的当年代际对应（2026）
print("\n2026 年 环位 ↔ 生肖 绑定：")
mp = {}
for r in H[-100:]:
    for n, z in zip(list(r['numbers'])+[r['special']], r['zodiac']): mp[n] = z
for k in range(1, 13):
    print(f"  环位 {k:>2} = {mp.get(k,'?')}  （号 {k}）", end='')
    if k % 4 == 0: print()
print()

# 1) 跳跃量分布
d = ((ring[1:] - ring[:-1]) % 12)         # 0..11，0=同环
N1 = len(d)
cnt = np.bincount(d, minlength=12)
print(f"\n=== 1. 环位跳跃量 Δ 分布（n={N1}）===")
print(f"{'Δ':>4}{'次':>6}{'实际':>8}{'随机':>8}{'差':>8}")
for k in range(12):
    print(f"{k:>4}{cnt[k]:>6}{cnt[k]/N1*100:>7.2f}%{100/12:>7.2f}%{(cnt[k]/N1*100-100/12):>+7.2f}")
print(f"卡方 p = {chisquare(cnt, np.full(12, N1/12)).pvalue:.4f}")
print(f"单向偏置：顺时针(1~5 步) {(d[d<=5].size)/N1*100:.2f}%  逆时针(7~11 步) {(d[(d>=7)].size)/N1*100:.2f}%  同环(0) {cnt[0]/N1*100:.2f}%")

# 2) 转移矩阵
M = np.zeros((13, 13))
for i in range(N-1): M[ring[i], ring[i+1]] += 1
print("\n=== 2. 12×12 环位转移 ===")
tot = M[1:, 1:].sum()
exp = np.outer(M[1:, 1:].sum(1), M[1:, 1:].sum(0)) / tot
chi = ((M[1:, 1:] - exp) ** 2 / np.where(exp == 0, 1, exp)).sum()
from scipy.stats import chi2
df = 11 * 11
print(f"卡方 p = {1 - chi2.cdf(chi, df):.4f}  (χ²={chi:.1f}, df={df})")
print("每环最常跳到哪（行=上期环位，列=下期）")
for i in range(1, 13):
    row = M[i, 1:]
    top = np.argsort(-row)[:2] + 1
    print(f"  从 {i:>2} 环（{mp.get(i,'?')}）最常跳 → {top[0]:>2} 环 {row[top[0]-1]/row.sum()*100:.1f}%  / 次 {top[1]:>2} 环 {row[top[1]-1]/row.sum()*100:.1f}%")

# 3) 二阶：Δ_t | Δ_{t-1}
print("\n=== 3. 二阶：上一步跳几 → 下一步跳几 ===")
d2 = d[:-1]; d3 = d[1:]
M2 = np.zeros((12, 12))
for a, b in zip(d2, d3): M2[a, b] += 1
chi2s = 0; t2 = M2.sum()
exp2 = np.outer(M2.sum(1), M2.sum(0)) / t2
chi2s = ((M2 - exp2) ** 2 / np.where(exp2 == 0, 1, exp2)).sum()
print(f"卡方 p = {1 - chi2.cdf(chi2s, 11*11):.4f}")
print("  上一步 0（同环）之后：下一步 Δ 分布", np.round(M2[0]/M2[0].sum()*100, 1))
print("  上一步 +1 之后：", np.round(M2[1]/M2[1].sum()*100, 1))

# 4) 各环出现次数与间隔
print("\n=== 4. 12 个环各自的出现与间隔 ===")
print(f"{'环':>4}{'生肖':>6}{'次数':>7}{'占比':>8}{'平均间隔':>10}{'同环间隔众数':>14}")
intervals_all = []
for k in range(1, 13):
    pos = np.where(ring == k)[0]
    gap = np.diff(pos) if len(pos) > 1 else np.array([0])
    mode = int(np.bincount(gap).argmax()) if gap.size else 0
    intervals_all.append(gap)
    print(f"{k:>4}{mp.get(k,'?'):>6}{len(pos):>7}{len(pos)/N*100:>7.2f}%{gap.mean():>10.1f}{mode:>14}")

# 5) lag 自相关（环位序列的周期性）
print("\n=== 5. 环位序列的滞后相关（找周期）===")
z = ring - ring.mean()
print(f"{'lag':>5}{'r':>8}")
for L in range(1, 25):
    a = z[:-L]; b = z[L:]
    r = (a*b).sum() / np.sqrt((a*a).sum() * (b*b).sum())
    print(f"{L:>5}{r:>8.4f}", end='')
    if L % 6 == 0: print()
print()

# 6) 用户的具体实例：马(环位1)之后
print("\n=== 6. 实例：从马（环位 1）之后跳到哪 ===")
nxt = ring[1:][ring[:-1] == 1]
c = np.bincount(nxt, minlength=13)[1:]
print(f"  历史 {len(nxt)} 次「上一期是马」，下期环位分布：")
for k in range(1, 13):
    print(f"    → 环位 {k:>2}（{mp.get(k,'?')}）  {c[k-1]:>3} 次  {c[k-1]/len(nxt)*100:>5.1f}%")

json.dump(dict(N=N, delta=cnt.tolist(), p_delta=float(chisquare(cnt, np.full(12, N1/12)).pvalue),
               p_trans=float(1-chi2.cdf(chi, 121)), p_d2=float(1-chi2.cdf(chi2s, 121)),
               mat=M[1:, 1:].astype(int).tolist(), map13={str(k): mp.get(k) for k in range(1,13)},
               after1=c.tolist(), last=dict(issue=iss[-1], date=dt[-1], special=int(sp[-1]),
                                            zodiac=H[-1]['zodiac'][-1], ring=int(ring[-1])),
               same=cnt[0]/N1), open('ring_audit.json','w'), ensure_ascii=False)
print("\nsaved ring_audit.json")
