import json, math
from collections import defaultdict
exec(open('gen228.py').read().split("if __name__")[0])

def seg_of(c):
    for i,(a,b) in enumerate(SEG):
        if a<=c<=b: return i

M=defaultdict(int); row=defaultdict(int); col=defaultdict(int); N=0
for r in recs:
    s1=seg_of(r['hs']); s2=seg_of(r['a'])
    M[(s1,s2)]+=1; row[s1]+=1; col[s2]+=1; N+=1
chi=0
for s1 in range(10):
    for s2 in range(10):
        e=row[s1]*col[s2]/N
        chi+=(M[(s1,s2)]-e)**2/e
print('港特段→澳特段 列联表 卡方=%.2f  df=81  (临界 5%%≈101.9)'%chi)
print('每行最大概率段:')
for s1 in range(10):
    best=max(range(10), key=lambda s2: M[(s1,s2)])
    p=100*M[(s1,best)]/row[s1]
    print('  港特段 %s(%d期): 最热澳特段 %s %.1f%%  均匀=10%%  倍数%.2f'%(NM[s1],row[s1],NM[best],p,p/10))

# 按 pos 分层
for p in range(1,7):
    sub=[r for r in recs if r['pos']==p]
    if len(sub)<100: continue
    MM=defaultdict(int); rr=defaultdict(int); cc=defaultdict(int); n=len(sub)
    for r in sub:
        s1=seg_of(r['hs']); s2=seg_of(r['a']); MM[(s1,s2)]+=1; rr[s1]+=1; cc[s2]+=1
    chi2=sum((MM[(a,b)]-rr[a]*cc[b]/n)**2/(rr[a]*cc[b]/n) for a in range(10) for b in range(10) if rr[a] and cc[b])
    print('  pos%d: 卡方 %.1f df≈81 (%d期)'%(p,chi2,n))

# 段级 lag1（上期澳特段→本期澳特段）
M2=defaultdict(int); r2=defaultdict(int); c2=defaultdict(int)
prev=None
for r in recs:
    if prev is not None:
        s1=seg_of(prev); s2=seg_of(r['a']); M2[(s1,s2)]+=1; r2[s1]+=1; c2[s2]+=1
    prev=r['a']
n2=sum(r2.values())
chi3=sum((M2[(a,b)]-r2[a]*c2[b]/n2)**2/(r2[a]*c2[b]/n2) for a in range(10) for b in range(10))
print('上期澳特段→本期澳特段 卡方=%.2f'%chi3)
