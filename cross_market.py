# -*- coding: utf-8 -*-
"""跨盘验证：把澳彩上学的规则原样搬到台彩/港彩（同期、同日、独立开奖）
如果只是拟合澳彩，别盘应该掉回 74.7% 的随机基线"""
import json,collections
import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
CMc=[codes_map(l) for l in lys]
def zod_of(n,ly):
    for zn in ORDER:
        if n in CMc[ly-2020][zn]: pass
    return None
# 2026 码表 -> 肖
cm26=codes_map(2026)
num2z={}
for zn in ORDER:
    for c in cm26[zn]: num2z[c]=zn
# 澳彩 9 肖（冷50+LR 名次和）逐期
Pr=np.load('pr_cache.npz')['Pr']; POK=np.load('pr_cache.npz')['ok']
Z=np.array([ORDER.index(z) for z in zods]); NUM=np.array(nums)
def hot(w,t):
    s=np.zeros(12)
    for z in Z[max(0,t-w):t]: s[z]+=1
    return s
def pick(t):
    r1=np.argsort(hot(50,t)); r2=np.argsort(-Pr[t])
    k1={int(z):i for i,z in enumerate(r1)}; k2={int(z):i for i,z in enumerate(r2)}
    return [ORDER[i] for i in sorted(range(12),key=lambda z:k1[z]+k2[z])[:9]]
mo={}
for t in range(N:=len(rows)):
    d=rows[t][0][:10]
    if POK[t]: mo[d]=pick(t)
others=json.load(open('other_markets.json'))
def test(mkt,name):
    hits=0;n=0;codes=0
    for r in others[mkt]:
        d=r['d']
        if d not in mo: continue
        sp=int(r['codes'].split(',')[-1]); z=num2z.get(sp)
        n+=1
        if z in mo[d]: hits+=1
    print('%s 同期 %d 期  同一组 9 肖命中 %.2f%%  (随机基线 74.7%%)'%(name,n,100*hits/n if n else 0))
    return dict(n=n,hits=hits,rate=hits/n if n else 0)
out=dict(tw=test('tw','台彩'),hk=test('hk','港彩'))
# 澳彩自己的 2026 同期基线
h2=n2=0
for r in others['mo2026']:
    d=r['d']
    if d not in mo: continue
    sp=int(r['codes'].split(',')[-1]); 
    n2+=1
    if num2z.get(sp) in mo[d]: h2+=1
print('澳彩(自算)同期 %d 期 命中 %.2f%%'%(n2,100*h2/n2 if n2 else 0))
out['mo']=dict(n=n2,hits=h2,rate=h2/n2)
json.dump(out,open('cross_market.json','w'),ensure_ascii=False)
