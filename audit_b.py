# -*- coding: utf-8 -*-
# 审计 B：训练段算净账挑号，测试段验组合；随机 m 个号做置换对照
import json, numpy as np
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
hb, kb = stat(set(), 0, tr)
neth = {}
for k in range(1, 50):
    h, kk = stat({k}, 0, tr)
    dh = (h-hb)*100; dk = kk-kb
    allow = hb*dk/kb*100
    neth[k] = dh - allow
print(f"训练段基准 h={hb:.4f} k={kb:.4f}")
rank = sorted(neth.items(), key=lambda x: -x[1])
print("\n=== 训练段净账 top12 ===")
for k, v in rank[:12]:
    print(f"  {k:>2} 号  net {v:+.3f}")

print("\n=== OOS：训练段挑 top-m 护住，测试段看 EV ===")
print(f"{'m':>2}  {'挑的号':<26}{'测试EV':>9}{'Δ':>8}")
e0 = ev(*stat(set(), tr, N))
print(f"{0:>2}  {'（不护）':<26}{e0*100:>8.2f}%{0:>7.2f}")
res = []
for m in range(1, 9):
    A = [k for k, _ in rank[:m]]
    e = ev(*stat(set(A), tr, N))
    res.append((m, A, e))
    print(f"{m:>2}  {' '.join(f'{x:02d}' for x in A):<26}{e*100:>8.2f}%{(e-e0)*100:>+7.2f}")

print("\n=== 置换：随机挑 m 个号护住，测试段 EV 分布（300 次）===")
rng = np.random.default_rng(21)
print(f"{'m':>2}  {'中位':>8}{'95%':>8}{'max':>8}{'实测':>8}{'p':>7}")
for m, A, e in res:
    pe = []
    for _ in range(300):
        ra = set(int(x) for x in rng.choice(range(1, 50), m, replace=False))
        pe.append(ev(*stat(ra, tr, N)))
    pe = np.array(pe)
    print(f"{m:>2}  {np.median(pe)*100:>7.2f}%{np.percentile(pe,95)*100:>7.2f}%{pe.max()*100:>7.2f}%{e*100:>7.2f}%{(pe>=e).mean():>7.3f}")

# 1 号 + 训练段其他净正号，逐个加，看会不会被稀释
print("\n=== 只加 1 号，再一个一个往里加训练段净正号 ===")
order = [k for k, v in rank if v > 0.02 and k != 1]
for tag, A in [('1', [1])] + [(f'1+{k:02d}', [1, k]) for k in order] + \
             [('1+' + '+'.join(f'{k:02d}' for k in order), [1] + order)]:
    e = ev(*stat(set(A), tr, N))
    print(f"  {tag:<22} 测试段 EV {e*100:>6.2f}%  (Δ {(e-e0)*100:+.2f})")

json.dump(dict(neth={str(k): float(v) for k, v in neth.items()}, rank=[[int(k), float(v)] for k, v in rank],
               res=[[int(m), [int(x) for x in A], float(e)] for m, A, e in res], e0=float(e0)),
          open('audit_b.json','w'), ensure_ascii=False)
print("\nsaved audit_b.json")
