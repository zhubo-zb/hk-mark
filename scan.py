import json, math, bisect
from collections import Counter, defaultdict
ao=json.load(open('ao_draws.json')); ao.sort(key=lambda x:(x['date'],int(x['period'])))
hk=json.load(open('hk_draws.json')); hk.sort(key=lambda x:(x['date'],int(x['period'])))
hdates=[x['date'] for x in hk]
Z26=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
def zoff(y): return ((2026-y)%12+12)%12
def zodiac(n,y): return Z26[(n-1+zoff(y))%12]
def road_z(z,y):
    mn=min(n for n in range(1,50) if zodiac(n,y)==z); t=mn%10
    return '147' if t in (1,4,7) else ('258' if t in (2,5,8) else '0369')
def rx(n,y): return road_z(zodiac(n,y),y)
def rt(n):
    t=n%10
    return '147' if t in (1,4,7) else ('258' if t in (2,5,8) else '0369')
def hd(n): return 0 if n<10 else n//10
N=len(ao)
ALL=list(range(1,50))
def hkopts():
    i=bisect.bisect_left(hdates,ao[i]['date'])-1
def STR(i,k):
    r=ao[i]; p=ao[i-1]
    out={}
    # 1 热号
    h=Counter()
    for j in range(max(1,i-5),i): h[ao[j]['sp']]+=1
    out['hot5']=[x for x,_ in h.most_common(k)]
    # 2 冷号（遗漏最长）
    last={}
    for j in range(i-1,-1,-1):
        s=ao[j]['sp']
        if s not in last: last[s]=j
    miss={s:(i-last.get(s,i)) for s in ALL}
    out['cold']=sorted(ALL,key=lambda s:-miss[s])[:k]
    # 3 上期头
    out['head_same']=[x for x in ALL if hd(x)==hd(p['sp'])][:k]
    # 4 上期头 + 0/4头
    out['head04']=[x for x in ALL if hd(x) in (0,4)][:k]
    # 5 上期特码邻域
    nb=[]
    for d in (1,2,3,4,5):
        for x in (p['sp']-d,p['sp']+d):
            if 1<=x<=49: nb.append(x)
    out['neigh']=nb[:k]
    # 6 上期尾链
    tl=p['sp']%10
    out['tail_up']=[x for x in ALL if (x%10) in ((tl+1)%10,(tl+2)%10,(tl+3)%10,(tl+4)%10,tl)][:k]
    # 7 平码头 取反
    fh=set(hd(x) for x in p['nums'])
    out['flat_comp']=[x for x in ALL if hd(x) not in fh][:k]
    # 8 平码邻号
    fn=[]
    for x in p['nums']:
        for d in (-1,1):
            if 1<=x+d<=49: fn.append(x+d)
    out['flat_neigh']=fn[:k]
    # 9 港彩路（肖∪尾）
    ii=bisect.bisect_left(hdates,r['date'])-1
    if ii>=0:
        hs=hk[ii]['sp']; hy=int(hk[ii]['date'][:4])
        S=rx(hs,hy); T=rt(hs)
        out['hk_road']=[x for x in ALL if rx(x,int(r['date'][:4]))==S or rt(x)==T][:k]
        O=S
        # 10 港彩路取反（另一路）
        oth={'147':'258','258':'0369','0369':'147'}[S]
        out['hk_anti']=[x for x in ALL if rx(x,int(r['date'][:4]))==oth][:k]
    # 11 期号尾
    pt=int(r['period'])%10
    out['period_tail']=[x for x in ALL if x%10==pt][:k]
    # 12 上期特码±(平码和值)
    ssum=sum(p['nums'])%10
    out['sum_tail']=[x for x in ALL if x%10==ssum][:k]
    # 13 平码全部尾
    ft=set(x%10 for x in p['nums'])
    out['flat_tail']=[x for x in ALL if x%10 in ft][:k]
    return out
def ev(fn,k,lo,hi):
    h=0;n=0
    for i in range(max(1,lo),hi):
        c=fn(i,k)
        if not c: continue
        n+=1
        if ao[i]['sp'] in c: h+=1
    return n,h
for k in (10,12):
    print('=== k=%d  随机基线 %.2f%% ==='%(k,k/49*100))
    keys=None
    n1,h1=ev(STR,k,1,N//2); n2,h2=ev(STR,k,N//2,N)
    d1={};
    # 全样本与前后半段
    keys=list(STR(1,k).keys())
    for key in keys:
        f=lambda i,k,key=key: STR(i,k).get(key) or []
        n,h=ev(f,k,1,N)
        p=h*100.0/n if n else 0
        nn,hh=ev(f,k,N//2,N)
        pv=hh*100.0/nn if nn else 0
        base=k/49.0
        sd=math.sqrt(base*(1-base)/n) if n else 1
        z=(h*1.0/n-base)/sd if n else 0
        print('  %-12s 全样本 %5.1f码 命中%6.2f%% 超额%+5.2fpt z=%+5.2f | 后半 %6.2f%%'%(key,k,p,(p/100-base)*100,z,pv))
    print()
