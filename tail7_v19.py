# -*- coding: utf-8 -*-
"""7尾 v19：新增更集中的尾池（24池 KQT=8/9/10、28池 KQT=8）单池与叠乘评估（并列分摊口径）"""
import json
M38=json.load(open('m38_auto.json',encoding='utf-8')); H=M38['hist']; n=len(H)
sp=[int(H[i][2])%10 for i in range(n)]
def cn(s):
    c=[0]*10
    for v in str(s).split(): c[int(v)%10]+=1
    return c
def load(f): return [cn(json.load(open(f,encoding='utf-8'))['hist'][i][3]) for i in range(n)]
C38=[cn(H[i][3]) for i in range(n)]
C24_7=load('m24_tail.json'); C28_7=load('m28_tail.json')
C24_8=load('m24_t8.json'); C24_9=load('m24_t9.json'); C24_10=load('m24_t10.json')
C28_8=load('m28_t8.json')
K=7
def share(score,i):
    s=score(i); v=sorted(s,reverse=True); th=v[K-1]
    if s[sp[i]]>th: return 1.0
    if s[sp[i]]<th: return 0.0
    above=sum(1 for x in s if x>th); eq=sum(1 for x in s if x==th)
    return (K-above)/float(eq)
BLO=[(300+round(k*(n-300)/6), 300+round((k+1)*(n-300)/6)) for k in range(6)]
def ev(score,a0=300,a1=n): return sum(share(score,i) for i in range(a0,a1))*100.0/(a1-a0)
def rep(name,score):
    bl=min(ev(score,x,y) for x,y in BLO)
    print('%-34s 全 %6.2f 最差 %6.2f 留出 %6.2f'%(name,ev(score),bl,ev(score,1500,n)))
for nm,C in (('24池KQT7',C24_7),('24池KQT8',C24_8),('24池KQT9',C24_9),('24池KQT10',C24_10),('28池KQT7',C28_7),('28池KQT8',C28_8),('38池',C38)):
    rep('单池 '+nm, lambda i,C=C:[C[i][t] for t in range(10)])
base=lambda i: [300*C24_7[i][t]+150*C28_7[i][t]+30*C38[i][t] for t in range(10)]
rep('生产 24T7/28T7/38', base)
rep('+24池KQT8 等权', lambda i:[300*C24_7[i][t]+150*C28_7[i][t]+30*C38[i][t]+150*C24_8[i][t] for t in range(10)])
rep('+24池KQT9 等权', lambda i:[300*C24_7[i][t]+150*C28_7[i][t]+30*C38[i][t]+150*C24_9[i][t] for t in range(10)])
rep('+24池KQT10 等权', lambda i:[300*C24_7[i][t]+150*C28_7[i][t]+30*C38[i][t]+150*C24_10[i][t] for t in range(10)])
rep('+28池KQT8 等权', lambda i:[300*C24_7[i][t]+150*C28_7[i][t]+30*C38[i][t]+150*C28_8[i][t] for t in range(10)])
rep('四池 24T7*300+24T8*150+28T7*150+38*30', lambda i:[300*C24_7[i][t]+150*C24_8[i][t]+150*C28_7[i][t]+30*C38[i][t] for t in range(10)])
rep('五池 24T7*300+24T9*150+28T7*150+28T8*150+38*30', lambda i:[300*C24_7[i][t]+150*C24_9[i][t]+150*C28_7[i][t]+150*C28_8[i][t]+30*C38[i][t] for t in range(10)])
