# -*- coding: utf-8 -*-
"""各盘自己内部跑冷50：看是「台彩本身没结构」还是「我们的规则只在澳彩有效」"""
import json
import numpy as np
exec(open('num_model.py').read().split('# ---------------- 切分')[0])
ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
cm=codes_map(2026)
num2z={}
for zn in ORDER:
    for c in cm[zn]: num2z[c]=zn
O=json.load(open('other_markets.json'))
def run(mkt,name):
    seq=[(r['d'],num2z[int(r['codes'].split(',')[-1])],int(r['codes'].split(',')[-1])) for r in O[mkt]]
    Z=[ORDER.index(x[1]) for x in seq]
    res={}
    for w in (10,30,50,80,150):
        hits=0;n=0;nc=0
        for t in range(40,len(seq)):
            h=np.zeros(12)
            for z in Z[max(0,t-w):t]: h[z]+=1
            sel=set(np.argsort(h)[:9])
            codes=[c for c in range(1,50) if num2z[c] in {ORDER[i] for i in sel}]
            nc+=len(codes); n+=1
            if seq[t][2] in codes: hits+=1
        res[w]=dict(rate=hits/n,nc=nc/n,n=n)
        print('%s w=%3d 冷9 中%.2f%% (%d/%d) 均%.1f码 保本%.2f%%'%(name,w,100*hits/n,hits,n,nc/n,100*(nc/n)/46))
    return res
out={}
out['tw']=run('tw','台彩')
out['hk']=run('hk','港彩')
out['mo']=run('mo2026','澳彩2026')
json.dump(out,open('cross2.json','w'),ensure_ascii=False)
