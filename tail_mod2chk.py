# -*- coding: utf-8 -*-
import json
import tail_mod as T
base=T.flags(()); m2=T.flags((2,)); m25=T.flags((2,5))
yrs=[json.load(open('m38_auto.json',encoding='utf-8'))['hist'][i][0] for i in range(300,T.n)]
def by_year(F,tag):
    out={}
    for j,y in enumerate(yrs):
        out.setdefault(y,[0,0]); out[y][0]+=1; out[y][1]+=F[j]
    print(tag, {y:'%d/%d %.1f%%'%(v[1],v[0],v[1]*100.0/v[0]) for y,v in sorted(out.items())})
by_year(base,'base')
by_year(m2,'mod2')
by_year(m25,'mod2+5')
# 交替抽样：奇数位/偶数位
for tag,F in (('base',base),('mod2',m2),('mod2+5',m25)):
    a=sum(F[0::2])*100.0/len(F[0::2]); b=sum(F[1::2])*100.0/len(F[1::2])
    print(tag,'奇位%.2f 偶位%.2f'%(a,b))
