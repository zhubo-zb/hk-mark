# -*- coding: utf-8 -*-
"""7尾 v20：结构性关系扫描（平码/期号/日期 与 特尾 的数理关系）"""
import json
M38=json.load(open('m38_auto.json',encoding='utf-8')); H=M38['hist']; n=len(H)
sp=[int(H[i][2])%10 for i in range(n)]
yr=[int(H[i][0]) for i in range(n)]
per=[int(H[i][1]) for i in range(n)]
dr=json.load(open('ao_draws.json',encoding='utf-8'))
kv={}
for r in dr: kv[(int(r['date'][:4]), int(r['period']))]=(r['date'], r['nums'], int(r['sp']))
pm=[]; dt=[]
for i in range(n):
    v=kv.get((yr[i], per[i]))
    pm.append(v[1] if v else []); dt.append(v[0] if v else '')
print('平码可得 %d/%d'%(sum(1 for x in pm if len(x)==6),n))
def rate(f,name):
    c=n2=0
    for i in range(300,n):
        if len(pm[i])<6: continue
        n2+=1; c+= f(i)
    print('  %-40s %5.2f%% (n=%d)'%(name, c*100.0/n2 if n2 else 0, n2))
rate(lambda i: sp[i]==sum(pm[i])%10, '特尾==六平码数值和尾')
rate(lambda i: sp[i]==sum(pm[i][:3])%10, '特尾==前三平码和尾')
rate(lambda i: sp[i]==sum(pm[i][3:])%10, '特尾==后三平码和尾')
rate(lambda i: sp[i]==abs(pm[i][0]-pm[i][1])%10, '特尾==|pm1-pm2|尾')
rate(lambda i: sp[i]==(pm[i][0]*pm[i][1])%10, '特尾==pm1*p m2尾')
rate(lambda i: sp[i] in set(x%10 for x in pm[i]), '特尾∈六平码尾集')
rate(lambda i: sp[i]==max(pm[i])%10, '特尾==最大平码尾')
rate(lambda i: sp[i]==min(pm[i])%10, '特尾==最小平码尾')
rate(lambda i: sp[i]==per[i]%10, '特尾==期号尾')
rate(lambda i: sp[i]==sum(int(c) for c in str(per[i]))%10, '特尾==期号数字和尾')
rate(lambda i: sp[i]==sum(int(c) for c in dt[i].replace('-',''))%10, '特尾==日期数字和尾')
rate(lambda i: sp[i]==(per[i]*int(dt[i][-2:]))%10, '特尾==期号×日尾')
rate(lambda i: sp[i]==(sum(x%10 for x in pm[i]))%10, '特尾==平码尾之和（模10）')
# 平码差值尾
rate(lambda i: sp[i] in set(abs(a-b)%10 for a in pm[i] for b in pm[i][pm[i].index(a)+1:]), '特尾∈平码两两差尾集')
