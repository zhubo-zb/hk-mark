import json
from bisect import bisect_left
from collections import Counter
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]; rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]['sp']
    for j in range(lo,hi):
        r=ao[j]; rows.append(dict(gwb=(h%10)>=5,ghb=(h//10)>=3,ah=r['sp']//10))
N=len(rows); cut=int(N*.6); tr=rows[:cut]; va=rows[cut:]
print('四格 训练选 top2 → 验证实测（20-21码 保本约42.6%）')
for a in (0,1):
    for b in (0,1):
        rt=[r for r in tr if int(r['gwb'])==a and int(r['ghb'])==b]
        vt=[r for r in va if int(r['gwb'])==a and int(r['ghb'])==b]
        c=Counter(r['ah'] for r in rt); pick=sorted(range(5),key=lambda h:-c.get(h,0))[:2]
        k=sum(9 if h==0 else 10 for h in pick)
        h1=100.0*sum(1 for r in rt if r['ah'] in pick)/len(rt)
        h2=100.0*sum(1 for r in vt if r['ah'] in pick)/len(vt) if vt else 0
        print('  港%s尾·港%s头 买%d头+%d头(%d码)  训练%.1f%%  验证%.1f%%  (n=%d/%d)  %s'%(
            '小' if a==0 else '大','小' if b==0 else '大',pick[0],pick[1],k,h1,h2,len(rt),len(vt),
            '✔' if h2>k/47*100 else '✘'))
