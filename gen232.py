import json, math, random
from collections import defaultdict
exec(open('gen228.py').read().split("if __name__")[0])

def rng(r):
    hs=r['hs']; a=hs//10; b=hs%10
    return max(1,min(a+b,a*b)), min(49,max(a+b,a*b))

ords=[]; los=[]; his=[]; acts=[]
for r in recs:
    lo,hi=rng(r)
    ords.append(sorted(range(1,50), key=lambda c:-CR[r['pos']][c]))
    los.append(lo); his.append(hi); acts.append(r['a'])

def score(lo_l, hi_l):
    h=0; w=0
    for i in range(len(ords)):
        lo,hi=lo_l[i],hi_l[i]
        if hi<lo: continue
        sel=set(ords[i][lo-1:hi]); w+=len(sel); h+= acts[i] in sel
    return h, w

h0,w0=score(los,his)
print('真实: 命中 %d/%d=%.2f%% 均%.1f码 期望%.2f%%'%(h0,len(ords),100*h0/len(ords),w0/len(ords),100*w0/len(ords)/49))

random.seed(7); cnt=[]
idx=list(range(len(los)))
for t in range(400):
    random.shuffle(idx)
    l2=[los[i] for i in idx]; h2=[his[i] for i in idx]
    hh,ww=score(l2,h2); cnt.append(hh)
cnt.sort()
print('置换400次: 均值 %.1f 中位 %.1f | 真实 %d | 分位 %.1f%%'%(sum(cnt)/len(cnt),cnt[len(cnt)//2],h0,100*sum(1 for x in cnt if x<h0)/len(cnt)))
print('5%%/95%%分位:',cnt[20],cnt[380])

# 各宽度与命中（按宽度分组）
byw=defaultdict(lambda:[0,0,0])
for i in range(len(ords)):
    lo,hi=los[i],his[i]
    sel=set(ords[i][lo-1:hi]); w=len(sel)
    byw[w][0]+= acts[i] in sel; byw[w][1]+=1; byw[w][2]+=w
for w in sorted(byw):
    v=byw[w]
    if v[1]>=30: print('  宽%d码(%d期): 实际 %.1f%% 期望 %.1f%%'%(w,v[1],100*v[0]/v[1],100*w/49))
