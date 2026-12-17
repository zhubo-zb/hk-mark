import json,math,re
from collections import Counter
ao=json.load(open('ao_draws.json'));N=len(ao)
BO={}
for n in [1,2,7,8,12,13,18,19,23,24,29,30,34,35,40,45,46]: BO[n]='红'
for n in [3,4,9,10,14,15,20,25,26,31,36,37,41,42,47,48]: BO[n]='蓝'
for n in [5,6,11,16,17,21,22,27,28,32,33,38,39,43,44,49]: BO[n]='绿'
W=['红','蓝','绿'];sp=[x['sp'] for x in ao];bw=[BO[x] for x in sp]
print("=== 波×尾 正确检验（基线=该格码数/49，不是均匀）===")
cell=Counter()
for n in range(1,50): cell[(BO[n],n%10)]+=1
obs=Counter((BO[x],x%10) for x in sp)
res=[]
for w in W:
    for t in range(10):
        k=cell[(w,t)]
        if k==0: 
            if obs[(w,t)]: res.append((99,f"{w}+尾{t}",obs[(w,t)],k))
            continue
        e=N*k/49
        z=(obs[(w,t)]-e)/math.sqrt(e*(1-k/49))
        res.append((abs(z),f"{w}+尾{t}",obs[(w,t)],k,z))
res.sort(reverse=True)
print(f"  {'格':<10}{'码数':>4}{'实际':>6}{'期望':>8}{'每码率%':>9}{'理论%':>7}{'z':>7}")
for r in res[:10]:
    if len(r)==4: print(f"  {r[1]:<10}{r[3]:>4}{r[2]:>6}   (该格无码)"); continue
    _,name,o,k,z=r
    print(f"  {name:<10}{k:>4}{o:>6}{N*k/49:>8.1f}{100*o/N/k:>9.2f}{100*k/49:>7.2f}{z:>+7.2f}")
print("\n  注：30格扫，临界 z≈2.9（Bonferroni）")
# 38池
def pool38(hist,k=38):
    c=Counter(x['sp'] for x in hist)
    return set(sorted(range(1,50),key=lambda n:(-c.get(n,0),n))[:k])
def BW(w): return {n for n in range(1,50) if BO[n]==w}
raw=open('mat_tail2.txt').read()
K={m.group(1):{int(m.group(2)),int(m.group(3))} for m in re.finditer(r'第(\d{3})期\s*(\d)\s+(\d)',raw)}
def run(name,pf,idxs):
    t=h=net=0;cur=mx=0;sz=0
    for i in idxs:
        p=pf(i)
        if not p: continue
        n=len(p);hit=sp[i] in p
        sz+=n;net+=(47-n) if hit else -n;t+=1;h+=hit
        if hit: cur=0
        else: cur+=1;mx=max(mx,cur)
    print(f"{name:<38}{t:>5}{sz/t:>7.1f}{100*h/t:>8.2f}{100*(sz/t)/47:>8.2f}{net/t:>+8.2f}{net:>+7d}{mx:>5}")
ALL=list(range(800,N))
print(f"\n{'方案(全样本1663期)':<38}{'期数':>5}{'均码':>7}{'命中%':>8}{'保本%':>8}{'每期':>8}{'净':>7}{'连错':>5}")
run("38池 全押", lambda i:pool38(ao[:i]), ALL)
run("上期同波(16.3码)", lambda i:BW(bw[i-1]), ALL)
run("38池 ∩ 上期同波", lambda i:pool38(ao[:i])&BW(bw[i-1]), ALL)
run("38池 ∩ 上期反波(2波33码)", lambda i:pool38(ao[:i])&(set(range(1,50))-BW(bw[i-1])), ALL)
id26=[i for i in range(N) if ao[i]['date'].startswith('2026')]
print(f"\n{'方案(2026, 348期)':<38}{'期数':>5}{'均码':>7}{'命中%':>8}{'保本%':>8}{'每期':>8}{'净':>7}{'连错':>5}")
def p30(i):
    p=pool38(ao[:i])
    per=str(ao[i]['period'])
    k=K.get(per,{3,9})
    return {n for n in p if n%10 not in k}
run("30码(38∩杀2尾)", p30, id26)
run("30码 ∩ 上期同波", lambda i:p30(i)&BW(bw[i-1]), id26)
run("30码 ∩ 上期反波", lambda i:p30(i)&(set(range(1,50))-BW(bw[i-1])), id26)
run("上期同波(全2026)", lambda i:BW(bw[i-1]), id26)
