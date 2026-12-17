# -*- coding: utf-8 -*-
"""在 41 信号之外，加入"日历位置"信号：期号模、月份、星期、旬
   这些信号与冷热/遗漏/转移都正交——同一位置反复出现的肖偏好"""
import json,numpy as np
import hksl as H
def catdraw(mkt):
    d=json.load(open(mkt))['draws']
    return d
def buildS_cal(zseq,cseq,N,Z2C,seqs,months,wkds):
    S,L=H.buildS(zseq,cseq,N,Z2C)
    one=np.eye(12)
    def addcat(cat,lab):
        C=int(cat.max())+1; cnt=np.zeros((N,12)); tot=np.zeros(N)
        acc=np.zeros((C,12)); T=np.zeros(C)
        for t in range(N):
            cnt[t]=acc[cat[t]]; tot[t]=T[cat[t]]
            acc[cat[t],zseq[t]]+=1; T[cat[t]]+=1
        s=cnt/(tot[:,None]+1.0)
        nonlocal_S.append(s); LBL_extra.append(lab)
    nonlocal_S=[]; LBL_extra=[]
    for m in (2,3,4,5,6,7):
        addcat(seqs%m,'期号%%%d'%m)
    addcat((months-1)%12,'月份')
    addcat(wkds%7,'星期')
    addcat(np.minimum((seqs-1)//10,2),'旬')
    return np.concatenate([S,np.stack(nonlocal_S,axis=2)],axis=2), L+['%s'%x for x in LBL_extra]
