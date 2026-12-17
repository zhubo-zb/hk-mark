import json
from bisect import bisect_left
from collections import Counter,defaultdict
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]; rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]['sp']
    for j in range(lo,hi):
        r=ao[j]; rows.append(dict(d=r['date'],h=h,gh=h//10,gw=h%10,a=r['sp'],ah=r['sp']//10,pos=min(j-lo+1,6),
                                  gwb=(h%10)>=5,ghb=(h//10)>=3,ahb=(r['sp']//10)>=3))
N=len(rows); cut=int(N*.6); tr=rows[:cut]; va=rows[cut:]
def c2(tab):  # 2x2 卡方
    a=tab[(0,0)];b=tab[(0,1)];c=tab[(1,0)];dd=tab[(1,1)]
    n=a+b+c+dd
    return n*((a*dd-b*c)**2)/((a+b)*(c+dd)*(a+c)*(b+dd)) if (a+b)*(c+dd)*(a+c)*(b+dd) else 0
T=defaultdict(int)
for r in rows: T[(int(r['gwb']),int(r['ahb']))]+=1
print('港尾大小 -> 澳头大小')
for g in (0,1):
    n=T[(g,0)]+T[(g,1)]; print('  港%s n=%d  澳小头%.1f%% 澳大头%.1f%%'%('小尾' if g==0 else '大尾',n,100.0*T[(g,0)]/n,100.0*T[(g,1)]/n))
print('  卡方 %.2f (df1, 5%%临界3.84)'%c2(T))
T3=defaultdict(int)
for r in rows: T3[(int(r['ghb']),int(r['ahb']))]+=1
print('港头大小 -> 澳头大小')
for g in (0,1):
    n=T3[(g,0)]+T3[(g,1)]; print('  港%s n=%d  澳小头%.1f%% 澳大头%.1f%%'%('小头' if g==0 else '大头',n,100.0*T3[(g,0)]/n,100.0*T3[(g,1)]/n))
print('  卡方 %.2f'%c2(T3))
# 四格
T4=defaultdict(Counter)
for r in rows: T4[(int(r['gwb']),int(r['ghb']))][r['ah']]+=1
print('\n港尾大小×港头大小 -> 澳头具体5类')
for k in sorted(T4):
    c=T4[k]; n=sum(c.values())
    print('  港%s尾·港%s头 n=%4d  '%('小' if k[0]==0 else '大','小' if k[1]==0 else '大',n)
          +' '.join('%d头%.1f'%(h,100.0*c.get(h,0)/n) for h in range(5))
          +'   大头合计%.1f%%'%(100.0*sum(c.get(h,0) for h in (3,4))/n))
# 四格 -> 澳头大小 卡方 df3
chi=0;df=0
for k in sorted(T4):
    c=T4[k]; n=sum(c.values()); e=n/2.0
    small=sum(c.get(h,0) for h in (0,1,2)); big=sum(c.get(h,0) for h in (3,4))
    chi+=((small-e)**2+((big-e)**2))/e; df+=1
print('四格->澳头大小 卡方 %.1f df %d (5%%临界7.81)'%(chi,df))
# 训练选 top2 头，验证
G={}
for k in sorted(T4):
    rt=[r for r in tr if int(r['gwb'])==k[0] and int(r['ghb'])==k[1]]
    c=Counter(r['ah'] for r in rt); G[k]=[h for h in sorted(range(5),key=lambda h:-c.get(h,0))[:2]]
def ev(rr,pk):
    n=len(rr); hit=0;cost=0
    for r in rr:
        hs=pk(r); cost+=sum(9 if h==0 else 10 for h in hs); hit+= 1 if r['ah'] in hs else 0
    return dict(n=n,hr=round(100.0*hit/n,2),k=round(cost/n,2),net=hit*47-cost,per=round((hit*47-cost)/n,2),be=round(100.0*cost/n/47,2))
def pk(r): return G[(int(r['gwb']),int(r['ghb']))]
print('\n四格top2 训练',ev(tr,pk));print('           验证',ev(va,pk));print('           全样本',ev(rows,pk))
for k in sorted(G): print('  港%s尾·港%s头 -> 买 %s'%('小' if k[0]==0 else '大','小' if k[1]==0 else '大','+'.join('%d头'%h for h in G[k])))
# 单维：港尾大小->澳头top2
W={}
for g in (0,1):
    c=Counter(r['ah'] for r in tr if int(r['gwb'])==g); W[g]=[h for h in sorted(range(5),key=lambda h:-c.get(h,0))[:2]]
def pk2(r): return W[int(r['gwb'])]
print('\n港尾大小top2 验证',ev(va,pk2),'全样本',ev(rows,pk2))
