# -*- coding: utf-8 -*-
# 逆向：从"没中"的那批期反推，池对哪些号系统性失效
import json, numpy as np
ORDER = ['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
R = [r for r in json.load(open('final9.json'))['recs'] if 'c' in r and 'sn' in r]
N = len(R)
sn = np.array([r['sn'] for r in R], dtype=int)
C = np.zeros((N, 50), bool)
for i, r in enumerate(R):
    C[i, r['c']] = True
cov = C[np.arange(N), sn].astype(int)
print('期数', N, '区间', R[0]['d'], '~', R[-1]['d'])
print('自带 hit 与自算一致:', all(r['hit'] == cov[i] for i, r in enumerate(R)))
print('覆盖率 %.2f%%  漏 %.2f%%' % (cov.mean()*100, (1-cov.mean())*100))
print('码数分布', sorted(set(len(r['c']) for r in R)), '均 %.2f' % np.mean([len(r['c']) for r in R]))

# 1) 每号 miss 率
cnt = np.bincount(sn, minlength=50)
covk = np.bincount(sn, weights=cov, minlength=50)
tab = []
for k in range(1, 50):
    if cnt[k] >= 10:
        tab.append((k, cnt[k], covk[k], 1 - covk[k]/cnt[k]))
tab.sort(key=lambda x: -x[3])
print('\n[1] 池对哪些号失效最狠（出现≥10次）')
for k, c0, c1, mr in tab[:10]:
    print('  %2d 号  开出 %3d 次  池覆盖 %3d  漏率 %.1f%%' % (k, c0, c1, mr*100))
print('  最稳的 5 个:')
for k, c0, c1, mr in tab[-5:]:
    print('  %2d 号  开出 %3d 次  漏率 %.1f%%' % (k, c0, mr*100))

# 2) 漏期特码分布 vs 全样本（卡方）
from scipy.stats import chisquare
h_miss = np.bincount(sn[cov == 0], minlength=50)[1:50]
h_all = cnt[1:50]
exp = h_all / h_all.sum() * h_miss.sum()
print('\n[2] 漏期特码分布 卡方 p = %.4f' % chisquare(h_miss, exp).pvalue)
print('  漏期最多的号:', [(k+1, int(v)) for k, v in sorted(enumerate(h_miss), key=lambda x: -x[1])[:6]])

# 3) 连错结构
runs, cur = [], 0
for v in cov:
    if v == 0:
        cur += 1
    elif cur:
        runs.append(cur); cur = 0
if cur: runs.append(cur)
from collections import Counter
rc = Counter(runs)
print('\n[3] 连错长度分布  n=%d  最长 %d' % (len(runs), max(runs)))
for k in sorted(rc): print('   连错 %d 期：%3d 次  (%.1f%%)' % (k, rc[k], rc[k]/len(runs)*100))
print('  miss 后紧接 miss 的条件概率 %.2f%%（基准 %.2f%%）' % (
    (cov[:-1]==0).sum() and (np.sum((cov[:-1]==0)&(cov[1:]==0))/np.sum(cov[:-1]==0))*100, (1-cov.mean())*100))

# 4) 时间切分：训练段挖盲点号，测试段验证"强制加回"
tr, te = 1573, N - 1573
def missrate(seg):
    s0, s1 = seg
    ss = sn[s0:s1]; cc = cov[s0:s1]
    h = np.bincount(ss, minlength=50); hc = np.bincount(ss, weights=cc, minlength=50)
    mr = np.full(50, np.nan)
    for k in range(1, 50):
        if h[k] >= 10: mr[k] = 1 - hc[k]/h[k]
    return mr, h
mr_tr, h_tr = missrate((0, tr))
mr_te, h_te = missrate((tr, N))
blind = sorted([k for k in range(1,50) if not np.isnan(mr_tr[k])], key=lambda k: -mr_tr[k])[:8]
print('\n[4] 训练段盲点号 top8 =', blind)
print(' 训练段漏率', ['%d:%.1f%%' % (k, mr_tr[k]*100) for k in blind])
print(' 同 8 号测试段漏率', ['%d:%.1f%%' % (k, mr_te[k]*100) if not np.isnan(mr_te[k]) else '%d:NA' % k for k in blind])
print(' 全样本漏率均值 %.2f%%  训练段 %.2f%%  测试段 %.2f%%' % (
    (1-cov.mean())*100, (1-cov[:tr].mean())*100, (1-cov[tr:].mean())*100))

# 5) 强制加回实验（码数不变：从池内剔掉训练段最低开出的号）
lowfreq = sorted(range(1,50), key=lambda k: (h_tr[k], k))[:8]
print(' 剔除对象（训练段开出最少的 8 号）=', lowfreq)
def run(base_rate, add, drop, seg):
    s0, s1 = seg
    hit = 0
    for i in range(s0, s1):
        s = set(R[i]['c'])
        s |= set(add)
        for d in drop:
            if d in s and d not in add: s.discard(d)
        hit += (sn[i] in s)
    n = s1 - s0
    return hit/n
base_te = cov[tr:].mean()
add_te = run(None, blind, lowfreq, (tr, N))
print('\n[5] 测试段(%d期) 命中率：原池 %.2f%%  →  强制加回盲点8号 %.2f%%  (差 %+.2f 点)' % (
    te, base_te*100, add_te*100, (add_te-base_te)*100))
rng = np.random.default_rng(7)
perm = []
for _ in range(200):
    ra = list(rng.choice(range(1,50), 8, replace=False))
    perm.append(run(None, ra, lowfreq, (tr, N)))
perm = np.array(perm)
print(' 随机加回8号 200次：中位 %.2f%%  95%% %.2f%%  max %.2f%%  → 实测 p = %.3f' % (
    np.median(perm)*100, np.percentile(perm,95)*100, perm.max()*100, (perm >= add_te).mean()))

# 6) 同一实验放回训练段（看是否有信号，还是纯噪音）
base_tr = cov[:tr].mean()
add_tr = run(None, blind, lowfreq, (0, tr))
print('\n[6] 训练段(1573期) 同规则：原池 %.2f%%  →  加回 %.2f%%（差 %+.2f 点，这就是 in-sample 的膨胀）' % (
    base_tr*100, add_tr*100, (add_tr-base_tr)*100))

json.dump(dict(N=N, cov=cov.mean(), tab=[(k, int(c0), int(c1), float(m)) for k,c0,c1,m in tab],
               blind=blind, lowfreq=lowfreq, base_te=float(base_te), add_te=float(add_te),
               perm_med=float(np.median(perm)), perm95=float(np.percentile(perm,95)),
               perm_max=float(perm.max()), p=float((perm >= add_te).mean()),
               base_tr=float(base_tr), add_tr=float(add_tr),
               runs=dict(rc), mr_tr={str(k): float(mr_tr[k]) for k in range(1,50) if not np.isnan(mr_tr[k])},
               mr_te={str(k): float(mr_te[k]) for k in range(1,50) if not np.isnan(mr_te[k])}),
          open('miss_probe.json','w'), ensure_ascii=False)
print('\nsaved miss_probe.json')
