# -*- coding: utf-8 -*-
"""自动规则搜索 + 置换检验（多重比较校正）
做法：把「人类想到的几个信号」扩成机器枚举的规则族（单信号/双信号/多窗口/正反方向），
先算全样本每个规则的命中率，再用 100+ 次「打乱开奖序列」的置换样本跑同样的全套搜索，
看纯噪音能刷到多高。实测最高 vs 噪音最高 = 这个搜索规模下多少是真信号。"""
import json, itertools, time
import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
N=len(rows); CMc=[codes_map(l) for l in lys]; ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
Z=np.array([ORDER.index(z) for z in zods]); NUM=np.array(nums); LYS=[int(x) for x in lys]
CL=np.array([(int(n)-1)%12 for n in nums])
INC=np.array([[1 if NUM[t] in set(CMc[t][ORDER[i]]) else 0 for i in range(12)] for t in range(N)],np.int8)
def buildS(zseq,cseq):
    """(N,12,K) 信号张量：生肖序列统计 + mod12 类统计"""
    K=[]
    zc=np.zeros((N+1,12)); cc=np.zeros((N+1,12))
    for t in range(N):
        zc[t+1]=zc[t]; zc[t+1,zseq[t]]+=1
        cc[t+1]=cc[t]; cc[t+1,cseq[t]]+=1
    WINS=[5,10,15,20,30,40,50,60,80,100,150,200,300]
    for w in WINS:
        s=zc-np.vstack([np.zeros((1,12)),zc[:-1]])  # placeholder
    # 生肖窗口计数
    for w in WINS:
        s=np.zeros((N,12))
        for t in range(N): s[t]=zc[t]-zc[max(0,t-w)]
        K.append(s)
    # 类窗口计数 -> 映射到当年生肖
    z2c=np.zeros((N,12),int)
    for t in range(N):
        for i in range(12): z2c[t,i]=(CMc[t][ORDER[i]][0]-1)%12
    for w in WINS:
        s=np.zeros((N,12))
        for t in range(N):
            cs=cc[t]-cc[max(0,t-w)]
            s[t]=cs[z2c[t]]
        K.append(s)
    # 遗漏 gap
    last=np.full(12,-1); g=np.zeros((N,12))
    for t in range(N):
        g[t]=np.where(last<0,150,np.minimum(t-1-last,150)); last[zseq[t]]=t
    K.append(g)
    # 类 gap
    lastc=np.full(12,-1); gc=np.zeros((N,12))
    for t in range(N):
        gc[t]=np.where(lastc<0,150,np.minimum(t-1-lastc,150)); lastc[cseq[t]]=t
    K.append(gc[range(N)][:, :]@np.eye(12))
    # 真实映射
    gc2=np.zeros((N,12))
    for t in range(N): gc2[t]=gc[t][z2c[t]]
    K.append(gc2)
    # 动量：近 w 与 更早 w 的差
    for w in (10,30,50,100):
        s=np.zeros((N,12))
        for t in range(N):
            a=zc[t]-zc[max(0,t-w)]; b=zc[max(0,t-w)]-zc[max(0,t-2*w)]
            s[t]=a-b
        K.append(s)
    # 上期/上上期是否出现
    s1=np.zeros((N,12)); s2=np.zeros((N,12))
    for t in range(1,N): s1[t,zseq[t-1]]=1
    for t in range(2,N): s2[t,zseq[t-2]]=1
    K.append(s1);K.append(s2)
    # 滚动转移概率 P(z|prev)
    TR=np.zeros((N,12))
    cnt=np.zeros((13,12))
    prv=-1
    for t in range(N):
        if prv>=0: cnt[prv,zseq[t]]+=1
        row=cnt[prv] if prv>=0 else np.zeros(12)
        TR[t]=row
        prv=zseq[t]
    K.append(TR)
    S=np.stack(K,axis=2)
    return np.nan_to_num(S)
K_NUM=None
t0=time.time()
S=buildS(Z,CL); K_NUM=S.shape[2]
print('信号数 K=',K_NUM,'构造 %.1fs'%(time.time()-t0))
# 规则族：单信号(正/负)、双信号相加(正负号组合)
W=[]
for k in range(K_NUM):
    for sg in (1,-1):
        w=np.zeros(K_NUM); w[k]=sg; W.append(w)
for k1 in range(K_NUM):
    for k2 in range(k1+1,K_NUM):
        for s1 in (1,-1):
            for s2 in (1,-1):
                w=np.zeros(K_NUM); w[k1]=s1; w[k2]=s2; W.append(w)
W=np.array(W)
print('规则数 R=',len(W))
# 归一化：按跨期标准差缩放每信号
sd=S.reshape(-1,K_NUM).std(0)+1e-9
Sn=S/sd
Wn=W/sd
def scan(S_,start=100):
    best=(0,'',None)
    sc=S_@W.T            # (N,12,R)
    for r in range(len(W)):
        s=sc[start:,:,r]
        idx=np.argpartition(-s,8,axis=1)[:,:9]
        h=INC[start:][np.arange(s.shape[0])[:,None],idx].any(1)
        rate=h.mean()
        if rate>best[0]: best=(rate,r,h.sum())
    return best
t0=time.time(); rate,r,hh=scan(Sn)
print('实测最高规则 #%d 命中 %.2f%% (中%d)  %.1fs'%(r,100*rate,hh,time.time()-t0))
REP=120
rs=[]
rng=np.random.default_rng(20261213)
for it in range(REP):
    perm=rng.permutation(N)
    Sp=buildS(Z[perm],CL[perm]); Sp=np.nan_to_num(Sp)
    sdp=Sp.reshape(-1,K_NUM).std(0)+1e-9
    b=scan(Sp/sdp)[0]
    rs.append(b)
    if it%20==0: print('  置换%d/%d 本轮最高 %.2f%%'%(it+1,REP,100*b),flush=True)
rs=np.array(rs)
print('置换最高分布：中位 %.2f%%  95分位 %.2f%%  99分位 %.2f%%  max %.2f%%'
      %(100*np.median(rs),100*np.percentile(rs,95),100*np.percentile(rs,99),100*rs.max()))
print('实测 %.2f%% 的置换 p 值 = %.3f'%(100*rate,(rs>=rate).mean()))
json.dump(dict(K=K_NUM,R=len(W),best_rule=int(r),best_rate=float(rate),
               perm=rs.tolist(),p=float((rs>=rate).mean()),rep=REP),open('exp_search.json','w'))
