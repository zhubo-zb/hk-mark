# -*- coding: utf-8 -*-
# 审计 C：测试段逐个号的边际 ΔEV（这是"审计表"的核心）；并补分组卡方
import json, numpy as np
from scipy.stats import chisquare
R = [r for r in json.load(open('final9.json'))['recs'] if 'c' in r and 'sn' in r]
N = len(R); sn = np.array([r['sn'] for r in R], dtype=int)
C = np.zeros((N, 50), bool)
for i, r in enumerate(R): C[i, r['c']] = True
cov = C[np.arange(N), sn].astype(int)
tr = 1573

def stat(add, s0, s1):
    hit = 0; ks = 0
    for i in range(s0, s1):
        s = set(R[i]['c']) | set(add)
        hit += (sn[i] in s); ks += len(s)
    return hit/(s1-s0), ks/(s1-s0)
def ev(h, k): return h*47/k-1

e0 = ev(*stat(set(), tr, N))
print(f"测试段原池 EV {e0*100:.2f}%")
print("\n=== 测试段：每个号单独护住后的 ΔEV（全 49）===")
rows = []
for k in range(1, 50):
    s = sn[tr:] == k; n = int(s.sum())
    h, kk = stat({k}, tr, N)
    rows.append(dict(k=k, n=n, de=float((ev(h, kk)-e0)*100), kk=float(kk)))
print(f"{'号':>3}{'测试期开出':>10}{'ΔEV':>9}")
for r in sorted(rows, key=lambda x: -x['de'])[:12]:
    print(f"{r['k']:>3}{r['n']:>10}{r['de']:>+8.2f}")
print('  ...')
for r in sorted(rows, key=lambda x: -x['de'])[-6:]:
    print(f"{r['k']:>3}{r['n']:>10}{r['de']:>+8.2f}")
posn = sum(1 for r in rows if r['de'] > 0)
print(f"\n测试段边际为正的号：{posn}/49 个")

# 1+48 与 1 的逐年
def ev_year(add, y):
    idx = np.where(np.array([r['d'][:4] for r in R]) == y)[0]
    hit = 0; ks = 0
    for i in idx:
        s = set(R[i]['c']) | set(add); hit += (sn[i] in s); ks += len(s)
    return ev(hit/len(idx), ks/len(idx))*100
print("\n=== 逐年：原池 / 护1 / 护1+48 ===")
print(f"{'年':<6}{'原池':>9}{'护1':>9}{'护1+48':>10}")
yrs = sorted(set(r['d'][:4] for r in R))
for y in yrs:
    print(f"{y:<6}{ev_year(set(),y):>8.2f}%{ev_year({1},y):>8.2f}%{ev_year({1,48},y):>9.2f}%")

# 分组卡方
ht = np.zeros(10); ha = np.zeros(10); hz = np.zeros(5); haz = np.zeros(5)
for i in range(N):
    ht[sn[i] % 10] += 1; ha[sn[i] % 10] += 1 if False else 0
    if cov[i] == 0: ht[sn[i] % 10] += 0
for i in range(N):
    ha[sn[i] % 10] += 0
# 重算（上面写错，重来）
ht = np.zeros(10); ha = np.zeros(10); hz = np.zeros(5); haz = np.zeros(5)
for i in range(N):
    t = sn[i] % 10; z = (sn[i]-1)//10
    ha[t] += 1; haz[z] += 1
    if cov[i] == 0: ht[t] += 1; hz[z] += 1
print(f"\n尾级 漏期分布 {ht.astype(int)} vs 全期 {ha.astype(int)}  p={chisquare(ht, ha/ha.sum()*ht.sum()).pvalue:.4f}")
print(f"区段 漏期分布 {hz.astype(int)} vs 全期 {haz.astype(int)}  p={chisquare(hz, haz/haz.sum()*hz.sum()).pvalue:.4f}")

# 尾1 内部：1/11/21/31/41 各自漏率
print("\n=== 尾 1 的五个号（看口子是号码级还是尾级）===")
for k in [1, 11, 21, 31, 41]:
    s = sn == k; n = int(s.sum()); m = int((s & (cov == 0)).sum())
    print(f"  {k:>2} 号  开出 {n:>3}  漏 {m:>3}  漏率 {(m/n*100 if n else 0):>5.1f}%")

# 48 号详情
s = sn == 48; n = int(s.sum())
print(f"\n48 号：全期开出 {n}  漏 {int((s&(cov==0)).sum())} ({((s&(cov==0)).sum()/n*100):.1f}%)  测试段开出 {int((sn[tr:]==48).sum())}  ΔEV {[r for r in rows if r['k']==48][0]['de']:+.2f}")

json.dump(dict(e0=float(e0), rows=rows, posn=posn,
               yrs=[[y, float(ev_year(set(),y)), float(ev_year({1},y)), float(ev_year({1,48},y))] for y in yrs],
               ht=[int(x) for x in ht], ha=[int(x) for x in ha],
               hz=[int(x) for x in hz], haz=[int(x) for x in haz],
               p_tail=float(chisquare(ht, ha/ha.sum()*ht.sum()).pvalue),
               p_zone=float(chisquare(hz, haz/haz.sum()*hz.sum()).pvalue)), open('audit_c.json','w'), ensure_ascii=False)
print("\nsaved audit_c.json")
