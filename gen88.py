import json
from bisect import bisect_left
from collections import Counter,defaultdict
exec(open('daily_pick.py').read().split("# ---------- 全量回测")[0])
RSLZ={'Z':3,'HK':2,'TX':2}
def parts(r,cd0):
    p=set(cd0); add={'Z':set(),'HK':set(),'TX':set()}
    keys={'Z':(zhi(r['pa'],r['d']) if r['pa'] else '-',r['pos']),'HK':r['hs'],'TX':(r['hs']//10,r['hs']%10)}
    for kind in ('Z','HK','TX'):
        for s in TOPS[kind].get(keys[kind],[])[:RSLZ[kind]]:
            seg=set(range(SEG[s][0],SEG[s][1]+1))
            if not (seg & p):
                p|=seg; add[kind]|=seg
    return sorted(p),add
stats=defaultdict(lambda:[0,0])   # kind -> [新增码数, 新增码命中次数]
resc=0;resc_hit=0;resc_hit0=0
base_hit_only=0
for r in rows:
    cd0=base13(r)
    cd,add=parts(r,cd0)
    if cd0!=cd:  # 有救援
        pass
# 用 streak 触发
strk=0;rows_resc=[]
for r in rows:
    cd0=base13(r); used=strk>=3
    if used:
        cd,add=parts(r,cd0)
        rows_resc.append((r,cd0,cd,add))
        resc+=1
        if r['a'] in cd: resc_hit+=1
        if r['a'] in cd0: resc_hit0+=1
        for k in ('Z','HK','TX'):
            if add[k]:
                stats[k][0]+=len(add[k])
                if r['a'] in add[k]: stats[k][1]+=1
    hit=r['a'] in cd
    strk=strk+1 if not hit else 0
print('救援期 %d 期：原13码中 %d (%.2f%%)，救援后中 %d (%.2f%%)，救援净增 %d 期'%(
    resc,resc_hit0,100*resc_hit0/resc,resc_hit,100*resc_hit/resc,resc_hit-resc_hit0))
print('各信号新增码增量：')
for k in ('Z','HK','TX'):
    n,h=stats[k]
    print('  %s 新增%4d码 中%3d 每码%.2f%%（保本2.13%%）'%(k,n,h,100.0*h/n if n else 0))
# 救援期里，开奖落在哪
segc=Counter(SGIDX(r['a']) for r,_,_,_ in rows_resc)
print('救援期开奖段分布：',{NM[k]:v for k,v in segc.most_common()})
