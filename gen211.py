import json,math
from collections import Counter,defaultdict
ao=json.load(open('ao_draws.json'));N=len(ao)
BO={}
for n in [1,2,7,8,12,13,18,19,23,24,29,30,34,35,40,45,46]: BO[n]='红'
for n in [3,4,9,10,14,15,20,25,26,31,36,37,41,42,47,48]: BO[n]='蓝'
for n in [5,6,11,16,17,21,22,27,28,32,33,38,39,43,44,49]: BO[n]='绿'
W=['红','蓝','绿'];SZ={'红':17,'蓝':16,'绿':16}
sp=[x['sp'] for x in ao];bw=[BO[x] for x in sp]
print("=== A. 特码波色分布（全样本）===")
c=Counter(bw)
for w in W: print(f"  {w}: {c[w]:>4} {100*c[w]/N:>6.2f}%  (码数{SZ[w]}, 随机{100*SZ[w]/49:.2f}%) z={(c[w]/N-SZ[w]/49)/math.sqrt((SZ[w]/49)*(1-SZ[w]/49)/N):+.2f}")
c2=Counter(bw[i] for i in range(N) if ao[i]['date'].startswith('2026'))
n2=sum(c2.values())
print("  2026:",{w:f"{100*c2[w]/n2:.2f}%" for w in W})
print("\n=== B. 上期波 → 下期波 转移（全样本）===")
T=defaultdict(Counter);T2=defaultdict(Counter)
for i in range(2,N):
    T[bw[i-2]][bw[i]]+=1
    T2[(bw[i-3],bw[i-2])][bw[i]]+=1
print(f"{'上期':<6}"+"".join(f"{w:>9}" for w in W)+"   卡方")
from scipy.stats import chi2_contingency
import numpy as np
mat=np.array([[T[a][b] for b in W] for a in W])
chi2,p,df,exp=chi2_contingency(mat)
print("  矩阵:"); 
for a in W: print(f"  {a:<5}"+"".join(f"{100*T[a][b]/sum(T[a].values()):>8.2f}%" for b in W)+f"  (n={sum(T[a].values())})")
print(f"  卡方={chi2:.2f} df={df} p={p:.4f} 随机基线 红34.69/蓝32.65/绿32.65")
print("\n  二阶（上两期）:")
mat2=np.array([[T2[(a,b)][c] for c in W] for a in W for b in W])
chi2b,pb,dfb,_=chi2_contingency(mat2)
print(f"  卡方={chi2b:.2f} df={dfb} p={pb:.4f}")
print("\n=== C. 上期7个号的波色构成 → 下期特波 ===")
def comp(nums,spt):
    c=Counter(BO[x] for x in nums+[spt])
    return (c['红'],c['蓝'],c['绿'])
cnt=defaultdict(Counter)
for i in range(1,N):
    k=comp(ao[i-1]['nums'],ao[i-1]['sp'])
    cnt[k][bw[i]]+=1
keys=sorted(cnt,key=lambda k:-sum(cnt[k].values()))
mat3=np.array([[cnt[k][w] for w in W] for k in keys])
chi3,p3,df3,_=chi2_contingency(mat3)
print(f"  构成组合 {len(keys)} 种, 卡方={chi3:.2f} df={df3} p={p3:.4f}")
for k in keys[:6]:
    t=sum(cnt[k].values())
    print(f"  上期(红{k[0]}蓝{k[1]}绿{k[2]}) n={t:<4}"+" ".join(f"{w}{100*cnt[k][w]/t:5.1f}%" for w in W))
print("\n=== E. 港彩当天7号波色构成 → 澳彩特波 ===")
hk=json.load(open('hk_draws.json'))
HK={x['period']:x for x in hk}
import datetime
def D(s): return datetime.date(int(s[:4]),int(s[5:7]),int(s[8:10]))
hd={}
for x in hk: hd.setdefault(x['date'],[]).append(x)
hkdates=sorted(hd)
cnte=defaultdict(Counter);tot=0
for i,x in enumerate(ao):
    d=x['date']
    prev=[q for q in hkdates if q<d]
    if not prev: continue
    h=hd[prev[-1]][0]
    k=comp(h['nums'],h['sp'])
    cnte[k][bw[i]]+=1;tot+=1
keys=sorted(cnte,key=lambda k:-sum(cnte[k].values()))
mat4=np.array([[cnte[k][w] for w in W] for k in keys])
chi4,p4,df4,_=chi2_contingency(mat4)
print(f"  港彩构成 {len(keys)} 种 n={tot} 卡方={chi4:.2f} df={df4} p={p4:.4f}")
for k in keys[:8]:
    t=sum(cnte[k].values())
    print(f"  港(红{k[0]}蓝{k[1]}绿{k[2]}) n={t:<4}"+" ".join(f"{w}{100*cnte[k][w]/t:5.1f}%" for w in W))
