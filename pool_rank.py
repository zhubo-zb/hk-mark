# -*- coding: utf-8 -*-
# 池内按密度排序挑码：环形(环 r) + 矩阵(层 q, 距上期 d) 三特征
import json, numpy as np

R = [x for x in json.load(open('final9.json'))['recs'] if 'c' in x and 'sn' in x]
N = len(R); sn = np.array([x['sn'] for x in R], int)
M = N - 1
def rc(n): return (n - 1) % 12 + 1, (n - 1) // 12 + 1
r_ = np.array([rc(n)[0] for n in range(50)])
q_ = np.array([rc(n)[1] for n in range(50)])

P0 = 0.0216; AL = 25.0

def dist(a, b):
    ra, qa = rc(a); rb, qb = rc(b)
    return max(min(abs(ra - rb), 12 - abs(ra - rb)), abs(qa - qb))

DD = np.zeros((50, 50), int)
for a in range(1, 50):
    for b in range(1, 50):
        DD[a, b] = dist(a, b)

def run(kind, K, start=1, end=M, warm=None):
    """kind: 'num' 单号密度 | 'ring' 环 | 'layer' 层 | 'd' 距上期 | 'mix' 组合"""
    k_n = np.zeros(50); h_n = np.zeros(50)
    k_r = np.zeros(13); h_r = np.zeros(13)
    k_q = np.zeros(6); h_q = np.zeros(6)
    k_d = np.zeros(8); h_d = np.zeros(8)
    H = 0; KS = 0; n_used = 0
    for i in range(max(start, 1), end + 1):
        pool = np.array(R[i]['c'])
        prev = sn[i - 1]
        # 分数
        if kind == 'num':
            sc = ((h_n + AL * P0) / (k_n + AL))[pool]
        elif kind == 'ring':
            rr = r_[pool]; sc = (h_r[rr] + AL * P0) / (k_r[rr] + AL)
        elif kind == 'layer':
            qq = q_[pool]; sc = (h_q[qq] + AL * P0) / (k_q[qq] + AL)
        elif kind == 'd':
            dd = DD[prev][pool]; sc = (h_d[dd] + AL * P0) / (k_d[dd] + AL)
        else:  # mix
            rr = r_[pool]; qq = q_[pool]; dd = DD[prev][pool]
            s1 = ((h_n + AL * P0) / (k_n + AL))[pool]
            s2 = (h_r[rr] + AL * P0) / (k_r[rr] + AL)
            s3 = (h_q[qq] + AL * P0) / (k_q[qq] + AL)
            s4 = (h_d[dd] + AL * P0) / (k_d[dd] + AL)
            sc = 0.5 * s1 + 0.2 * s2 + 0.2 * s3 + 0.1 * s4
        order = np.argsort(-sc, kind='stable')
        take = pool[order[:min(K, len(pool))]]
        hit = int(sn[i] in take)
        H += hit; KS += len(take); n_used += 1
        # 更新
        k_n[pool] += 1; h_r[r_[pool]] += 1; h_q[q_[pool]] += 1; h_d[DD[prev][pool]] += 1
        k_r[r_[pool]] += 1; k_q[q_[pool]] += 1; k_d[DD[prev][pool]] += 1
        h_n[sn[i]] += int(sn[i] in pool)
    return H / n_used, KS / n_used

def ev(h, k): return h * 47 / k - 1

print("=== 基线 ===")
H = sum(int(sn[i] in R[i]['c']) for i in range(1, N)); K = sum(len(R[i]['c']) for i in range(1, N))
print(f"  原池全留      命中 {H/M*100:.2f}%  码 {K/M:.2f}  EV {ev(H/M,K/M)*100:+.2f}%")

print("\n=== 池内按单一特征排序挑码（全样本，滚动） ===")
print(f"{'特征':<8}" + ''.join(f"{'K='+str(k):>18}" for k in (26, 29, 32, 34)))
for kind in ('num', 'ring', 'layer', 'd', 'mix'):
    line = f"{kind:<8}"
    for K in (26, 29, 32, 34):
        h, k = run(kind, K)
        line += f"  {h*100:>5.1f}% {k:>4.1f}码 {ev(h,k)*100:>+5.1f}%"
    print(line)

print("\n=== 分段验证：训练段(1-1573) vs 测试段(1574-2361) ===")
for kind in ('num', 'ring', 'layer', 'd', 'mix'):
    a = run(kind, 29, 1, 1573); b = run(kind, 29, 1574, M)
    print(f"  {kind:<6} 训练 {a[0]*100:>5.1f}%/{a[1]:>4.1f}码  EV {ev(*a)*100:>+5.1f}%   |  测试 {b[0]*100:>5.1f}%/{b[1]:>4.1f}码  EV {ev(*b)*100:>+5.1f}%")

print("\n=== 2026 单年（K=29） ===")
idx26 = [i for i in range(1, N) if R[i]['d'][:4] == '2026']
for kind in ('num', 'ring', 'layer', 'd', 'mix'):
    h, k = run(kind, 29, idx26[0], idx26[-1])
    print(f"  {kind:<6} {h*100:>5.1f}%  {k:>4.1f}码  EV {ev(h,k)*100:>+5.1f}%")

print("\n=== 置换：从池里随机挑 29 码 ===")
rng = np.random.default_rng(3); pe = []
for _ in range(300):
    H2 = 0; K2 = 0
    for i in range(1, N):
        p = R[i]['c']; t = rng.choice(np.array(p), min(29, len(p)), replace=False)
        H2 += int(sn[i] in t); K2 += len(t)
    pe.append(ev(H2/M, K2/M))
pe = np.array(pe)
print(f"  随机挑29：中位 {np.median(pe)*100:+.2f}%  95% {np.percentile(pe,95)*100:+.2f}%  max {pe.max()*100:+.2f}%")
for kind in ('num', 'ring', 'layer', 'd', 'mix'):
    h, k = run(kind, 29)
    print(f"  {kind:<6} EV {ev(h,k)*100:+.2f}%   p={(pe>=ev(h,k)).mean():.3f}")

json.dump({'base': [float(H/M), float(K/M)]}, open('_pr.json', 'w'), ensure_ascii=False)
print("\ndone")
