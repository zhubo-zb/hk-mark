import json, math
from collections import defaultdict
exec(open('gen228.py').read().split("if __name__")[0])

def rng(r):
    hs=r['hs']; a=hs//10; b=hs%10
    return min(a+b,a*b), max(a+b,a*b)

# 组内归一
g=defaultdict(lambda:[0,0,0])
for r in recs:
    hs=r['hs']; a=hs//10; b=hs%10
    lo,hi=rng(r); w=hi-lo+1
    ok=lo<=r['a']<=hi
    g[a][0]+=ok; g[a][1]+=1; g[a][2]+=w
for a in range(5):
    v=g[a]; exp=v[2]/v[1]/49
    print('头%d: 实际 %.2f%% | 组内宽度期望 %.2f%% | 差 %+.2f 点 | %d期'%(a,100*v[0]/v[1],100*exp,100*(v[0]/v[1]-exp),v[1]))

# 区间内码的命中率（逐码口径）
in_c=out_c=[0,0]
for r in recs:
    lo,hi=rng(r)
    for c in range(1,50):
        if lo<=c<=hi: in_c[0]+=(c==r['a']); in_c[1]+=1
        else: out_c[0]+=(c==r['a']); out_c[1]+=1
print('区间内码命中率 %.2f%% (%d码次) | 区间外 %.2f%%'%(100*in_c[0]/in_c[1],in_c[1],100*out_c[0]/out_c[1]))

# 剪枝加权实测
def out_w(r, mode):
    lo,hi=rng(r)
    pool=sorted(b13(r))
    srt=sorted(pool,key=lambda c:-CR[r['pos']][c])
    if mode=='none': key=srt
    elif mode=='boost':
        key=sorted(pool,key=lambda c: -(CR[r['pos']][c]*(1.5 if lo<=c<=hi else 1.0)))
    elif mode=='first':
        key=[c for c in srt if lo<=c<=hi]+[c for c in srt if not (lo<=c<=hi)]
    cd=key[:11]
    out=sorted([c for c in range(1,50) if c not in pool],key=lambda c:-CR[r['pos']][c])
    return sorted(cd+out[:2])

def runw(mode):
    hit=net=0;cur_s=0
    for r in recs:
        cd = rescue_v(r, b13(r), 3+cur_s) if cur_s>=2 else out_w(r,mode)
        h=r['a'] in cd; net+=(47-len(cd)) if h else -len(cd); hit+=h
        cur_s=0 if h else cur_s+1
    return '%.2f%% 净%+d'%(100*hit/len(recs),net)
for m in ('none','boost','first'): print('剪枝 %-6s %s'%(m,runw(m)))
