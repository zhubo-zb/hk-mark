import json, math
from collections import Counter, defaultdict
exec(open('gen228.py').read().split("if __name__")[0])

ao=json.load(open('ao_draws.json'))
nums={x['date']:x['nums'] for x in ao}
def seg_of(c):
    for i,(a,b) in enumerate(SEG):
        if a<=c<=b: return i

# 1) 上期 7 号(特+6平)所在段 → 本期特码是否落在这些段
prev=None; hit=0; exp=0; n=0; byk=defaultdict(lambda:[0,0,0])
for r in recs:
    if prev is not None:
        segs=set(seg_of(c) for c in [prev['a']]+nums.get(prev['d'],[]))
        ok = seg_of(r['a']) in segs
        hit+=ok; exp+=len(segs)/10; n+=1
        byk[len(segs)][0]+=ok; byk[len(segs)][1]+=1; byk[len(segs)][2]+=len(segs)
    prev=r
print('上期7号所在段延续: 实际 %.2f%% | 期望 %.2f%% | 差 %+.2f点 z=%+.2f (%d期)'%(
    100*hit/n,100*exp/n,100*(hit/n-exp/n),(hit/n-exp/n)/math.sqrt(exp/n*(1-exp/n)/n),n))
for k in sorted(byk):
    v=byk[k]
    if v[1]>50: print('   覆盖%d段(%d期): 实际%.1f%% 期望%.1f%%'%(k,v[1],100*v[0]/v[1],100*k/10))

# 2) 只上期特码所在段
hit2=0; exp2=0; n2=0
prev=None
for r in recs:
    if prev is not None:
        s=seg_of(prev['a']); ok=seg_of(r['a'])==s
        hit2+=ok; exp2+=0.1; n2+=1
    prev=r
print('上期特码同段: %.2f%% vs 10%% z=%+.2f'%(100*hit2/n2,(hit2/n2-0.1)/math.sqrt(0.1*0.9/n2)))

# 3) 段内位置分布
pc=Counter(); chi=0; tot=len(recs)
for r in recs:
    s=seg_of(r['a']); j=r['a']-SEG[s][0]+1; pc[j]+=1
for j in range(1,6):
    o=pc[j]; e=tot/5
    chi+=(o-e)**2/e
    print('  段内第%d位: %d期 %.2f%% (%+.2f点) z%+.1f'%(j,o,100*o/tot,100*o/tot-20,(o-e)/math.sqrt(tot*0.2*0.8)))
print('段内位置卡方 %.1f df=4 临界9.5'%chi)
