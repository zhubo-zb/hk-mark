# -*- coding: utf-8 -*-
"""严格无泄漏的信号库 + 规则枚举（所有信号只用 t 期之前的数据）"""
import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
N=len(rows)
ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
CMc=[codes_map(l) for l in lys]
Z=np.array([ORDER.index(z) for z in zods]); NUM=np.array(nums)
CL=np.array([(int(n)-1)%12 for n in nums])
INC=np.array([[1 if NUM[t] in set(CMc[t][ORDER[i]]) else 0 for i in range(12)] for t in range(N)],np.int8)
Z2C=np.zeros((N,12),int)
for t in range(N):
    for i in range(12): Z2C[t,i]=(CMc[t][ORDER[i]][0]-1)%12
WINS=[5,10,15,20,30,40,50,60,80,100,150,200,300]
def buildS(zseq,cseq):
    K=[];L=[]
    idx=np.arange(N)
    zc=np.zeros((N+1,12)); cc=np.zeros((N+1,12))
    np.add.at(zc,(np.arange(1,N+1),zseq),1); zc=zc.cumsum(0) if False else np.cumsum(zc,axis=0)
    np.add.at(cc,(np.arange(1,N+1),cseq),1); cc=np.cumsum(cc,axis=0)
    for w in WINS:
        lo=np.clip(idx-w,0,None)
        K.append(zc[idx]-zc[lo]); L.append('肖w%d'%w)
    for w in WINS:
        lo=np.clip(idx-w,0,None)
        d=(cc[idx]-cc[lo])
        K.append(np.take_along_axis(d,Z2C,axis=1)); L.append('类w%d'%w)
    # 遗漏 gap（严格：t 之前最后一次出现）
    for seq,lab in ((zseq,'肖gap'),(cseq,'类gap')):
        pos=np.where(seq[:,None]==np.arange(12)[None,:],idx[:,None],-1)
        acc=np.maximum.accumulate(pos,axis=0)
        last=np.vstack([np.full((1,12),-1),acc[:-1]])
        g=np.full((N,12),150.0)
        gap=np.clip(idx[:,None]-1-last,0,150)
        gap=np.where(last<0,150,gap)
        if lab=='类gap':
            gap=np.take_along_axis(gap,Z2C,axis=1)
        K.append(gap);L.append(lab)
    for w in (10,30,50,100):
        lo=np.clip(idx-w,0,None); lo2=np.clip(idx-2*w,0,None)
        K.append((zc[idx]-zc[lo])-(zc[lo]-zc[lo2])); L.append('肖动量%d'%w)
    for w in (10,30,50):
        lo=np.clip(idx-w,0,None); lo2=np.clip(idx-2*w,0,None)
        d=((cc[idx]-cc[lo])-(cc[lo]-cc[lo2]))
        K.append(np.take_along_axis(d,Z2C,axis=1)); L.append('类动量%d'%w)
    one=np.eye(12)
    s1=np.zeros((N,12)); s2=np.zeros((N,12)); s3=np.zeros((N,12))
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
        ph[t]=np.where(lastseen<0,20.0,np.minimum(t-lastseen,20))
        lastseen[zseq[t]]=t
    K.append(ph); L.append('相位距离')
    return np.stack(K,axis=2),L
S,LBL=buildS(Z,CL)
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
W=mk_rules(S.shape[2])
def scan(S_,W_,start=100,topn=12):
    sd=S_.reshape(-1,S_.shape[2]).std(0)+1e-9
    Sn=S_/sd; Wn=W_/sd
    sc=Sn@Wn.T
    rates=np.zeros(len(W_))
    for r in range(len(W_)):
        s=sc[start:,:,r]; idx=np.argpartition(-s,8,axis=1)[:,:9]
        rates[r]=INC[start:][np.arange(s.shape[0])[:,None],idx].any(1).mean()
    return rates,np.argsort(-rates)[:topn]
def label(w):
    nz=np.nonzero(w)[0]
    return ' '.join(('+' if w[k]>0 else '−')+LBL[k] for k in nz)
if __name__=='__main__':
    rates,top=scan(S,W)
    print('K=%d R=%d'%(S.shape[2],len(W)))
    for r in top: print('#%d %s  %.2f%%'%(r,label(W[r]),100*rates[r]))
