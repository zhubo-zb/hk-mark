import json, math
ao = json.load(open('ao_draws.json'))
N = len(ao)
S = [d['sp'] for d in ao]
print('== A. 跑圆检验：本期特码 = 前 lag 期的特码，lag 1-98 ==')
best = []
for lag in range(1, 99):
    hit = tot = 0
    for i in range(lag, N):
        tot += 1
        if S[i] == S[i-lag]: hit += 1
    p = hit/tot; base = 1/49
    z = (p-base)/math.sqrt(base*(1-base)/tot)
    best.append((z, lag, 100*p, tot))
best.sort(reverse=True)
print('  单个 lag 的理论命中 2.04%；z>3 才算真周期（98 次比较）')
for z, lag, p, t in best[:8]:
    print(f'  lag={lag:2d}  命中 {p:4.2f}%  z={z:+.2f}  n={t}')
print(f'  98 个 lag 里最高的 z 是 {best[0][0]:+.2f}')
print()
print('== B. 圆周模型：从当期特码出发，走固定步长 s 格，落在圆周上 ==')
print('  49 格圆周，落点 = (sp + s - 1) mod 49 + 1；单点理论 2.04%，±1 邻域理论 6.12%')
for s, name in [(3,'π取整=3'), (1,'1'), (2,'2'), (4,'4'), (19,'黄金角137.5°→18.7≈19'), (16,'49/π=15.6≈16'), (49,'绕一圈49')]:
    h1 = h2 = t = 0
    for i in range(1, N):
        t += 1
        land = (S[i-1]-1+s) % 49 + 1
        if S[i] == land: h1 += 1
        if abs(S[i]-land) <= 1 or abs(S[i]-land) == 48: h2 += 1
    print(f'  步长 {s:2d}（{name}）  落点命中 {100*h1/t:4.2f}%  ±1邻域 {100*h2/t:4.2f}%')
print()
print('== C. 用 π 的小数位当步长序列（3,1,4,1,5,9,2,6,5,3,5,8,9,7,9,3,...）==')
PI = '31415926535897932384626433832795028841971693993751058209749445923078164062862089986280348253421170679'
step = [int(c) for c in PI]
h1 = h2 = t = 0
for i in range(1, N):
    s = step[(i-1) % len(step)] or 1
    t += 1
    land = (S[i-1]-1+s) % 49 + 1
    if S[i] == land: h1 += 1
    if abs(S[i]-land) <= 1 or abs(S[i]-land) == 48: h2 += 1
print(f'  π 小数位步长  落点命中 {100*h1/t:4.2f}%（理论 2.04%）  ±1邻域 {100*h2/t:4.2f}%（理论 6.12%）')
print()
print('== D. 累积角位移：从上期特码起，每期累加 π 格（累积 3,6,9,12...）==')
for k in (1, 2, 3, 4):
    h1 = t = 0
    acc = 0
    for i in range(1, N):
        acc += 3.14*k
        t += 1
        land = (S[i-1]-1+ int(acc)) % 49 + 1
        if S[i] == land: h1 += 1
    print(f'  每期累加 {3.14*k:.2f} 格  命中 {100*h1/t:4.2f}%')
