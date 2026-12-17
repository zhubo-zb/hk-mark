# -*- coding: utf-8 -*-
# 随机砍3置换 / 分月37vs34 / 347期砍码清单
import json, numpy as np
R = [x for x in json.load(open('final9.json'))['recs'] if 'c' in x and 'sn' in x]
N = len(R); sn = np.array([x['sn'] for x in R], int)
S = json.load(open('stat34.json'))['recs']
def rc(n): return (n - 1) % 12 + 1, (n - 1) // 12 + 1
r_ = np.array([rc(n)[0] for n in range(50)]); q_ = np.array([rc(n)[1] for n in range(50)])
P0 = 0.0216; AL = 25.0
def dist(a, b):
    ra, qa = rc(a); rb, qb = rc(b)
    return max(min(abs(ra - rb), 12 - abs(ra - rb)), abs(qa - qb))
DD = np.array([[dist(a, b) for b in range(50)] for a in range(50)])

# 随机砍 3 置换（保留池结构，每期从池内随机砍 3 个）
pools = [np.array(R[i]['c']) for i in range(1, N)]
sns = sn[1:]
rng = np.random.default_rng(20261213)
res = []
for t in range(400):
    h = 0
    for p, y in zip(pools, sns):
        ncut = len(p) - 34
        cut = rng.choice(p, ncut, replace=False)
        h += int(y not in cut)
    res.append(h / len(pools) * 100)
res = np.array(res)
print(f'随机砍3（400次）: 中位 {np.median(res):.2f}%  均值 {res.mean():.2f}%  95%区间 [{np.percentile(res,2.5):.2f}, {np.percentile(res,97.5):.2f}]  最大 {res.max():.2f}%')
print(f'实测按分数砍: 73.22%  → 分位 {(res<73.22).mean()*100:.0f}%')
e_r = np.median(res) * 47 / 34 - 100
print(f'随机砍 EV: {e_r:+.2f}%')

# 分月 37 vs 34
def month_map(recs):
    d = {}
    for x in recs: d.setdefault(x['d'][:7], []).append(x['hit'])
    return d
m37 = {}
for i in range(1, N):
    m37.setdefault(R[i]['d'][:7], []).append(int(sn[i] in R[i]['c']))
m34 = month_map(S)
print('\n=== 2026 分月：37 码 vs 34 码 ===')
print('月份    期数  37中  37率   34中  34率   差')
tm = sorted([k for k in m37 if k.startswith('2026')])[-12:]
for k in tm:
    a = m37[k]; b = m34.get(k, [])
    print(f'{k}  {len(a):>3}  {sum(a):>3}  {sum(a)/len(a)*100:>5.1f}%  {sum(b):>3}  {sum(b)/len(b)*100:>5.1f}%  {(sum(a)/len(a)-sum(b)/len(b))*100:>+5.1f}')

# 347 期砍码
k_n = np.zeros(50); h_n = np.zeros(50); k_r = np.zeros(13); h_r = np.zeros(13)
k_q = np.zeros(6); h_q = np.zeros(6); k_d = np.zeros(8); h_d = np.zeros(8)
last = None
for i in range(1, N):
    pool = np.array(R[i]['c']); prev = sn[i - 1]; y = sn[i]
    rr = r_[pool]; qq = q_[pool]; dd = DD[prev][pool]
    k_n[pool] += 1; h_r[rr] += 1; h_q[qq] += 1; h_d[dd] += 1
    k_r[rr] += 1; k_q[qq] += 1; k_d[dd] += 1
    h_n[y] += int(y in pool)
    last = dict(pool=pool, prev=y)
# next9 里 347 期的池
F = json.load(open('final9.json'))
n9 = F.get('next9')
print('\nnext9 type', type(n9))
if isinstance(n9, dict): print(list(n9.keys())[:5])
elif isinstance(n9, list): print(json.dumps(n9[0], ensure_ascii=False)[:300] if n9 else 'empty')
c347 = None
if isinstance(n9, dict):
    for key in ('c', 'pool', 'recs'):
        if key in n9:
            c347 = n9[key]; break
print('c347', c347)
