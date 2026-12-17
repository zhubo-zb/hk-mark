# -*- coding: utf-8 -*-
import json, numpy as np
R=[x for x in json.load(open('final9.json'))['recs'] if 'c' in x and 'sn' in x]
N=len(R); sn=np.array([x['sn'] for x in R],int); M=N-1
def rc(n): return (n-1)%12+1,(n-1)//12+1
r_=np.array([rc(n)[0] for n in range(50)]); q_=np.array([rc(n)[1] for n in range(50)])
P0=0.0216; AL=25.0
def dist(a,b):
    ra,qa=rc(a); rb,qb=rc(b); return max(min(abs(ra-rb),12-abs(ra-rb)),abs(qa-qb))
DD=np.array([[dist(a,b) for b in range(50)] for a in range(50)])

def run(K, s=1, e=M):
    k_n=np.zeros(50);h_n=np.zeros(50);k_r=np.zeros(13);h_r=np.zeros(13)
    k_q=np.zeros(6);h_q=np.zeros(6);k_d=np.zeros(8);h_d=np.zeros(8)
    H=0;KS=0;n=0
    for i in range(max(1,s),e+1):
        pool=np.array(R[i]['c']); prev=sn[i-1]
        rr=r_[pool];qq=q_[pool];dd=DD[prev][pool]
        sc=0.5*((h_n+AL*P0)/(k_n+AL))[pool]+0.2*((h_r+AL*P0)/(k_r+AL))[rr]+0.2*((h_q+AL*P0)/(k_q+AL))[qq]+0.1*((h_d+AL*P0)/(k_d+AL))[dd]
        take=pool[np.argsort(-sc,kind='stable')[:min(K,len(pool))]]
        H+=int(sn[i] in take); KS+=len(take); n+=1
        k_n[pool]+=1;h_r[rr]+=1;h_q[qq]+=1;h_d[dd]+=1
        k_r[rr]+=1;k_q[qq]+=1;k_d[dd]+=1
        h_n[sn[i]]+=int(sn[i] in pool)
    return H/n,KS/n
def ev(h,k): return h*47/k-1
print(f"{'K':>4}{'命中':>8}{'EV':>9}")
for K in (28,29,30,31,32,33,34,36):
    h,k=run(K); print(f"{K:>4}{h*100:>7.1f}%{ev(h,k)*100:>8.2f}%")
print("\n=== 2026 单年 ===")
i26=[i for i in range(1,N) if R[i]['d'][:4]=='2026']
for K in (29,32,34,36):
    h,k=run(K,i26[0],i26[-1]); print(f"  K={K}  {h*100:>5.1f}%  {k:>4.1f}码  EV {ev(h,k)*100:>+5.2f}%")

# 347 期：用全历史密度打分
PH=json.load(open('pool_density.json'))
dens={x[0]:x[5] for x in PH['rows']}
ring_d=np.zeros(13); layer_d=np.zeros(6); cnt_r=np.zeros(13); cnt_q=np.zeros(6)
for n in range(1,50):
    ring_d[r_[n]]+=dens[n]; cnt_r[r_[n]]+=1
    layer_d[q_[n]]+=dens[n]; cnt_q[q_[n]]+=1
ring_d/=cnt_r; layer_d/=cnt_q
C37=json.load(open('_c37.json')) if False else None
c37=list(range(1,50))
base=[3,4,5,6,7,8,9,11,12,15,16,17,18,19,20,21,23,24,27,28,29,30,31,32,33,35,36,39,40,41,42,43,44,45,47,48,1]
prev=18
sc={}
for n in base:
    s1=(dens[n]+AL*P0)/(1+AL)  # 近似
    sc[n]=0.5*dens[n]+0.2*ring_d[r_[n]]+0.2*layer_d[q_[n]]+0.1*(2.16 if dist(prev,n)>=4 else (2.16 if dist(prev,n)==0 else 1.90))
def ev2(h,k): return h*47/k-1
print("\n=== 347 期 37 码基准池 按双筛分数排序 ===")
rank=sorted(base,key=lambda n:-sc[n])
for n in rank:
    print(f"  {n:02d} 环{r_[n]:>2} q{q_[n]} d={dist(prev,n)}  分 {sc[n]:.3f}  {'★' if n==1 else ''}")
for K in (32,34):
    take=rank[:K]
    print(f"\n  K={K}: {' '.join(f'{x:02d}' for x in sorted(take))}")
json.dump(dict(rank=rank,scores={n:round(sc[n],4) for n in base}),open('pick347.json','w'),ensure_ascii=False)
print("\nsaved pick347.json")
