# -*- coding: utf-8 -*-
"""把自动搜出来的规则当真规则验：码数/命中/分年/连错/稳定性"""
import json
import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
import exp_search as E
N=len(rows); CMc=[codes_map(l) for l in lys]; ORDER=E.ORDER
Z=E.Z;NUM=E.NUM;INC=E.INC;S=E.S;W=E.W
sd=S.reshape(-1,S.shape[2]).std(0)+1e-9
Sn=S/sd; Wn=W/sd
sc=Sn@Wn.T
rates=[]
for r in range(len(W)):
    s=sc[100:,:,r]; idx=np.argpartition(-s,8,axis=1)[:,:9]
    h=INC[100:][np.arange(s.shape[0])[:,None],idx].any(1); rates.append(h.mean())
rates=np.array(rates)
top=np.argsort(-rates)[:12]
def name(r):
    w=W[r]; nz=np.nonzero(w)[0]
    tag=['生肖w%d'%x for x in []]
    lbl=[]
    for k in nz:
        lbl.append(('+%s'%k if w[k]>0 else '-%s'%k))
    return ' & '.join(lbl)
def detail(r):
    s=Sn[:,:,None] if False else None
    sc_=sc[:,:,r]
    sel=[]
    for t in range(100,N):
        v=sc_[t]; idx=np.argsort(-v)[:9]
        sel.append(idx)
    hits=0;nc=0;ret=0.0;mx=0;c=0;byyear={}
    for t in range(100,N):
        idx=sel[t-100]; codes=sorted(sum([CMc[t][ORDER[i]] for i in idx],[]))
        h=NUM[t] in set(codes); nc+=len(codes)
        y=LYS[t] if False else int(lys[t]); d=byyear.setdefault(d,None) if False else None
        yr=rows[t][0][:4] if isinstance(rows[t][0],str) else str(lys[t])
        yy=byyear.setdefault(yr,[0,0,0.0,0,0])
        yy[0]+=1; yy[2]+= (46.0/len(codes)-1.0) if h else -1.0; yy[3]+=len(codes)
        if h: hits+=1; c=0; yy[1]+=1
        else: ret-=1.0; c+=1; mx=max(mx,c); yy[4]=max(yy[4],c)
        yy[0]=yy[0]
    print('规则#%d %s  中%.2f%% 均%.2f码 每元%+.2f%% 最长连错%d'%(r,name(r),100*hits/(N-100),nc/(N-100),100*(ret+sum((46.0/len(sorted(sum([CMc[t][ORDER[i]] for i in sel[t-100]],[])))-1.0) for t in []) or 0)/ (N-100) if False else 0,mx))
    return hits,nc,ret,mx,byyear,sel
print('规则总数',len(W))
for r in top: print('#%d %s 命中%.2f%%'%(r,name(r),100*rates[r]))
# 详算第一名的真实收益
r=int(np.argmax(rates))
best=None
for rr in top[:5]:
    hits=0;nc=0;ret=0.0;mx=0;c=0;by={}
    for t in range(100,N):
        v=sc[t,:,rr]; idx=np.argsort(-v)[:9]
        codes=sorted(sum([CMc[t][ORDER[i]] for i in idx],[]))
        h=NUM[t] in set(codes); nc+=len(codes)
        yr=str(lys[t]); by.setdefault(yr,[0,0,0.0,0,0])
        by[yr][3]+=len(codes)
        if h: hits+=1; ret+=46.0/len(codes)-1.0; c=0; by[yr][1]+=1
        else: ret-=1.0; c+=1; mx=max(mx,c); by[yr][4]=max(by[yr][4],c)
        by[yr][0]+=1; by[yr][2]+=(46.0/len(codes)-1.0) if h else -1.0
    n=N-100
    print('\n=== 规则#%d %s\n 中%.2f%% 均%.2f码 每元%+.2f%% 总%+.1f手 最长连错%d'
          %(rr,name(rr),100*hits/n,nc/n,100*ret/n,ret,mx))
    if best is None: best=rr
    for y,v in sorted(by.items()): print('   %s 打%d 中%d %.2f%% 均%.1f码 最长%d 每元%+.2f%%'%(y,v[0],v[1],100*v[1]/v[0],v[3]/v[0],v[4],100*v[2]/v[0]))
json.dump(dict(top=[[int(r),name(int(r)),float(rates[r])] for r in top],best=int(r)),open('eval_search.json','w'),ensure_ascii=False)
