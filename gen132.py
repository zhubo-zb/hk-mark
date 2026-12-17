import json, math
from collections import Counter, defaultdict
ao = json.load(open('ao_draws.json'))
seq = [(d['period'], d['date'], d['sp']) for d in ao]
hd = lambda v: min(v//10, 4)
H = [hd(s[2]) for s in seq]
n = len(H)
M = [[0]*5 for _ in range(5)]
for i in range(n-1): M[H[i]][H[i+1]] += 1
rs = [sum(r) for r in M]; cs = [sum(M[i][j] for i in range(5)) for j in range(5)]
chi = sum((M[i][j]-rs[i]*cs[j]/sum(rs))**2/(rs[i]*cs[j]/sum(rs)) for i in range(5) for j in range(5) if rs[i] and cs[j])
print('== 澳彩特码头位一阶转移（%d 期，%d 个转移）==' % (n, n-1))
print('上行=上期头，列=本期头；每格 次数/占比（行内）')
print('%-6s %s' % ('', ''.join('%13s' % ('本期%d头' % j) for j in range(5))))
for i in range(5):
    row = ''.join('%13s' % ('%3d / %4.1f%%' % (M[i][j], 100*M[i][j]/rs[i])) for j in range(5))
    print('%-6s %s' % ('%d头' % i, row))
print('卡方 %.2f（df=16，5%% 临界 26.30）→ %s' % (chi, '显著' if chi > 26.30 else '不显著，独立'))
print()
up = dn = eq = 0; jump = Counter()
for i in range(n-1):
    dd = H[i+1]-H[i]
    jump[abs(dd)] += 1
    if dd > 0: up += 1
    elif dd < 0: dn += 1
    else: eq += 1
print('== 方向 ==')
print('  升 %d (%.1f%%)  降 %d (%.1f%%)  平 %d (%.1f%%)' % (up, 100*up/(n-1), dn, 100*dn/(n-1), eq, 100*eq/(n-1)))
print('== 跳幅 ==')
for k in range(5):
    print('  |Δ|=%d  %4d  %5.1f%%  （理论 %4.1f%%）' % (k, jump[k], 100*jump[k]/(n-1), 100*sum(1 for i in range(n-1) if abs(H[i+1]-H[i])==k)/(n-1)))
print()
print('== 用户问的：上期开 4 头，下期开什么 ==')
tot4 = 0
for j in range(5):
    c = M[4][j]; tot4 += c
    print('  4头 → %d头: %3d 期  %.1f%%（无条件基线 %.1f%%）' % (j, c, 100*c/max(M[4][j]+0,1) if False else 100*c/sum(M[4]), 100*cs[j]/sum(rs)))
print()
# 连降链 4→3→2
c432 = 0; c43 = 0
for i in range(n-2):
    if H[i]==4 and H[i+1]==3 and H[i+2]==2: c432 += 1
for i in range(n-1):
    if H[i]==4 and H[i+1]==3: c43 += 1
p43 = c43/(n-1); p32 = sum(1 for i in range(n-1) if H[i]==3 and H[i+1]==2)/(n-1)
print('== 连降链 ==')
print('  4→3 出现 %d 次（%.1f%%），其中下一期再落 2 头 %d 次 → 条件概率 %.1f%%' % (c43, 100*p43, c432, 100*c432/max(c43,1)))
print('  3→2 的无条件概率 %.1f%%；若独立，4→3→2 应为 %.1f%%' % (100*p32, 100*p43*p32))
print()
# 用"上期头"条件押两个头，看覆盖
print('== 若按"上期头→本期最高频 2 个头"押码，理论覆盖率 ==')
for i in range(5):
    top = sorted(range(5), key=lambda j: -M[i][j])[:2]
    p = sum(cs[j] for j in top)/sum(rs)
    cov = sum(1 for j in top for _ in range(0)) # placeholder
    codes_n = sum(9 if j==0 else 10 for j in top)
    print('  上期%d头 → 押 %s 两个头（%d 码），该两头的整体占比 %.1f%%，随机两码概率 %.1f%%' %
          (i, '/'.join(str(j) for j in top), codes_n, 100*p, 100*codes_n/49))
