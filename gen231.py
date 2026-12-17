import json, math
exec(open('gen228.py').read().split("if __name__")[0])

def rng(r):
    hs=r['hs']; a=hs//10; b=hs%10
    lo,hi=min(a+b,a*b),max(a+b,a*b)
    return max(1,lo), max(1,hi)

# 按 CR 名次取第 lo~hi 名
hit=0; wsum=0; n=len(recs)
for r in recs:
    lo,hi=rng(r)
    order=sorted(range(1,50), key=lambda c:-CR[r['pos']][c])
    hi=min(hi,49)
    sel=set(order[lo-1:hi])
    wsum+=len(sel)
    hit+= r['a'] in sel
print('按CR名次取第lo~hi名: 命中 %d/%d = %.2f%% | 平均取 %.1f 码 → 期望 %.2f%% | z=%+.2f'%(
    hit,n,100*hit/n,wsum/n,100*wsum/n/49,(hit/n-wsum/n/49)/math.sqrt((wsum/n/49)*(1-wsum/n/49)/n)))

# 按遗漏期数名次（距上次开出最久→最近）
last={}
miss_hit=0; mw=0
for r in recs:
    lo,hi=rng(r)
    p=r['pos']
    cand=sorted(range(1,50), key=lambda c: -(r['d'] and 0))
# 遗漏需按时间累积，单独一版
lastmiss={}
for r in recs:
    lo,hi=rng(r); p=r['pos']
    arr=sorted(range(1,50), key=lambda c: -(lastmiss.get((p,c),999)))
    hi2=min(hi,49); sel=set(arr[lo-1:hi2]); mw+=len(sel)
    miss_hit += r['a'] in sel
    for c in range(1,50): lastmiss[(p,c)]=lastmiss.get((p,c),0)+1
    lastmiss[(p,r['a'])]=0
print('按遗漏名次取第lo~hi名: 命中 %.2f%% | 平均 %.1f 码 → 期望 %.2f%%'%(100*miss_hit/n,mw/n,100*mw/n/49))
