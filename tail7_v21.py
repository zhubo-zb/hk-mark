# -*- coding: utf-8 -*-
"""7尾 v21：多尾池集成（24池 KQT 5-10、28池 KQT 5-8、38池），并列分摊口径 + 走查"""
import json, numpy as np
M38=json.load(open('m38_auto.json',encoding='utf-8')); H=M38['hist']; n=len(H)
sp=[int(H[i][2])%10 for i in range(n)]
def cn(s):
    c=[0]*10
    for v in str(s).split(): c[int(v)%10]+=1
    return c
def load(f): return [cn(json.load(open(f,encoding='utf-8'))['hist'][i][3]) for i in range(n)]
P={'24t5':load('m24_t5.json'),'24t6':load('m24_t6.json'),'24t7':load('m24_tail.json'),
   '24t8':load('m24_t8.json'),'24t9':load('m24_t9.json'),'24t10':load('m24_t10.json'),
   '28t5':load('m28_t5.json'),'28t6':load('m28_t6.json'),'28t7':load('m28_tail.json'),'28t8':load('m28_t8.json'),
   '38':[cn(H[i][3]) for i in range(n)]}
K=7
def score_combo(ws,i):
    s=[0.0]*10
    for name,w in ws.items():
        if w: 
            for t in range(10): s[t]+=w*P[name][i][t]
    return s
def share(score,a0=300,a1=n):
    tot=0.0
    for i in range(a0,a1):
        s=score(i); v=sorted(s,reverse=True); th=v[K-1]
        if s[sp[i]]>th: tot+=1
        elif s[sp[i]]==th:
            above=sum(1 for x in s if x>th); eq=sum(1 for x in s if x==th); tot+=(K-above)/float(eq)
    return tot*100.0/(a1-a0)
BLO=[(300+round(k*(n-300)/6), 300+round((k+1)*(n-300)/6)) for k in range(6)]
def rep(name,ws,show=True):
    f=lambda i:score_combo(ws,i)
    full=share(f); bl=min(share(f,x,y) for x,y in BLO); ho=share(f,1500,n)
    if show: print('%-40s 全 %6.2f 最差 %6.2f 留出 %6.2f'%(name,full,bl,ho))
    return full,bl,ho
prod={'24t7':300,'28t7':150,'38':30}
rep('生产 24t7*300/28t7*150/38*30', prod)
# 集成：24 各档等权 + 28 各档等权
for combo in (
  {'24t7':300,'24t8':100,'28t7':150,'28t8':50,'38':30},
  {'24t7':300,'24t8':100,'24t9':60,'28t7':150,'28t8':60,'38':30},
  {'24t5':150,'24t6':150,'24t7':150,'28t5':75,'28t6':75,'28t7':75,'38':30},
  {'24t7':300,'24t6':150,'28t7':150,'28t6':75,'38':30},
  {'24t7':300,'28t7':150,'24t6':150,'28t6':75,'24t8':75,'38':30},
  {'24t6':200,'24t7':200,'28t6':100,'28t7':100,'38':30},
):
    nm='+'.join('%s*%d'%(k,v) for k,v in combo.items())
    rep(nm, combo)
