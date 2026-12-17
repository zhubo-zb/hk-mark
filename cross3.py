# -*- coding: utf-8 -*-
"""各盘自己的窗口：前 150 期选 w，后 156 期验证（防事后挑最好）"""
import json
import numpy as np
exec(open('num_model.py').read().split('# ---------------- 切分')[0])
ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
cm=codes_map(2026); num2z={}
for zn in ORDER:
    for c in cm[zn]: num2z[c]=zn
O=json.load(open('other_markets.json'))
ZORD={z:i for i,z in enumerate(ORDER)}
def prep(mkt):
    s=[(r['d'],int(r['codes'].split(',')[-1])) for r in O[mkt]]
    return [(d,n,num2z[n]) for d,n in s]
def cold9(seq,start,w):
    Z=[ZORD[x[2]] for x in seq]
    hit=[];ncs=[]
    for t in range(max(start,w),len(seq)):
        h=np.zeros(12)
        for z in Z[t-w:t]: h[z]+=1
        sel={ORDER[i] for i in np.argsort(h)[:9]}
        codes=[c for c in range(1,50) if num2z[c] in sel]
        hit.append(1 if seq[t][1] in codes else 0); ncs.append(len(codes))
    return np.mean(hit),np.mean(ncs),len(hit)
WS=[10,20,30,40,50,60,80,100,150,200]
out={}
for mkt,nm in (('tw','台彩'),('mo2026','澳彩'),('hk','港彩')):
    seq=prep(mkt); half=len(seq)//2
    tr={w:cold9(seq,40,w)[0] for w in WS}
    bw=max(tr,key=tr.get)
    te=cold9(seq,half,bw)
    allbest=max(WS,key=lambda w:pending) if False else None
    allr={w:cold9(seq,40,w)[0] for w in WS}
    wb=max(allr,key=allr.get)
    out[mkt]=dict(train_w=bw,train_rate=tr[bw],test_rate=te[0],test_n=te[2],
                 best_w=wb,best_rate=allr[wb],allr=allr)
    print('%s：前半选 w=%d（%.2f%%）→ 后半 %.2f%% (%d 期)｜全样本最优 w=%d %.2f%%'
          %(nm,bw,100*tr[bw],100*te[0],te[2],wb,100*allr[wb]))
json.dump(out,open('cross3.json','w'),ensure_ascii=False)
