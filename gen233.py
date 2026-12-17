import json, itertools
from collections import defaultdict
exec(open('gen228.py').read().split("if __name__")[0])

COMBOS=list(itertools.combinations(range(10),4))
def seg_of(c):
    for i,(a,b) in enumerate(SEG):
        if a<=c<=b: return i

# 穷举：每个 (pos,头) 下 210 种4段组合的命中次数
def fit(data):
    cnt=defaultdict(lambda: defaultdict(int))
    tot=defaultdict(int)
    for r in data:
        k=(r['pos'], r['hs']//10)
        s=seg_of(r['a'])
        tot[k]+=1
        for ci,cmb in enumerate(COMBOS):
            if s in cmb: cnt[k][ci]+=1
    best={}
    for k in tot:
        if tot[k]<40: continue
        ci=max(cnt[k], key=lambda c: cnt[k][c])
        best[k]=COMBOS[ci]
    return best

def backtest(best, data, fallback_force={1,2,3}):
    hit=net=0; cur_s=0
    for r in data:
        cmb=best.get((r['pos'], r['hs']//10))
        if cmb is None:
            bs,sel,_=pick_f(r['pos'], r['hs']//10, r['hs']%10, fallback_force); sel=sel
            pool=trim(r['pos'],codes(sel))
        else:
            pool=trim(r['pos'],codes(list(cmb)))
        cd=sorted(sorted(pool,key=lambda c:-CR[r['pos']][c])[:11]+
                  sorted([c for c in range(1,50) if c not in pool],key=lambda c:-CR[r['pos']][c])[:2])
        if cur_s>=2: cd=rescue_v(r, pool, 3+cur_s)
        h=r['a'] in cd; net+=(47-len(cd)) if h else -len(cd); hit+=h
        cur_s=0 if h else cur_s+1
    return 100*hit/len(data), net, len(data)

years=['2020','2021','2022','2023','2024','2025','2026']
# 全样本拟合
b_all=fit(recs)
print('全样本拟合组合:', {k:v for k,v in list(b_all.items())[:6]})
print('全样本拟合后全量回测: %.2f%% 净%+d (%d期)'%backtest(b_all, recs))
# walk-forward：逐年用之前数据拟合
tot_h=tot_n=tot_net=0
for i,y in enumerate(years):
    train=[r for r in recs if r['d'][:4] < y]
    test=[r for r in recs if r['d'][:4]==y]
    if len(train)<200: 
        continue
    b=fit(train)
    h,net,n=backtest(b, test)
    tot_h+=h*n/100; tot_n+=n; tot_net+=net
    print('  %s: train %d期 → test %.2f%% 净%+d (%d期)'%(y,len(train),h,net,n))
print('walk-forward 合计: %.2f%% 净%+d (%d期)'%(100*tot_h/tot_n, tot_net, tot_n))
