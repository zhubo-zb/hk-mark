# -*- coding: utf-8 -*-
# 逆向 v3：只护"跨段稳定黑洞号"，逐个算 EV 与门槛；并验证为什么加减都在零边上
import json, numpy as np
R = [r for r in json.load(open('final9.json'))['recs'] if 'c' in r and 'sn' in r]
N = len(R); sn = np.array([r['sn'] for r in R], dtype=int)
C = np.zeros((N, 50), bool)
for i, r in enumerate(R): C[i, r['c']] = True
cov = C[np.arange(N), sn].astype(int)
tr = 1573

def seg_stat(add, seg):
    s0, s1 = seg; hit = 0; ksum = 0
    for i in range(s0, s1):
        s = set(R[i]['c']) | set(add)
        hit += (sn[i] in s); ksum += len(s)
    n = s1 - s0
    return hit/n, ksum/n

def ev(h, k, odds=47): return h*odds/k - 1

print('=== 基准 ===')
for name, seg in [('训练', (0,tr)), ('测试', (tr,N)), ('全样本', (0,N))]:
    h, k = seg_stat([], seg)
    print('%s(%d期) 命中 %.2f%% 码 %.2f  47倍 EV %+.2f%%' % (name, seg[1]-seg[0], h*100, k, ev(h,k)*100))

print('\n=== 单号护住的边际账（全样本，47 倍）===')
base_h, base_k = seg_stat([], (0,N))
print('基准 h=%.4f k=%.4f  →  加 1 码的盈亏门槛 = h/k = %.3f%% 相对（= %.3f 点绝对命中）' % (
    base_h, base_k, base_h/base_k*100, base_h/base_k*100))
print('%-6s %-9s %-7s %-8s %-8s %-9s %-9s' % ('护号', '漏率', '漏期开出', 'Δh(点)', 'Δk(码)', '允许Δh', '净Δh'))
rows = []
for c0 in [1, 37, 25, 40, 26, 10, 6, 49, 34, 24, 36]:
    mr = 1 - cov[sn == c0].mean()
    nc = (sn == c0).sum()
    n_miss = ((sn == c0) & (cov == 0)).sum()
    h, k = seg_stat([c0], (0, N))
    dh = (h-base_h)*100; dk = k-base_k
    allow = base_h*dk/base_k*100
    rows.append((int(c0), float(mr), int(nc), int(n_miss), float(dh), float(dk), float(allow), float(dh-allow)))
for r in sorted(rows, key=lambda x: -(x[7])):
    print('%-5d %-8.1f %-6d %+8.3f %+8.3f %+9.3f %+9.3f' % (
        r[0], r[1]*100, r[3], r[4], r[5], r[6], r[7]))

print('\n=== OOS：训练段漏率最高 1 / 2 / 3 个号护住 ===')
hi = [1, 40, 25, 26, 10, 6, 37, 49]
for j, tag in [(1,'护1(i=1号)'), (2,'护1+40'), (3,'护1+40+25'), (0,'不护')]:
    A = hi[:j]
    ht, kt = seg_stat(A, (tr, N))
    hn, kn = seg_stat(A, (0, tr))
    print('%-11s 训练 %.2f%%/%.2f码 EV %+.2f%% | 测试 %.2f%%/%.2f码 EV %+.2f%%' % (
        tag, hn*100, kn, ev(hn,kn)*100, ht*100, kt, ev(ht,kt)*100))

print('\n=== 对照：只护 1 号 vs 随机护 1 号（300 次，测试段 EV）===')
h1, k1 = seg_stat([1], (tr, N)); e1 = ev(h1, k1)
hb, kb = seg_stat([], (tr, N)); eb = ev(hb, kb)
rng = np.random.default_rng(3); pe = []
for _ in range(300):
    c0 = int(rng.integers(1, 50))
    if c0 == 1: continue
    h, k = seg_stat([c0], (tr, N)); pe.append(ev(h, k))
pe = np.array(pe)
print('原池 EV %+.2f%%   护1号 EV %+.2f%%  随机护1号：中位 %+.2f%%  95%% %+.2f%%  max %+.2f%%' % (
    eb*100, e1*100, np.median(pe)*100, np.percentile(pe,95)*100, pe.max()*100))
print('  护1号优于 %.1f%% 的随机单号 → p = %.3f' % ((pe < e1).mean()*100, (pe >= e1).mean()))

print('\n=== 池的全部价值（对照纯随机）===')
for name, h, k in [('原池', hb, kb), ('护1号', h1, k1)]:
    rand = k/49
    print('%-7s 命中 %.2f%%  同等码数纯随机 %.2f%%  超额 %+.2f 点  →  EV %+.2f%% （纯随机 %+.2f%%）' % (
        name, h*100, rand*100, (h-rand)*100, ev(h,k)*100, ev(rand,k)*100))

json.dump(dict(base=[base_h, base_k], rows=rows, hi=hi,
               hier=[(seg_stat(hi[:j], (0,tr)), seg_stat(hi[:j], (tr,N))) for j in [0,1,2,3]],
               e1=e1, eb=eb, perm_med=float(np.median(pe)), perm95=float(np.percentile(pe,95)),
               perm_max=float(pe.max()), p=float((pe>=e1).mean())),
          open('miss_probe3.json','w'), ensure_ascii=False)
print('\nsaved miss_probe3.json')
