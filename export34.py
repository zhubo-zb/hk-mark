# -*- coding: utf-8 -*-
# 34 码档逐期回放，导出统计明细
import json, numpy as np

R = [x for x in json.load(open('final9.json'))['recs'] if 'c' in x and 'sn' in x]
N = len(R); sn = np.array([x['sn'] for x in R], int); M = N - 1
def rc(n): return (n - 1) % 12 + 1, (n - 1) // 12 + 1
r_ = np.array([rc(n)[0] for n in range(50)])
q_ = np.array([rc(n)[1] for n in range(50)])
P0 = 0.0216; AL = 25.0
def dist(a, b):
    ra, qa = rc(a); rb, qb = rc(b)
    return max(min(abs(ra - rb), 12 - abs(ra - rb)), abs(qa - qb))
DD = np.array([[dist(a, b) for b in range(50)] for a in range(50)])

def replay(K):
    k_n = np.zeros(50); h_n = np.zeros(50)
    k_r = np.zeros(13); h_r = np.zeros(13)
    k_q = np.zeros(6); h_q = np.zeros(6)
    k_d = np.zeros(8); h_d = np.zeros(8)
    out = []
    for i in range(1, N):
        pool = np.array(R[i]['c']); prev = sn[i - 1]
        rr = r_[pool]; qq = q_[pool]; dd = DD[prev][pool]
        sc = (0.5 * ((h_n + AL * P0) / (k_n + AL))[pool]
              + 0.2 * ((h_r + AL * P0) / (k_r + AL))[rr]
              + 0.2 * ((h_q + AL * P0) / (k_q + AL))[qq]
              + 0.1 * ((h_d + AL * P0) / (k_d + AL))[dd])
        take = pool[np.argsort(-sc, kind='stable')[:min(K, len(pool))]]
        out.append(dict(p=int(R[i]['p']), d=R[i]['d'], sn=int(sn[i]),
                        hit=int(sn[i] in take), n=int(len(take)), pool=int(len(pool)),
                        c47=int(47 * (i) / 7) if False else 0))
        k_n[pool] += 1; h_r[rr] += 1; h_q[qq] += 1; h_d[dd] += 1
        k_r[rr] += 1; k_q[qq] += 1; k_d[dd] += 1
        h_n[sn[i]] += int(sn[i] in pool)
    return out

def ev(h, k): return h * 47 / k - 1
def summ(recs):
    h = sum(x['hit'] for x in recs); k = sum(x['n'] for x in recs) / len(recs)
    return len(recs), h, h / len(recs), k, ev(h / len(recs), k)

out34 = replay(34)
out32 = replay(32)
out37 = None
# 基准池本身
base = [dict(p=int(R[i]['p']), d=R[i]['d'], sn=int(sn[i]), hit=int(sn[i] in R[i]['c']),
             n=len(R[i]['c']), pool=len(R[i]['c'])) for i in range(1, N)]

print("=== 汇总 ===")
for nm, recs in (('37 码基准池', base), ('34 码', out34), ('32 码', out32)):
    n_, h, hr, k, e = summ(recs)
    print(f"  {nm:<12} {n_} 期  中 {h}  命中 {hr*100:.2f}%  均 {k:.2f} 码  EV {e*100:+.2f}%")

print("\n=== 34 码 分年 ===")
yrs = {}
for x in out34: yrs.setdefault(x['d'][:4], []).append(x)
yt = []
for y in sorted(yrs):
    n_, h, hr, k, e = summ(yrs[y]); yt.append((y, n_, h, round(hr*100, 2), round(k, 2), round(e*100, 2)))
    print(f"  {y}  {n_:>3} 期  中 {h:>3}  命中 {hr*100:>5.2f}%  {k:>5.2f} 码  EV {e*100:>+6.2f}%")

print("\n=== 34 码 2026 分月 ===")
mon = {}
for x in out34:
    if x['d'][:4] == '2026': mon.setdefault(x['d'][5:7], []).append(x)
mt = []
for m in sorted(mon):
    n_, h, hr, k, e = summ(mon[m]); mt.append((m, n_, h, round(hr*100, 2), round(k, 2), round(e*100, 2)))
    print(f"  2026-{m}  {n_:>2} 期  中 {h:>2}  命中 {hr*100:>5.1f}%")

# 连错
def misses(recs):
    arr = [x['hit'] for x in recs]; runs = []; cur = 0
    for v in arr:
        if not v: cur += 1
        else:
            if cur: runs.append(cur)
            cur = 0
    if cur: runs.append(cur)
    return runs
for nm, recs in (('34 码', out34), ('37 码', base)):
    rs = misses(recs)
    hist = {}
    for r in rs: hist[r] = hist.get(r, 0) + 1
    print(f"\n=== {nm} 连错（{len(rs)} 段） ===")
    for k in sorted(hist): print(f"  连 {k} 期：{hist[k]} 次")
    print(f"  最长连错 {max(rs)} 期")
    if nm == '34 码':
        rs26 = misses([x for x in out34 if x['d'][:4] == '2026'])
        h26 = {}
        for r in rs26: h26[r] = h26.get(r, 0) + 1
        print(f"  2026 年：最长 {max(rs26)} 期，分布 {dict(sorted(h26.items()))}")

# 累计命中率
cum = []
c = 0
for i, x in enumerate(out34):
    c += x['hit']
    if (i + 1) % 50 == 0: cum.append((i + 1, round(c / (i + 1) * 100, 2)))

json.dump(dict(recs=out34, base=base, yrs=yt, mons=mt,
               sum34=summ(out34)[:4], sum37=summ(base)[:4], sum32=summ(out32)[:4],
               miss34=misses(out34), miss26=misses([x for x in out34 if x['d'][:4] == '2026']),
               cum=cum), open('stat34.json', 'w'), ensure_ascii=False, default=lambda o: int(o))
print("\nsaved stat34.json")
