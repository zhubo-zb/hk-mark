# -*- coding: utf-8 -*-
import json,numpy as np
def load(m): return np.array([int(r['special']) for r in json.load(open(m))['draws']])
KS=list(range(3,13)); LAGS=list(range(1,31))
def ring_rate(NUM,k,L,start=60):
    p=(NUM-1)%k; N=len(NUM); cnt=np.zeros((k,k)); h=0; n=0
    for t in range(N):
        if t>=start and t>=L:
            s=p[t-L]; pred=int(cnt[s].argmax())
            h+= (p[t]==pred); n+=1
        if t>=L: cnt[p[t-L],p[t]]+=1
    return h/n if n else 0.0
def codecnt(k):
    return np.array([len([x for x in range(1,50) if (x-1)%k==r]) for r in range(k)])
def ring_base(NUM,k,L,start=60):
    """按实际选中的环位码数算随机基线"""
    p=(NUM-1)%k; N=len(NUM); cnt=np.zeros((k,k)); cc=codecnt(k); h=0; n=0
    for t in range(N):
        if t>=start and t>=L:
            s=p[t-L]; pred=int(cnt[s].argmax())
            h+= cc[pred]/49.0; n+=1
        if t>=L: cnt[p[t-L],p[t]]+=1
    return h/n if n else 0.0
def mat(NUM):
    r=(NUM-1)//7; c=(NUM-1)%7; N=len(NUM)
    freq=np.zeros((7,7))
    for x in NUM: freq[(x-1)//7,(x-1)%7]+=1
    hits={}
    for dr in range(-6,7):
        for dc in range(-6,7):
            if dr==0 and dc==0: continue
            ok=0
            for t in range(1,N):
                nr=(r[t-1]+dr)%7; nc=(c[t-1]+dc)%7
                ok += (nr==r[t] and nc==c[t])
            hits[(dr,dc)]=ok/(N-1)
    return freq.tolist(),hits
out={}
for tag,m in (('mo','mo_hist.json'),('hk','hk_hist.json')):
    NUM=load(m); N=len(NUM)
    H=np.zeros((len(KS),len(LAGS))); B=np.zeros_like(H)
    for i,k in enumerate(KS):
        for j,L in enumerate(LAGS):
            H[i,j]=ring_rate(NUM,k,L); B[i,j]=ring_base(NUM,k,L)
    freq,hits=mat(NUM)
    hits[(0,0)]=float(np.mean(NUM[1:]==NUM[:-1]))
    grid=np.array([[hits[(dr,dc)] for dc in range(-6,7)] for dr in range(-6,7)])
    # 置换：全偏移集最优的噪音
    rng=np.random.default_rng(77); rep=300; rs=[]
    for _ in range(rep):
        P=NUM[rng.permutation(N)]
        r=(P-1)//7; c=(P-1)%7; best=0
        for dr in range(-6,7):
            for dc in range(-6,7):
                nr=(r[:-1]+dr)%7; nc=(c[:-1]+dc)%7
                ok=int(((nr==r[1:])&(nc==c[1:])).sum())/(N-1)
                if ok>best: best=ok
        rs.append(best)
    rs=np.array(rs)
    top=float(grid.max())
    out[tag]=dict(N=N,
        ring=dict(ks=KS,lags=LAGS,hits=H.tolist(),base=B.tolist()),
        freq=freq,grid=grid.tolist(),
        off=dict(best=top,p=float((rs>=top).mean()),med=float(np.median(rs)),
                 p95=float(np.percentile(rs,95)),mx=float(rs.max())),
        repeat=float(np.mean(NUM[1:]==NUM[:-1])))
    print('== %s  环位命中均值 %.2f%% 基线均值 %.2f%%  矩阵最优偏移 %.2f%%(p=%.3f)  上期号码重复 %.2f%%'
          %(tag,100*H.mean(),100*B.mean(),100*top,out[tag]['off']['p'],100*out[tag]['repeat']))
json.dump(out,open('ringmat.json','w'),ensure_ascii=False)
