import json,re
ao=json.load(open('ao_draws.json'))
N=len(ao)
def r49(x):
    if x<=0: x=-x
    return (x-1)%49+1
def factors(i):
    p=ao[i-1]; q=ao[i-2]; nums=p['nums']; sp=p['sp']
    return dict(t1=sp,t2=q['sp'],mn=min(nums),mx=max(nums))
def prods(i):
    f=factors(i)
    return {'特×特':f['t1']*f['t1'],'末特×前特':f['t1']*f['t2'],'最大平×特':f['mx']*f['t1'],
            '最小平×特':f['mn']*f['t1'],'最小平':f['mn'],'最大平':f['mx'],
            '最小平×最大平':f['mn']*f['mx'],'特×最小平×最大平':f['t1']*f['mn']*f['mx'],
            '末位×特':(f['t1']%10)*f['t1'],'最大码×特':max(max(ao[i-1]['nums']),f['t1'])*f['t1']}

# 8码并集命中
h=0; n=[]
for i in range(2,N):
    s=set(r49(v) for v in list(prods(i).values())[:8])
    n.append(len(s))
    if ao[i]['sp'] in s: h+=1
tot=N-2
print(f"8码并集：均{sum(n)/tot:.2f}码，命中 {h}/{tot} = {100*h/tot:.2f}%，保本 {100*sum(n)/tot/47:.2f}%，每期 {(47*h-sum(n))/tot:+.2f}")
# 10码并集
h2=0; n2=[]
for i in range(2,N):
    s=set(r49(v) for v in prods(i).values())
    n2.append(len(s))
    if ao[i]['sp'] in s: h2+=1
print(f"10项并集：均{sum(n2)/tot:.2f}码，命中 {100*h2/tot:.2f}%，每期 {(47*h2-sum(n2))/tot:+.2f}")

# 349 期方案
def pool38(hist):
    c={}
    for x in hist: c[x['sp']]=c.get(x['sp'],0)+1
    return set(sorted(range(1,50), key=lambda n:(-c.get(n,0),n))[:38])
pl=pool38(ao)
f=factors(N)  # i=N -> 上期=ao[N-1]=348期
print("\n348期 平码",ao[N-1]['nums'],"特",ao[N-1]['sp'])
print("乘积码(模49):",sorted(r49(v) for v in prods(N).values()))
s30={x for x in pl if x%10 not in (3,9)}
s26=s30-set(r49(v) for v in prods(N).values())
print(f"\n38池({len(pl)}):",' '.join(f'{x:02d}' for x in sorted(pl)))
print(f"\n30码({len(s30)}):",' '.join(f'{x:02d}' for x in sorted(s30)))
print(f"\n26码({len(s26)}):",' '.join(f'{x:02d}' for x in sorted(s26)))
