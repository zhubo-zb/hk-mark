import json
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
    return {
      'tt':f['t1']*f['t1'],
      'tpt':f['t1']*f['t2'],
      'mx_t':f['mx']*f['t1'],
      'mn_t':f['mn']*f['t1'],
      'mn':f['mn'],
      'mx':f['mx'],
      'mn_mx':f['mn']*f['mx'],
      'all':f['t1']*f['mn']*f['mx'],
    }

def pool38(histslice):
    c={}
    for x in histslice:
        c[x['sp']]=c.get(x['sp'],0)+1
    return set(sorted(range(1,50), key=lambda n:(-c.get(n,0),n))[:38])

START=800
recs=[]
for i in range(START,N):
    f=factors(i); p=prods(i)
    pool=pool38(ao[:i])
    sp=ao[i]['sp']
    pm={k:r49(v) for k,v in p.items()}
    recs.append(dict(i=i,pool=pool,pm=pm,sp=sp,f=f))
print("期数",len(recs))

def score(name, sel_fn):
    n_avg=0; hit=0; net=0
    for r in recs:
        s=sel_fn(r)
        n=len(s)
        n_avg+=n
        if r['sp'] in s: hit+=1; net+=47-n
        else: net-=n
    tot=len(recs)
    print(f"{name:<34}{n_avg/tot:>7.2f}{100*hit/tot:>8.2f}{100*n_avg/tot/47*100:>8.2f}{net/tot:>+8.2f}{net:>+8d}")

print(f"\n{'方案':<34}{'均码':>7}{'命中%':>8}{'保本%':>8}{'每期':>8}{'净':>8}")
score("38池 全押（基线）", lambda r:r['pool'])

allpm=lambda r: set(r['pm'].values())
score("38池 − 全部8个乘积码", lambda r: r['pool']-allpm(r))
score("38池 − 乘积码同尾", lambda r: {x for x in r['pool'] if x%10 not in {v%10 for v in allpm(r)}})
score("38池 − 乘积码同头", lambda r: {x for x in r['pool'] if (x//10) not in {(v//10)%5 for v in allpm(r)}})
score("38池 − 乘积码±1邻码", lambda r: {x for x in r['pool'] if all(abs(x-v)>1 for v in allpm(r))})
score("38池 − 乘积码±2邻码", lambda r: {x for x in r['pool'] if all(abs(x-v)>2 for v in allpm(r))})

# 只保留乘积码所在尾
score("38池 ∩ 乘积码同尾", lambda r: {x for x in r['pool'] if x%10 in {v%10 for v in allpm(r)}})
score("38池 ∩ 乘积码同头", lambda r: {x for x in r['pool'] if (x//10) in {(v//10) for v in allpm(r)}})

# 乘积码命中热度排序：与乘积码距离近的优先，取前K
def topk(k):
    def f(r):
        aps=allpm(r)
        lst=sorted(r['pool'], key=lambda x:(min(abs(x-v) for v in aps), x))
        return set(lst[:k])
    return f
for k in (13,20,25,30):
    score(f"38池 按近乘积码取前{k}", topk(k))
