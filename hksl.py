# -*- coding: utf-8 -*-
"""港彩版信号库：同 41 信号、同 3362 规则，但码表/命中按港彩自己的开奖"""
import json,numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
def load(m):
    d=json.load(open(m))['draws']
    N=len(d)
    Z=np.array([ORDER.index(r['zodiac'][-1]) for r in d])
    NUM=np.array([int(r['special']) for r in d])
    lys=[int(r['date'][:4]) for r in d]
    CM=[codes_map(y) for y in lys]
    Z2C=np.zeros((N,12),int)
    for t in range(N):
        for i in range(12): Z2C[t,i]=(CM[t][ORDER[i]][0]-1)%12
    INC=np.array([[1 if Z[t]==i else 0 for i in range(12)] for t in range(N)],np.int8)
    CL=np.array([(int(n)-1)%12 for n in NUM])
    return Z,CL,Z2C,INC,N,lys
WINS=[5,10,15,20,30,40,50,60,80,100,150,200,300]
def buildS(zseq,cseq,N,Z2C):
    K=[];L=[];idx=np.arange(N)
    zc=np.zeros((N+1,12)); cc=np.zeros((N+1,12))
    np.add.at(zc,(np.arange(1,N+1),zseq),1); zc=np.cumsum(zc,0)
    np.add.at(cc,(np.arange(1,N+1),cseq),1); cc=np.cumsum(cc,0)
    for w in WINS:
        lo=np.clip(idx-w,0,None); K.append(zc[idx]-zc[lo]); L.append('肖w%d'%w)
    for w in WINS:
        lo=np.clip(idx-w,0,None); d=cc[idx]-cc[lo]
        K.append(np.take_along_axis(d,Z2C,axis=1)); L.append('类w%d'%w)
    for seq,lab in ((zseq,'肖gap'),(cseq,'类gap')):
        pos=np.where(seq[:,None]==np.arange(12)[None,:],idx[:,None],-1)
        acc=np.maximum.accumulate(pos,axis=0)
        last=np.vstack([np.full((1,12),-1),acc[:-1]])
        gap=np.clip(idx[:,None]-1-last,0,150); gap=np.where(last<0,150,gap)
        if lab=='类gap': gap=np.take_along_axis(gap,Z2C,axis=1)
        K.append(gap);L.append(lab)
    for w in (10,30,50,100):
        lo=np.clip(idx-w,0,None); lo2=np.clip(idx-2*w,0,None)
        K.append((zc[idx]-zc[lo])-(zc[lo]-zc[lo2])); L.append('肖动量%d'%w)
    for w in (10,30,50):
        lo=np.clip(idx-w,0,None); lo2=np.clip(idx-2*w,0,None)
        d=((cc[idx]-cc[lo])-(cc[lo]-cc[lo2]))
        K.append(np.take_along_axis(d,Z2C,axis=1)); L.append('类动量%d'%w)
    one=np.eye(12); s1=np.zeros((N,12)); s2=np.zeros((N,12)); s3=np.zeros((N,12))
    s1[1:]=one[zseq[:-1]]; s2[2:]=one[zseq[:-2]]; s3[3:]=one[zseq[:-3]]
    K+=[s1,s2,s3]; L+=['上期肖','上上期肖','上三期肖']
    TR=np.zeros((N,12)); cnt=np.zeros((13,12)); prv=-1
    for t in range(N):
        if prv>=0: TR[t]=cnt[prv].copy()
        if prv>=0: cnt[prv,zseq[t]]+=1
        prv=zseq[t]
    K.append(TR); L.append('转移count')
    TF=np.zeros((N,12)); c2=np.zeros((13,12)); prv=-1
    for t in range(N):
        if prv>=0:
            r=c2[prv]; TF[t]=r/(r.sum()+1.0)
        if prv>=0: c2[prv,zseq[t]]+=1
        prv=zseq[t]
    K.append(TF); L.append('转移率')
    lastseen=np.full(12,-1); ph=np.zeros((N,12))
    for t in range(N):
        ph[t]=np.where(lastseen<0,20.0,np.minimum(t-lastseen,20)); lastseen[zseq[t]]=t
    K.append(ph); L.append('相位距离')
    return np.stack(K,axis=2),L
def mk_rules(Kn):
    W=[]
    for k in range(Kn):
        for sg in (1,-1):
            w=np.zeros(Kn); w[k]=sg; W.append(w)
    for k1 in range(Kn):
        for k2 in range(k1+1,Kn):
            for s1 in (1,-1):
                for s2 in (1,-1):
                    w=np.zeros(Kn); w[k1]=s1; w[k2]=s2; W.append(w)
    return np.array(W)
def fast(S_,W_,INC,start):
    sd=S_.reshape(-1,S_.shape[2]).std(0)+1e-9
    Sn=S_/sd; Wn=W_/sd; R=len(W_); rates=np.zeros(R); B=400
    for a in range(0,R,B):
        b=min(a+B,R)
        sc=np.tensordot(Sn,Wn[a:b],axes=([2],[1]))
        Bm=sc[start:].transpose(0,2,1).reshape(-1,12)
        idx=np.argpartition(-Bm,8,axis=1)[:,:9]
        inc=np.repeat(INC[start:],b-a,axis=0)
        rates[a:b]=inc[np.arange(Bm.shape[0])[:,None],idx].any(1).reshape(-1,b-a).mean(0)
    return rates
