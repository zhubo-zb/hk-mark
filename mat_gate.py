# -*- coding: utf-8 -*-
# 矩阵邻域过滤：上期特码的 8 邻域（切比雪夫 d=1）在池里，踢掉
import json, numpy as np
from scipy.stats import chi2

R = [x for x in json.load(open('final9.json'))['recs'] if 'c' in x and 'sn' in x]
N = len(R)
sn = np.array([x['sn'] for x in R], int)

def rc(n):
    return (n - 1) % 12 + 1, (n - 1) // 12 + 1

def dist(a, b):
    ra, qa = rc(a); rb, qb = rc(b)
    dr = min(abs(ra - rb), 12 - abs(ra - rb))
    return max(dr, abs(qa - qb))

# 邻域半径表
NB = {d: [[] for _ in range(50)] for d in (1, 2, 3)}
for n in range(1, 50):
    for m in range(1, 50):
        dd = dist(n, m)
        for d in (1, 2, 3):
            if 1 <= dd <= d:
                NB[d][n].append(m)

def ev(h, k): return h * 47 / k - 1

def run(d=None, mode='kick'):
    H, K = 0, 0.0
    for i in range(1, N):
        pool = set(R[i]['c'])
        if d is None:
            s = pool
        else:
            s = pool - set(NB[d][sn[i - 1]])
        H += (sn[i] in s); K += len(s)
    return H / (N - 1), K / (N - 1)

print(f"=== 基础 ===")
h0, k0 = run()
print(f"  原池          命中 {h0*100:.2f}%  码 {k0:.2f}  EV {ev(h0,k0)*100:+.2f}%")

print(f"\n=== 踢上期特码的邻域 ===")
for d in (1, 2, 3):
    h, k = run(d)
    avg_kick = sum(len(set(R[i]['c']) & set(NB[d][sn[i-1]])) for i in range(1, N)) / (N - 1)
    print(f"  d<=%d  命中 %.2f%%  码 %.2f  踢掉 %.2f 码  EV %+.2f%%  (Δ %+.2f)" % (d, h*100, k, avg_kick, ev(h,k)*100, (ev(h,k)-ev(h0,k0))*100))

print(f"\n=== 逐年（d<=1）===")
yr = [x['d'][:4] for x in R]
print(f"{'年':<6}{'原EV':>9}{'踢d1':>9}{'Δ':>8}")
for y in sorted(set(yr)):
    idx = [i for i in range(1, N) if yr[i] == y]
    if len(idx) < 30: continue
    a_h = a_k = b_h = b_k = 0
    for i in idx:
        p = set(R[i]['c']); s = p - set(NB[1][sn[i-1]])
        a_h += (sn[i] in p); a_k += len(p)
        b_h += (sn[i] in s); b_k += len(s)
    ea = ev(a_h/len(idx), a_k/len(idx)); eb = ev(b_h/len(idx), b_k/len(idx))
    print(f"{y:<6}{ea*100:>8.2f}%{eb*100:>8.2f}%{(eb-ea)*100:>+7.2f}")

print(f"\n=== 置换对照：随机踢同样多码 ===")
rng = np.random.default_rng(11); res = []
for _ in range(300):
    H = 0; K = 0.0
    for i in range(1, N):
        p = sorted(set(R[i]['c'])); nk = len(set(p) & set(NB[1][sn[i-1]]))
        drop = rng.choice(np.array(p), min(nk, len(p)), replace=False)
        s = set(p) - set(int(x) for x in drop)
        H += (sn[i] in s); K += len(s)
    res.append(ev(H/(N-1), K/(N-1)))
res = np.array(res)
hd, kd = run(1)
print(f"  踢邻域 EV {ev(hd,kd)*100:+.2f}%   随机踢同量：中位 {np.median(res)*100:+.2f}%  95% {np.percentile(res,95)*100:+.2f}%  max {res.max()*100:+.2f}%")
print(f"  p = {(res >= ev(hd,kd)).mean():.3f}")

# 双向：只保留近邻 vs 只踢远邻
print(f"\n=== 反向：池里只踢'远'格（d>=4）===")
H = K = 0
for i in range(1, N):
    p = set(R[i]['c']); far = {m for m in p if dist(sn[i-1], m) >= 4}
    s = p - far
    H += (sn[i] in s); K += len(s)
print(f"  只留 d<=3 命中 {H/(N-1)*100:.2f}%  码 {K/(N-1):.2f}  EV {ev(H/(N-1),K/(N-1))*100:+.2f}%")

json.dump({'h0':float(h0),'k0':float(k0),'h1':float(hd),'k1':float(kd),
  'perm_med':float(np.median(res)),'perm95':float(np.percentile(res,95)),
  'p':float((res>=ev(hd,kd)).mean())}, open('mat_gate.json','w'), ensure_ascii=False)
print("saved mat_gate.json")
