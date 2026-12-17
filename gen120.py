import json, math
from collections import Counter, defaultdict
src=open('daily_pick.py').read().split('# ---------- 全量回测')[0]
src=src.replace("ao,na=upd('ao_draws.json','2'); hk,nh=upd('hk_draws.json','1')",
                "ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))")
ns={}; exec(src,ns)
ao=ns['ao']
rows=ns['rows']; N=len(rows)
A=[r['a'] for r in rows]
def z(k,p,n):
    e=n*p; sd=math.sqrt(n*p*(1-p))
    return (k-e)/sd if sd else 0
print('== 1) 环形位移 (a-prev) mod 49，共 49 桶 ==')
d=Counter((A[i]-A[i-1])%49 for i in range(1,N))
n=sum(d.values()); print('样本',n,'每桶期望%.1f 标准差%.2f'%(n/49,math.sqrt(n/49)))
top=d.most_common(6); bot=sorted(d.items(),key=lambda x:x[1])[:6]
print('  最热位移:',[(k,v,round(z(v,1/49,n),2)) for k,v in top])
print('  最冷位移:',[(k,v,round(z(v,1/49,n),2)) for k,v in bot])
mx=max(abs(z(v,1/49,n)) for v in d.values())
print('  最大单桶 |σ| =',round(mx,2),'（49 桶多重比较阈值约 2.8）')
print('== 2) 环距 min(d,49-d)，25 桶 ==')
r=Counter(min((A[i]-A[i-1])%49,(A[i-1]-A[i])%49) for i in range(1,N))
n=sum(r.values())
print('  0距 %d次(%.2f%%/期望2.04) 1距 %d次(%.2f%%/期望4.08) 2距 %d次(%.2f%%/期望4.08)'%(
 r[0],100*r[0]/n,r[1],100*r[1]/n,r[2],100*r[2]/n))
mx=max(abs(z(v,(1/49 if k==0 else 2/49),n)) for k,v in r.items())
print('  最大 |σ| =',round(mx,2))
print('== 3) 环上 ±1/±2/±3 邻域覆盖（押上期号码附近）==')
for rad in (1,2,3,5):
    hit=sum(1 for i in range(1,N) if min((A[i]-A[i-1])%49,(A[i-1]-A[i])%49)<=rad)
    wid=2*rad+1
    print('  ±%d 覆盖%d码 命中%.2f%% 期望%.2f%% σ=%+.2f'%(rad,wid,100*hit/n,100*wid/49,z(hit,wid/49,n)))
print('== 4) 7×7 矩阵（行=n//7, 列=n%7）==')
def rc(x): return (x-1)//7,(x-1)%7
same_r=same_c=same_d=0
for i in range(1,N):
    r1,c1=rc(A[i-1]); r2,c2=rc(A[i])
    same_r+= r1==r2; same_c+= c1==c2; same_d+= abs(r2-r1)==abs(c2-c1) and r1!=r2
n2=N-1
print('  同行 %.2f%% (期望14.29) σ=%+.2f'%(100*same_r/n2,z(same_r,1/7,n2)))
print('  同列 %.2f%% (期望14.29) σ=%+.2f'%(100*same_c/n2,z(same_c,1/7,n2)))
print('  异行对角 %.2f%% (期望%.2f) σ=%+.2f'%(100*same_d/n2,100*12/49,z(same_d,12/49,n2)))
print('  抽查:',[(A[i-1],A[i],rc(A[i-1]),rc(A[i])) for i in range(1,8)])
print('== 5) 7×7 行列位移分布 ==')
dr=Counter(((A[i]-1)//7-(A[i-1]-1)//7)%7 for i in range(1,N))
dc=Counter(((A[i]-1)%7-(A[i-1]-1)%7)%7 for i in range(1,N))
print('  行位移:',sorted(dr.items()))
print('  列位移:',sorted(dc.items()))
print('  行位移最大σ=%+.2f 列位移最大σ=%+.2f'%(max(abs(z(v,1/7,n2)) for v in dr.values()),max(abs(z(v,1/7,n2)) for v in dc.values())))
print('== 6) 10 段环位移 ==')
SEG=ns['SEG']
def segof(c):
    for i,(a,b) in enumerate(SEG):
        if a<=c<=b: return i
    return 9
ss=[segof(x) for x in A]
sd=Counter((ss[i]-ss[i-1])%10 for i in range(1,N))
print(' ',sorted(sd.items()))
print('  最大σ=%+.2f'%max(abs(z(v,1/10,n2)) for v in sd.values()))
print('== 7) 平码质心（6 平码的 7×7 行列均值）到下期特码的距离 ==')
cents=[]
for k in range(N):
    ns_=ao[k]['nums']
    rr=sum((x-1)//7 for x in ns_)/6; cc=sum((x-1)%7 for x in ns_)/6
    cents.append((rr,cc))
dd=Counter()
for i in range(1,N):
    r2,c2=rc(A[i])
    dist=abs(cents[i-1][0]-r2)+abs(cents[i-1][1]-c2)
    dd[int(dist//1)]+=1
print(' ',sorted(dd.items())[:8])
