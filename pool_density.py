# -*- coding: utf-8 -*-
import json, numpy as np
R=[x for x in json.load(open('final9.json'))['recs'] if 'c' in x and 'sn' in x]
N=len(R); sn=np.array([x['sn'] for x in R],int)
inp=np.zeros((N,50),bool)
for i,x in enumerate(R): inp[i,x['c']]=True
print(f"池记录 {N} 期，均码 {inp.sum(1).mean():.2f}，整体命中 {np.mean(inp[np.arange(N),sn])*100:.2f}%")
overall=np.mean(inp[np.arange(N),sn])/inp.sum(1).mean()*100
print(f"每码平均密度 {overall:.3f}%\n")
print(f"{'号':>3}{'环':>4}{'层':>4}{'在池期':>7}{'中':>5}{'密度':>8}{'差均':>8}")
rows=[]
for n in range(1,50):
    k=int(inp[:,n].sum()); h=int((inp[:,n]&(sn==n)).sum())
    d=h/k*100 if k else 0
    rows.append((n,(n-1)%12+1,(n-1)//12+1,k,h,round(d,3)))
    rows.sort(key=lambda t:-t[5])
print("  按密度降序：")
for x in rows:
    print(f"{x[0]:>3}{x[1]:>4}{x[2]:>4}{x[3]:>7}{x[4]:>5}{x[5]:>7.2f}%{x[5]-overall:>+7.2f}")
den=np.array([x[5] for x in rows])
print(f"\n密度分布：最低 {den.min():.2f}%  最高 {den.max():.2f}%  标准差 {den.std():.3f}  均值 {den.mean():.2f}%")
print(f"最高/最低 = {den.max()/min(x for x in den if x>0):.2f} 倍")
# 环内平均密度
print("\n=== 每环平均池内密度 ===")
for r in range(1,13):
    cs=[x for x in rows if x[1]==r]
    print(f"  环{r:>2} 码{len(cs)}  平均密度 {np.mean([c[5] for c in cs]):.2f}%  最高 {max(c[5] for c in cs):.2f}%  最低 {min(c[5] for c in cs):.2f}%")
print("\n=== 每层平均池内密度 ===")
for q in range(1,6):
    cs=[x for x in rows if x[2]==q]
    print(f"  q{q} 码{len(cs)}  平均密度 {np.mean([c[5] for c in cs]):.2f}%")
json.dump(dict(overall=float(overall),rows=rows,std=float(den.std())),open('pool_density.json','w'),ensure_ascii=False)
print("\nsaved")
