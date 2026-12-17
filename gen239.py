import json, random
from collections import defaultdict
exec(open('gen228.py').read().split("if __name__")[0])

def groups_cont():
    return [list(range(SEG[i][0],SEG[i][1]+1)) for i in range(10)]
def groups_tail():
    return [[c for c in range(1,50) if c%10==t] for t in range(10)]
def groups_mod5():
    return [[c for c in range(1,50) if c%5==m] for m in range(5)]
def groups_zodiac():
    z=defaultdict(list)
    for c in range(1,50): z[ns['zhi'](c,'2026-12-15')].append(c)
    return list(z.values())
def groups_random(seed):
    r=random.Random(seed); cards=list(range(1,50)); r.shuffle(cards)
    out=[[] for _ in range(10)]
    for i,c in enumerate(cards): out[i%10].append(c)
    return out

def heat(G):
    h=defaultdict(lambda: defaultdict(int)); tot=defaultdict(int)
    for r in recs:
        gi_list=[i for i,g in enumerate(G) if r['a'] in g]
        hd=r['hs']//10
        tot[hd]+=1
        for gi in gi_list: h[hd][gi]+=1
    return h, tot

def backtest(G, K):
    H,tot=heat(G)
    hit=net=0; cur_s=0; sz=0
    for r in recs:
        hd=r['hs']//10
        order=sorted(range(len(G)), key=lambda i: -H[hd].get(i,0))
        sel=[]; cnt=0
        for gi in order:
            if cnt>=K: break
            sel+=G[gi]; cnt+=1
        pool=sorted(set(c for c in sel if 1<=c<=49))
        cd=sorted(sorted(pool,key=lambda c:-CR[r['pos']][c])[:11]+
                  sorted([c for c in range(1,50) if c not in pool],key=lambda c:-CR[r['pos']][c])[:2])
        if cur_s>=2: cd=rescue_v(r, pool, 3+cur_s)
        h=r['a'] in cd; net+=(47-len(cd)) if h else -len(cd); hit+=h; sz+=len(cd)
        cur_s=0 if h else cur_s+1
    return 100*hit/len(recs), net, sz/len(recs)

print('连续10段 k=4   : %.2f%% 净%+d 均%.2f'%backtest(groups_cont(),4))
print('尾数10组 k=4   : %.2f%% 净%+d 均%.2f'%backtest(groups_tail(),4))
print('mod5  5组 k=2  : %.2f%% 净%+d 均%.2f'%backtest(groups_mod5(),2))
print('生肖 12组 k=5  : %.2f%% 净%+d 均%.2f'%backtest(groups_zodiac(),5))
res=[]
for s in range(20):
    res.append(backtest(groups_random(s),4))
print('随机10组 k=4   : 20次 命中 %.2f%%~%.2f%% 均值 %.2f%% | 净均 %+d'%(
    min(x[0] for x in res), max(x[0] for x in res), sum(x[0] for x in res)/20, sum(x[1] for x in res)/20))
