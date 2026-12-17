import json
from collections import defaultdict, deque
exec(open('gen228.py').read().split("if __name__")[0])

def seg_of(c):
    for i,(a,b) in enumerate(SEG):
        if a<=c<=b: return i

# 统计每 pos 每码命中次数
hit=defaultdict(lambda: defaultdict(int)); tot=defaultdict(int)
for r in recs:
    hit[r['pos']][r['a']]+=1; tot[r['pos']]+=1
def cr_shrunk(k):
    out={}
    for p in range(1,7):
        n=tot[p]
        segmean={}
        for s in range(10):
            cs=[c for c in range(SEG[s][0],SEG[s][1]+1)]
            segmean[s]=sum(hit[p].get(c,0) for c in cs)/len(cs)/n
        out[p]={}
        for c in range(1,50):
            s=seg_of(c); h=hit[p].get(c,0)
            out[p][c]=(h+k*segmean[s])/(n+k)
    return out

def run_with(CRT):
    hitc=net=0; cur_s=0; sz=0
    for r in recs:
        pool=sorted(b13(r))
        cd=sorted(sorted(pool,key=lambda c:-CRT[r['pos']][c])[:11]+
                  sorted([c for c in range(1,50) if c not in pool],key=lambda c:-CRT[r['pos']][c])[:2])
        if cur_s>=2: cd=rescue_v(r, pool, 3+cur_s)
        h=r['a'] in cd; net+=(47-len(cd)) if h else -len(cd); hitc+=h; sz+=len(cd)
        cur_s=0 if h else cur_s+1
    return '%.2f%% 均%.2f 净%+d 每期%+.2f'%(100*hitc/len(recs),sz/len(recs),net,net/len(recs))

print('原始CR    :', run_with(CR))
for k in (5,10,20,50,100,300):
    print('收缩k=%-3d :'%k, run_with(cr_shrunk(k)))

# 滚动 CR（用之前 W 期重算，每50期更新一次缓存）
def run_roll(W):
    buf=deque(maxlen=W); hitc=net=0; cur_s=0; sz=0
    cache=None
    for i,r in enumerate(recs):
        if i%50==0 and len(buf)>=100:
            hh=defaultdict(lambda: defaultdict(int)); tt=defaultdict(int)
            for x in buf: hh[x['pos']][x['a']]+=1; tt[x['pos']]+=1
            cache={p:{c:(hh[p].get(c,0)+1)/(tt[p]+49) for c in range(1,50)} for p in tt}
        crt=cache or CR
        pool=sorted(b13(r))
        cd=sorted(sorted(pool,key=lambda c:-crt[r['pos']][c])[:11]+
                  sorted([c for c in range(1,50) if c not in pool],key=lambda c:-crt[r['pos']][c])[:2])
        if cur_s>=2: cd=rescue_v(r, pool, 3+cur_s)
        h=r['a'] in cd; net+=(47-len(cd)) if h else -len(cd); hitc+=h; sz+=len(cd)
        cur_s=0 if h else cur_s+1
        buf.append(r)
    return '%.2f%% 净%+d'%(100*hitc/len(recs),net)
for W in (300,500,1000):
    print('滚动CR W=%d:'%W, run_roll(W))
