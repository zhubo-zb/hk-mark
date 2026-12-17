# -*- coding: utf-8 -*-
# 补：每号"被砍后开出率"，找不该砍的号；C 方案分年
import json, numpy as np
R = [x for x in json.load(open('final9.json'))['recs'] if 'c' in x and 'sn' in x]
N = len(R); sn = np.array([x['sn'] for x in R], int)
def rc(n): return (n - 1) % 12 + 1, (n - 1) // 12 + 1
r_ = np.array([rc(n)[0] for n in range(50)]); q_ = np.array([rc(n)[1] for n in range(50)])
P0 = 0.0216; AL = 25.0
def dist(a, b):
    ra, qa = rc(a); rb, qb = rc(b)
    return max(min(abs(ra - rb), 12 - abs(ra - rb)), abs(qa - qb))
DD = np.array([[dist(a, b) for b in range(50)] for a in range(50)])

k_n = np.zeros(50); h_n = np.zeros(50); k_r = np.zeros(13); h_r = np.zeros(13)
k_q = np.zeros(6); h_q = np.zeros(6); k_d = np.zeros(8); h_d = np.zeros(8)
kc = np.zeros(50); hc = np.zeros(50)   # 被砍次数 / 被砍后开出
kk = np.zeros(50); hk = np.zeros(50)   # 保留次数 / 保留后开出
store = []
for i in range(1, N):
    pool = np.array(R[i]['c']); prev = sn[i - 1]; y = sn[i]
    rr = r_[pool]; qq = q_[pool]; dd = DD[prev][pool]
    sc = (0.5 * ((h_n + AL * P0) / (k_n + AL))[pool]
          + 0.2 * ((h_r + AL * P0) / (k_r + AL))[rr]
          + 0.2 * ((h_q + AL * P0) / (k_q + AL))[qq]
          + 0.1 * ((h_d + AL * P0) / (k_d + AL))[dd])
    order = np.argsort(-sc, kind='stable')
    rank = np.empty(len(pool), int); rank[order] = np.arange(1, len(pool) + 1)
    cut = rank >= 35
    lc = pool[cut]; lk = pool[~cut]
    kc[lc] += 1; kk[lk] += 1
    if y in lc: hc[y] += 1
    if y in lk: hk[y] += 1
    store.append((int(R[i]['p']), R[i]['d'], int(y), cut, sc, dd, pool))
    k_n[pool] += 1; h_r[rr] += 1; h_q[qq] += 1; h_d[dd] += 1
    k_r[rr] += 1; k_q[qq] += 1; k_d[dd] += 1
    h_n[y] += int(y in pool)

print('=== 每号被砍后开出率 vs 保留后开出率 ===')
print('号  被砍次数  被砍后开  致命率   保留次数  保留后开  保留率   差')
rows = []
for num in range(1, 50):
    a = hc[num] / kc[num] * 100 if kc[num] else 0
    b = hk[num] / kk[num] * 100 if kk[num] else 0
    rows.append((num, int(kc[num]), int(hc[num]), a, int(kk[num]), int(hk[num]), b, a - b))
for r0 in sorted(rows, key=lambda t: -t[7])[:8]:
    print(f'{r0[0]:02d}  {r0[1]:>6}  {r0[2]:>6}  {r0[3]:>6.2f}%  {r0[4]:>6}  {r0[5]:>6}  {r0[6]:>6.2f}%  {r0[7]:>+6.2f}')
print('  ...')
for r0 in sorted(rows, key=lambda t: t[7])[:5]:
    print(f'{r0[0]:02d}  {r0[1]:>6}  {r0[2]:>6}  {r0[3]:>6.2f}%  {r0[4]:>6}  {r0[5]:>6}  {r0[6]:>6.2f}%  {r0[7]:>+6.2f}')
tot_km = sum(r0[1] for r0 in rows); tot_hm = sum(r0[2] for r0 in rows)
tot_kk = sum(r0[4] for r0 in rows); tot_hk = sum(r0[5] for r0 in rows)
print(f'\n合计：被砍 {tot_km} 码次开出 {tot_hm} = {tot_hm/tot_km*100:.2f}%；保留 {tot_kk} 码次开出 {tot_hk} = {tot_hk/tot_kk*100:.2f}%')

# 实验：保 topN 号（这些号即使分数低也不砍），其余按分砍，仍砍 3 个
def replay3(keepset, cutd=None):
    k_n = np.zeros(50); h_n = np.zeros(50); k_r = np.zeros(13); h_r = np.zeros(13)
    k_q = np.zeros(6); h_q = np.zeros(6); k_d = np.zeros(8); h_d = np.zeros(8)
    out = []
    for i in range(1, N):
        pool = np.array(R[i]['c']); prev = sn[i - 1]; y = sn[i]
        rr = r_[pool]; qq = q_[pool]; dd = DD[prev][pool]
        sc = (0.5 * ((h_n + AL * P0) / (k_n + AL))[pool]
              + 0.2 * ((h_r + AL * P0) / (k_r + AL))[rr]
              + 0.2 * ((h_q + AL * P0) / (k_q + AL))[qq]
              + 0.1 * ((h_d + AL * P0) / (k_d + AL))[dd])
        s2 = sc.copy()
        s2[np.isin(pool, list(keepset))] += 9
        if cutd is not None:
            s2 = s2 - 0.9 * (dd <= cutd)
        ncut = len(pool) - 34
        cutidx = np.argsort(s2, kind='stable')[:ncut]
        keep = np.setdiff1d(np.arange(len(pool)), cutidx)
        out.append(dict(p=int(R[i]['p']), d=R[i]['d'], hit=int(y in pool[keep])))
        k_n[pool] += 1; h_r[rr] += 1; h_q[qq] += 1; h_d[dd] += 1
        k_r[rr] += 1; k_q[qq] += 1; k_d[dd] += 1
        h_n[y] += int(y in pool)
    return out

def summ(rs):
    n_ = len(rs); h = sum(x['hit'] for x in rs); hr = h / n_ * 100
    return hr, h * 47 / 34 / n_ - 1, h
tops = [r0[0] for r0 in sorted(rows, key=lambda t: -t[7])[:6]]
print(f'\n=== 保号实验（top 致命率号 {tops}） ===')
for kk2 in range(0, 7):
    ks = set(tops[:kk2])
    hr, e, h = summ(replay3(ks))
    print(f'  保 {kk2} 个 {sorted(ks)}  命中 {hr:.2f}%  EV {e*100:+.2f}%  中 {h}')
print('\n=== 叠加 d≤2 优先砍 ===')
for kk2 in range(0, 4):
    ks = set(tops[:kk2])
    hr, e, h = summ(replay3(ks, 2))
    print(f'  保 {kk2} 个 + 砍d≤2  命中 {hr:.2f}%  EV {e*100:+.2f}%  中 {h}')

# 分年：C 方案（优先砍 d≤2）
def replayC():
    k_n = np.zeros(50); h_n = np.zeros(50); k_r = np.zeros(13); h_r = np.zeros(13)
    k_q = np.zeros(6); h_q = np.zeros(6); k_d = np.zeros(8); h_d = np.zeros(8)
    out = []
    for i in range(1, N):
        pool = np.array(R[i]['c']); prev = sn[i - 1]; y = sn[i]
        rr = r_[pool]; qq = q_[pool]; dd = DD[prev][pool]
        sc = (0.5 * ((h_n + AL * P0) / (k_n + AL))[pool]
              + 0.2 * ((h_r + AL * P0) / (k_r + AL))[rr]
              + 0.2 * ((h_q + AL * P0) / (k_q + AL))[qq]
              + 0.1 * ((h_d + AL * P0) / (k_d + AL))[dd])
        ncut = len(pool) - 34
        near = np.arange(len(pool))[dd <= 2]
        ci = near[np.argsort(sc[near], kind='stable')[:ncut]] if len(near) >= ncut else np.argsort(sc, kind='stable')[:ncut]
        keep = np.setdiff1d(np.arange(len(pool)), ci)
        out.append(dict(p=int(R[i]['p']), d=R[i]['d'], hit=int(y in pool[keep])))
        k_n[pool] += 1; h_r[rr] += 1; h_q[qq] += 1; h_d[dd] += 1
        k_r[rr] += 1; k_q[qq] += 1; k_d[dd] += 1
        h_n[y] += int(y in pool)
    return out
rc_ = replayC()
yrs = {}
for x in rc_: yrs.setdefault(x['d'][:4], []).append(x)
print('\n=== C 方案（砍 d≤2）分年 ===')
for y in sorted(yrs):
    hr, e, h = summ(yrs[y]); print(f'  {y}  {len(yrs[y])} 期  中 {h}  {hr:.2f}%  EV {e*100:+.2f}%')
json.dump(dict(fatal=[[r0[0], r0[1], r0[2], round(r0[3], 3), r0[4], r0[5], round(r0[6], 3)] for r0 in rows],
               tops=tops), open('an37b.json', 'w'), ensure_ascii=False, default=lambda o: int(o))
print('saved')
