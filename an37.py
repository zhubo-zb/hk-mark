# -*- coding: utf-8 -*-
# 37 中而 34 未中：原因定位 + 砍码方向实验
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

# 复现一次完整回放，同时记录全部中间量
recs = []
k_n = np.zeros(50); h_n = np.zeros(50); k_r = np.zeros(13); h_r = np.zeros(13)
k_q = np.zeros(6); h_q = np.zeros(6); k_d = np.zeros(8); h_d = np.zeros(8)
for i in range(1, N):
    pool = np.array(R[i]['c']); prev = sn[i - 1]; y = sn[i]
    rr = r_[pool]; qq = q_[pool]; dd = DD[prev][pool]
    sc = (0.5 * ((h_n + AL * P0) / (k_n + AL))[pool]
          + 0.2 * ((h_r + AL * P0) / (k_r + AL))[rr]
          + 0.2 * ((h_q + AL * P0) / (k_q + AL))[qq]
          + 0.1 * ((h_d + AL * P0) / (k_d + AL))[dd])
    order = np.argsort(-sc, kind='stable')
    rank = np.empty(len(pool), int); rank[order] = np.arange(1, len(pool) + 1)
    # 单号自身历史密度（不含环/层），作为并列参考
    dn = ((h_n + AL * P0) / (k_n + AL))[pool]
    recs.append(dict(p=int(R[i]['p']), d=R[i]['d'], y=int(y), pool=pool, sc=sc,
                     rank=rank, dd=dd, dn=dn, big=len(pool)))
    k_n[pool] += 1; h_r[rr] += 1; h_q[qq] += 1; h_d[dd] += 1
    k_r[rr] += 1; k_q[qq] += 1; k_d[dd] += 1
    h_n[y] += int(y in pool)

print('期数', len(recs))

# ---------- 1. 池内分数排名桶的开出率 ----------
buckets = [(1, 3), (4, 6), (7, 10), (11, 15), (16, 20), (21, 25), (26, 30), (31, 33), (34, 40)]
print('\n=== 池内分数排名 → 真实开出率 ===')
print('排名区间   机会码数   开出次数   开出率')
for lo, hi in buckets:
    opp = 0; hit = 0
    for x in recs:
        pos = np.where((x['rank'] >= lo) & (x['rank'] <= hi) & (x['pool'] == x['y']))[0]
        n_in = int(((x['rank'] >= lo) & (x['rank'] <= hi)).sum())
        opp += n_in
        if len(pos): hit += 1
    print(f'{lo:>2}-{hi:<3}  {opp:>7}  {hit:>8}   {hit/opp*100:>6.2f}%')

# 末位 3 码 vs 其余
tot_cut = sum(int((x['rank'] >= 35).sum()) for x in recs)
hit_cut = sum(1 for x in recs if x['y'] in x['pool'][x['rank'] >= 35])
tot_rest = sum(int((x['rank'] < 35).sum()) for x in recs)
hit_rest = sum(1 for x in recs if x['y'] in x['pool'][x['rank'] < 35])
print(f'\n末位 3 码（排名35-37）：{tot_cut} 码次，开出 {hit_cut} 次 = {hit_cut/tot_cut*100:.2f}%')
print(f'前 34 码：{tot_rest} 码次，开出 {hit_rest} 次 = {hit_rest/tot_rest*100:.2f}%')

# ---------- 2. only37 明细 ----------
o37 = [x for x in recs if x['y'] in x['pool'] and x['rank'][list(x['pool']).index(x['y'])] >= 35]
print(f'\n=== 37 中而 34 未中：{len(o37)} 期 ===')
fr = {}
for x in o37:
    j = list(x['pool']).index(x['y']); rankj = int(x['rank'][j]); ddj = int(x['dd'][j])
    fr.setdefault(x['y'], []).append((rankj, ddj))
print('最常"被砍后开出"的号（次数 / 平均排名 / 平均距上期）')
for num, v in sorted(fr.items(), key=lambda t: -len(t[1]))[:12]:
    a = np.mean([t[0] for t in v]); b = np.mean([t[1] for t in v])
    print(f'  {num:02d}  {len(v):>3} 次  排名均 {a:.2f}  距离均 {b:.2f}')
# 这些期被砍码的 d 分布
dall = []
for x in recs:
    for j in range(len(x['pool'])):
        if x['rank'][j] >= 35: dall.append(int(x['dd'][j]))
dhi = [int(x['dd'][list(x['pool']).index(x['y'])]) for x in o37]
print(f'\n被砍码的 d 分布（全部）：{np.bincount(np.array(dall))[:6]}')
print(f'其中开出的被砍码 d 分布：{np.bincount(np.array(dhi))[:6]}')

# ---------- 3. 砍码方案实验 ----------
def replay(mode, K=34, w=0.0):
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
        K2 = min(K, len(pool))
        ncut = len(pool) - K2
        cand = np.arange(len(pool))
        if mode == 'A':
            cutidx = cand[np.argsort(sc, kind='stable')[:ncut]]
        elif mode in ('B', 'C', 'E'):
            lim = 1 if mode in ('B', 'E') else 2
            near = cand[dd <= lim]
            if mode == 'E':
                near = near[pool[near] != 1]
            cutidx = near[np.argsort(sc[near], kind='stable')[:ncut]] if len(near) >= ncut else cand[np.argsort(sc, kind='stable')[:ncut]]
        elif mode == 'D':
            s2 = sc.copy()
            s2[pool == 1] += 9
            cutidx = cand[np.argsort(s2, kind='stable')[:ncut]]
        elif mode == 'F':   # 组合：d<=1 加罚 w，再从低分砍
            s2 = sc - w * (dd <= 1)
            cutidx = cand[np.argsort(s2, kind='stable')[:ncut]]
        elif mode == 'G':   # d<=1 加罚 + 保 01
            s2 = sc - w * (dd <= 1)
            s2[pool == 1] += 9
            cutidx = cand[np.argsort(s2, kind='stable')[:ncut]]
        keep = np.setdiff1d(cand, cutidx)
        out.append(dict(p=int(R[i]['p']), d=R[i]['d'], y=int(y), hit=int(y in pool[keep]), n=len(keep)))
        k_n[pool] += 1; h_r[rr] += 1; h_q[qq] += 1; h_d[dd] += 1
        k_r[rr] += 1; k_q[qq] += 1; k_d[dd] += 1
        h_n[y] += int(y in pool)
    return out

def st(rs):
    n_ = len(rs); h = sum(x['hit'] for x in rs); hr = h / n_
    return hr * 100, h * 47 / 34 - 100, h
print('\n=== 砍 3 码方案对比（全样本 2360 期） ===')
runs = [('A 现状：按组合分砍最低 3', 'A', 0), ('B 优先砍 d≤1 邻域', 'B', 0), ('C 优先砍 d≤2 邻域', 'C', 0),
        ('D 保 01 不砍', 'D', 0), ('E 优先砍 d≤1 + 保 01', 'E', 0),
        ('F d≤1 加罚 0.05', 'F', 0.05), ('G d≤1 加罚 0.05 + 保 01', 'G', 0.05)]
res = {}
for nm, m, w in runs:
    rs = replay(m, 34, w); res[nm] = rs
    hr, e, h = st(rs); print(f'{nm:<24} {hr:>6.2f}%  EV {e:>+6.2f}%  中 {h}')
# 37 基准
b37 = [dict(hit=int(sn[i] in R[i]['c'])) for i in range(1, N)]
hr37 = sum(x['hit'] for x in b37) / len(b37) * 100
print(f'{"37 码基准":<24} {hr37:>6.2f}%  EV {hr37*47/36.58-100:>+6.2f}%')

json.dump(dict(o37=len(o37), freq={str(k): len(v) for k, v in fr.items()},
              res={k: st(v)[:2] for k, v in res.items()}),
          open('an37.json', 'w'), ensure_ascii=False, default=lambda o: int(o))
print('\nsaved an37.json')
