import json
from bisect import bisect_left
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]; rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]['sp']
    for j in range(lo,hi):
        r=ao[j]; rows.append(dict(d=r['date'],gw=h%10,gh=h//10,ah=r['sp']//10))
N=len(rows); cut=int(N*.6); tr=rows[:cut]; va=rows[cut:]
def rate(rr,w,head):
    s=[r for r in rr if r['gw']==w]
    return len(s),100.0*sum(1 for r in s if r['ah']==head)/len(s) if s else 0
print('亮点格训练/验证拆分（基线=该头随机 20.4%）')
for w,hd in [(9,1),(7,2),(5,2),(6,3),(1,4),(0,4),(4,4)]:
    a=rate(tr,w,hd); b=rate(va,w,hd)
    print(' %d尾→%d头  训练 n=%d %.1f%%   验证 n=%d %.1f%%   %s'%(w,hd,a[0],a[1],b[0],b[1],'✔两段都高' if a[1]>21.5 and b[1]>21.5 else '✘不稳'))
