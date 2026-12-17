# -*- coding: utf-8 -*-
# 审计 A：全 49 号逐个算"护住"的净账；并定位口子是号码级 / 尾级 / 区段级 / 肖级
import json, numpy as np
from scipy.stats import chisquare
R = [r for r in json.load(open('final9.json'))['recs'] if 'c' in r and 'sn' in r]
N = len(R); sn = np.array([r['sn'] for r in R], dtype=int)
sz = [r['sz'] for r in R]
C = np.zeros((N, 50), bool)
for i, r in enumerate(R): C[i, r['c']] = True
cov = C[np.arange(N), sn].astype(int)
tr = 1573
base_h = cov.mean(); base_k = np.mean([len(r['c']) for r in R])

def stat(add, s0=0, s1=N):
    hit = 0; ks = 0
    for i in range(s0, s1):
        s = set(R[i]['c']) | set(add)
        hit += (sn[i] in s); ks += len(s)
    n = s1-s0
    return hit/n, ks/n

print(f"基准 h={base_h:.4f} k={base_k:.4f}  门槛 h/k={base_h/base_k*100:.3f}%")

# A) 49 号逐个
rows = []
for k in range(1, 50):
    s = sn == k; n = int(s.sum())
    m = int((s & (cov == 0)).sum())
    h, kk = stat([k])
    dh = (h-base_h)*100; dk = kk-base_k
    allow = base_h*dk/base_k*100
    rows.append(dict(k=k, n=n, m=m, mr=m/n if n else 0, dh=dh, dk=dk, allow=allow, net=dh-allow))
print("\n=== A. 49 号护住净账（按净收益排序，全部）===")
print(f"{'号':>3}{'开出':>6}{'漏':>5}{'漏率':>8}{'dh':>8}{'dk':>7}{'allow':>8}{'net':>8}")
for r in sorted(rows, key=lambda x: -x['net']):
    flag = ' <<<' if r['net'] > 0.02 else ''
    print(f"{r['k']:>3}{r['n']:>6}{r['m']:>5}{r['mr']*100:>7.1f}%{r['dh']:>+8.3f}{r['dk']:>+7.3f}{r['allow']:>+8.3f}{r['net']:>+8.3f}{flag}")
pos = [r for r in rows if r['net'] > 0.02]
print(f"\n净收益 >0.02 的号：{len(pos)} 个 → {[r['k'] for r in pos]}")

# B) 口子在哪一级
print("\n=== B. 按尾 / 按区段 / 按肖 的漏率 ===")
def group_stat(keyfn, name):
    g = {}
    for i in range(N):
        s = keyfn(sn[i])
        g.setdefault(s, [0, 0])
        g[s][0] += 1; g[s][1] += (1-cov[i])
    rowss = [(s, v[0], v[1], v[1]/v[0] if v[0] else 0) for s, v in g.items()]
    print(f"  [{name}]")
    for s, n, m, mr in sorted(rowss, key=lambda x: -x[3]):
        print(f"    {s!s:<16} 开出 {n:>4}  漏 {m:>4}  漏率 {mr*100:>5.1f}%")
    return rowss

tails = group_stat(lambda k: f"尾{k%10}", '尾数')
zones = group_stat(lambda k: f"{(k-1)//10*10+1}-{(k-1)//10*10+10}", '十位区段')
zx = group_stat(lambda k: sz[0], '—')  # placeholder
# 肖级需要按期内的 sz
gz = {}
for i in range(N):
    s = sz[i]; gz.setdefault(s, [0, 0]); gz[s][0] += 1; gz[s][1] += (1-cov[i])
print("  [特肖]")
ord_ = ['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
for s in ord_:
    if s in gz:
        n, m = gz[s]; print(f"    {s:<4} 开出 {n:>4}  漏 {m:>4}  漏率 {m/n*100:>5.1f}%")

# 尾级卡方：漏期尾分布 vs 全期尾分布
h_miss_tail = np.zeros(10); h_all_tail = np.zeros(10)
for i in range(N):
    h_all_tail[sn[i] % 10] += 1
    if cov[i] == 0: h_miss_tail[sn[i] % 10] += 1
exp = h_all_tail / h_all_tail.sum() * h_miss_tail.sum()
print(f"\n  尾级卡方 p = {chisquare(h_miss_tail, exp).pvalue:.4f}")
hc = np.zeros(5); ha = np.zeros(5)
for i in range(N):
    z = (sn[i]-1)//10
    ha[z] += 1
    if cov[i] == 0: hc[z] += 1
exp2 = ha/ha.sum()*hc.sum()
print(f"  区段级卡方 p = {chisquare(hc, exp2).pvalue:.4f}")

json.dump(dict(rows=[dict(k=int(r['k']),n=int(r['n']),m=int(r['m']),mr=float(r['mr']),
                          dh=float(r['dh']),dk=float(r['dk']),allow=float(r['allow']),net=float(r['net'])) for r in rows],
               pos=[int(r['k']) for r in pos], base=[float(base_h), float(base_k)],
               tails=tails, zones=zones,
               p_tail=float(chisquare(h_miss_tail, exp).pvalue),
               p_zone=float(chisquare(hc, exp2).pvalue)), open('audit_a.json','w'), ensure_ascii=False,
          default=lambda o: int(o) if isinstance(o, np.integer) else (float(o) if isinstance(o, np.floating) else str(o)))
print("\nsaved audit_a.json")
