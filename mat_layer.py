# -*- coding: utf-8 -*-
import json, numpy as np
R=[x for x in json.load(open('final9.json'))['recs'] if 'c' in x and 'sn' in x]
N=len(R); sn=np.array([x['sn'] for x in R],int)
q=[(x-1)//12+1 for x in sn]; r=[(x-1)%12+1 for x in sn]
cov=np.array([int(sn[i] in R[i]['c']) for i in range(N)])
print(f"{'层':>4}{'号段':>10}{'期数':>6}{'池覆盖':>9}{'池均含该层码':>13}")
rows=[]
for k in range(1,6):
    idx=[i for i in range(N) if q[i]==k]
    h=np.mean([cov[i] for i in idx])
    kk=np.mean([len([c for c in R[i]['c'] if (c-1)//12+1==k]) for i in idx])
    seg=f"{12*(k-1)+1}-{min(49,12*k)}"
    rows.append((k,seg,len(idx),round(float(h),4),round(float(kk),2))
    )
    print(f"{k:>4}{seg:>10}{len(idx):>6}{h*100:>8.1f}%{kk:>12.2f}")
print(f"\n{'环':>4}{'号':>16}{'期数':>6}{'池覆盖':>9}")
rowsR=[]
for k in range(1,13):
    idx=[i for i in range(N) if r[i]==k]
    h=np.mean([cov[i] for i in idx])
    n=k if k==1 else 4
    codes=[c for c in range(1,50) if (c-1)%12+1==k]
    rowsR.append((k,' '.join(f'{c:02d}' for c in codes),len(idx),round(float(h),4)))
    print(f"{k:>4}{' '.join(f'{c:02d}' for c in codes):>16}{len(idx):>6}{h*100:>8.1f}%")
json.dump(dict(layers=rows,rings=rowsR),open('mat_layer.json','w'),ensure_ascii=False)
print("\nsaved")
