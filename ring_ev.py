# -*- coding: utf-8 -*-
# 环 1（= 本命年肖，永远 5 码）被池打压的代价与修补成本
import json, numpy as np
R = [x for x in json.load(open('final9.json'))['recs'] if 'c' in x and 'sn' in x]
N = len(R); sn = np.array([x['sn'] for x in R], dtype=int)
C = np.zeros((N, 50), bool)
for i, x in enumerate(R): C[i, x['c']] = True
cov = C[np.arange(N), sn].astype(int)
ring1 = [1, 13, 25, 37, 49]
yr = np.array([x['d'][:4] for x in R])

def stat(add, idx=None):
    idx = range(N) if idx is None else idx
    hit = 0; ks = 0
    for i in idx:
        s = set(R[i]['c']) | set(add)
        hit += (sn[i] in s); ks += len(s)
    return hit/len(idx), ks/len(idx)
def ev(h, k): return h*47/k-1

print("=== 环 1 的 5 个号，各自被池漏掉多少（全样本）===")
for k in ring1:
    s = sn == k; n = int(s.sum()); m = int((s & (cov == 0)).sum())
    print(f"  {k:>2} 号  开出 {n:>3}  漏 {m:>3}  漏率 {m/n*100:>5.1f}%")
print(f"  → 环 1 整环覆盖 {np.mean([int(any(x in R[i]['c'] for x in ring1)) for i in range(N) if sn[i] % 12 == 1])*100:.1f}%")
other = [np.mean([int(any(x in R[i]['c'] for x in range(1,50) if (x-1)%12+1 == rk)) for i in range(N) if sn[i] % 12 == rk]) for rk in range(2, 13)]
print(f"  → 其余 11 环整环覆盖 {np.mean(other)*100:.1f}%（每环 {min(other)*100:.1f}%~{max(other)*100:.1f}%）")

print("\n=== 修补成本：护整环 1 vs 只护 01 ===")
hb, kb = stat(set())
h1, k1 = stat({1})
hr, kr = stat(ring1)
print(f"  原池        命中 {hb*100:.2f}%  码 {kb:.2f}  47倍 EV {ev(hb,kb)*100:+.2f}%")
print(f"  只护 01     命中 {h1*100:.2f}%  码 {k1:.2f}  47倍 EV {ev(h1,k1)*100:+.2f}%")
print(f"  护整环1(5码) 命中 {hr*100:.2f}%  码 {kr:.2f}  47倍 EV {ev(hr,kr)*100:+.2f}%")
print(f"  护整环代价：+{kr-kb:.2f} 码 / +{(hr-hb)*100:.2f} 点命中 → 门槛要 {hb/kb*100*(kr-kb)/1:.2f} 点，实得 {(hr-hb)*100:.2f}")

print("\n=== 逐年：原池 / 只护01 / 护整环1 ===")
print(f"{'年':<6}{'期数':>5}{'原EV':>9}{'护01':>9}{'护整环':>9}{'环码数变化':>10}")
for y in sorted(set(yr)):
    idx = [i for i in range(N) if yr[i] == y]
    a = stat(set(), idx); b = stat({1}, idx); c = stat(ring1, idx)
    print(f"{y:<6}{len(idx):>5}{ev(*a)*100:>8.2f}%{ev(*b)*100:>8.2f}%{ev(*c)*100:>8.2f}%{c[1]-a[1]:>+10.2f}")

print("\n=== 2026 单年精算 ===")
i26 = [i for i in range(N) if yr[i] == '2026']
m26 = [i for i in i26 if sn[i] % 12 == 1]
o26 = [i for i in i26 if sn[i] % 12 != 1]
print(f"  2026 共 {len(i26)} 期；环1（马）作为特码 {len(m26)} 期，池覆盖 {np.mean([cov[i] for i in m26])*100:.1f}%")
print(f"  其余 {len(o26)} 期覆盖 {np.mean([cov[i] for i in o26])*100:.1f}%")
print(f"  若环1全护：这 {len(m26)} 期全中 → 2026 命中 {(np.mean([cov[i] for i in o26])*len(o26)+len(m26))/len(i26)*100:.2f}%，原 {np.mean([cov[i] for i in i26])*100:.2f}%")

print("\n=== 置换：随机护 5 个号，与护整环 1 比（全样本 EV）===")
rng = np.random.default_rng(5); pe = []
for _ in range(400):
    ra = set(int(x) for x in rng.choice(range(1, 50), 5, replace=False))
    pe.append(ev(*stat(ra)))
pe = np.array(pe)
print(f"  护整环1 EV {ev(hr,kr)*100:+.2f}%   随机护5号：中位 {np.median(pe)*100:+.2f}%  95% {np.percentile(pe,95)*100:+.2f}%  max {pe.max()*100:+.2f}%  p={(pe>=ev(hr,kr)).mean():.3f}")

json.dump(dict(ring1=ring1, hb=float(hb), kb=float(kb), h1=float(h1), k1=float(k1),
               hr=float(hr), kr=float(kr), cov_ring1=float(np.mean([int(any(x in R[i]['c'] for x in ring1)) for i in range(N) if sn[i] % 12 == 1])),
               cov_other=float(np.mean(other)),
               yrs=[[y, len([i for i in range(N) if yr[i]==y]),
                     float(ev(*stat(set(), [i for i in range(N) if yr[i]==y]))*100),
                     float(ev(*stat({1}, [i for i in range(N) if yr[i]==y]))*100),
                     float(ev(*stat(ring1, [i for i in range(N) if yr[i]==y]))*100),
                     float(stat(ring1, [i for i in range(N) if yr[i]==y])[1]-stat(set(), [i for i in range(N) if yr[i]==y])[1])]
                    for y in sorted(set(yr))],
               perm_med=float(np.median(pe)), perm95=float(np.percentile(pe,95)), perm_max=float(pe.max()),
               p_perm=float((pe >= ev(hr,kr)).mean()),
               y26=dict(n=len(i26), ring_n=len(m26), ring_cov=float(np.mean([cov[i] for i in m26])),
                        oth_cov=float(np.mean([cov[i] for i in o26])), base=float(np.mean([cov[i] for i in i26])),
                        after=float((np.mean([cov[i] for i in o26])*len(o26)+len(m26))/len(i26))),
               ring_each=[(k, int((sn==k).sum()), int(((sn==k)&(cov==0)).sum())) for k in ring1]),
          open('ring_ev.json','w'), ensure_ascii=False)
print("\nsaved ring_ev.json")
