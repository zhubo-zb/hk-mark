# -*- coding: utf-8 -*-
# 逆向 v2：漏不是随机的（p=0.0004），说明池有"边界偏置"。
# 偏置两端互换：护住高漏号、放开极稳号，码数不变。
import json, numpy as np
ORDER = ['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
R = [r for r in json.load(open('final9.json'))['recs'] if 'c' in r and 'sn' in r]
N = len(R); sn = np.array([r['sn'] for r in R], dtype=int)
C = np.zeros((N, 50), bool)
for i, r in enumerate(R): C[i, r['c']] = True
cov = C[np.arange(N), sn].astype(int)
tr = 1573

def mrate(seg):
    s0, s1 = seg; ss = sn[s0:s1]; cc = cov[s0:s1]
    h = np.bincount(ss, minlength=50); hc = np.bincount(ss, weights=cc, minlength=50)
    mr = np.full(50, np.nan)
    for k in range(1, 50):
        if h[k] >= 8: mr[k] = 1 - hc[k]/h[k]
    return mr, h

mr_tr, h_tr = mrate((0, tr))
mr_te, h_te = mrate((tr, N))

# 只在训练段挑两端：漏最多 8 个 / 漏最少 8 个
valid_tr = [k for k in range(1, 50) if not np.isnan(mr_tr[k])]
hi = sorted(valid_tr, key=lambda k: -mr_tr[k])[:8]
lo = sorted(valid_tr, key=lambda k: mr_tr[k])[:8]
print('训练段高漏8：', ['%d(%.0f%%)' % (k, mr_tr[k]*100) for k in hi])
print('训练段极稳8：', ['%d(%.0f%%)' % (k, mr_tr[k]*100) for k in lo])
print('两端在测试段的漏率：')
print('  高漏8 →', ['%d:%.0f%%' % (k, mr_te[k]*100) if not np.isnan(mr_te[k]) else '%d:NA' % k for k in hi])
print('  极稳8 →', ['%d:%.0f%%' % (k, mr_te[k]*100) if not np.isnan(mr_te[k]) else '%d:NA' % k for k in lo])

def hitrate(add, drop, seg):
    s0, s1 = seg; hit = 0
    for i in range(s0, s1):
        s = set(R[i]['c']); s |= set(add)
        for d in drop:
            if d in s and d not in add: s.discard(d)
        hit += (sn[i] in s)
    return hit / (s1 - s0), np.mean([len(set(R[i]['c']) | set(add) | set()) for i in range(s0,s1)])

def run(add, drop, seg):
    s0, s1 = seg; hit = 0; nsz = []
    for i in range(s0, s1):
        s = set(R[i]['c']); s |= set(add)
        for d in drop:
            if d in s and d not in add: s.discard(d)
        nsz.append(len(s)); hit += (sn[i] in s)
    return hit/(s1-s0), np.mean(nsz)

# A: 高漏护住 + 极稳放开（8换8）
a_te, sz_te = run(hi, lo, (tr, N))
b_te = cov[tr:].mean()
print('\n[A] 8换8 测试段：原池 %.2f%%(%.2f码) → 互换 %.2f%%(%.2f码) 差 %+.2f 点' % (
    b_te*100, np.mean([len(r['c']) for r in R[tr:]]), a_te*100, sz_te, (a_te-b_te)*100))
a_tr, sz_tr = run(hi, lo, (0, tr))
b_tr = cov[:tr].mean()
print('    训练段同规则：%.2f%% → %.2f%% (%+.2f)  ← in-sample 会好看' % (b_tr*100, a_tr*100, (a_tr-b_tr)*100))

# B: 只护不剔（码数会涨，但看性价比）
only_hi_te, szB = run(hi, [], (tr, N))
print('\n[B] 只护不剔 测试段：%.2f%%  均码 %.2f（+%.2f 码）' % (only_hi_te*100, szB, szB-np.mean([len(r['c']) for r in R[tr:]])))
# 按 47 倍折算每单位成本
for name, hr, sz in [('原池', b_te, 36.58), ('8换8', a_te, sz_te), ('只护不剔', only_hi_te, szB)]:
    ev = hr*47/sz - 1
    print('    %-9s 命中 %.2f%% / 码 %.2f → 47倍 EV %+.2f%%' % (name, hr*100, sz, ev*100))

# C: 置换——随机 8 护 + 随机 8 剔
rng = np.random.default_rng(11); perm = []
for _ in range(300):
    ra = list(rng.choice(range(1,50), 8, replace=False))
    rd = list(rng.choice(range(1,50), 8, replace=False))
    perm.append(run(ra, rd, (tr, N))[0])
perm = np.array(perm)
print('\n[C] 随机 8护8剔 300次：中位 %.2f%%  95%% %.2f%%  max %.2f%%' % (
    np.median(perm)*100, np.percentile(perm,95)*100, perm.max()*100))
print('    实测 %.2f%% → p = %.3f' % (a_te*100, (perm >= a_te).mean()))

# D: 1 号单独看（唯一跨段稳定的黑洞）
m1_tr = mr_tr[1]; m1_te = mr_te[1]
print('\n[D] 1 号：训练段漏 %.1f%%  测试段漏 %.1f%%  （全样本 %.1f%%，开出 %d 次）' % (
    m1_tr*100, m1_te*100, (1-cov[sn==1].mean())*100, (sn==1).sum()))
# 1 号护住的代价：只影响它在池外的那些期
one_hit = run([1], [], (0, N))
print('    1号永久护住（全样本）：%.2f%%  均码 %.2f（+%.2f）' % (
    one_hit[0]*100, one_hit[1], one_hit[1]-np.mean([len(r['c']) for r in R])))
print('    收益 %.2f 点 / 代价 %.2f 码 → 47倍 EV %+.2f%%（原池 EV %+.2f%%）' % (
    (one_hit[0]-cov.mean())*100, one_hit[1]-36.58, one_hit[0]*47/one_hit[1]-1, cov.mean()*47/36.58-1))

json.dump(dict(hi=hi, lo=lo, mr_tr={str(k):float(mr_tr[k]) for k in range(1,50) if not np.isnan(mr_tr[k])},
               mr_te={str(k):float(mr_te[k]) for k in range(1,50) if not np.isnan(mr_te[k])},
               a_te=a_te, sz_te=sz_te, b_te=b_te, a_tr=a_tr, b_tr=b_tr,
               only_hi=only_hi_te, szB=szB, perm_med=float(np.median(perm)),
               perm95=float(np.percentile(perm,95)), p=float((perm>=a_te).mean()),
               one=[one_hit[0], one_hit[1]]), open('miss_probe2.json','w'), ensure_ascii=False)
print('\nsaved miss_probe2.json')
