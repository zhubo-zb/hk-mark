import json
from collections import defaultdict
src=open('daily_pick.py').read().split('# ---------- 全量回测')[0]
src=src.replace("ao,na=upd('ao_draws.json','2'); hk,nh=upd('hk_draws.json','1')",
                "ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))")
ns={}; exec(src,ns)
rows=ns['rows']; SEG=ns['SEG']; ao=ns['ao']
N=len(rows); cut=int(N*.6)
def segof(c):
    for i,(a,b) in enumerate(SEG):
        if a<=c<=b: return i
    return 9
# 历史段序列
ss=[segof(r['a']) for r in rows]
def gap(k,s):
    g=0
    for j in range(k-1,-1,-1):
        if ss[j]==s: break
        g+=1
    return g
def bucket(g):
    if g<=2: return g
    if g<=4: return 3+ (1 if g>=4 else 0)
    if g<=7: return 5
    return 6
def feats(k):
    r=rows[k]; f={}
    f['gap']={s:bucket(gap(k,s)) for s in range(10)}
    prev=ss[k-1] if k else None
    f['dist']={s:(None if prev is None else abs(s-prev)) for s in range(10)}
    f['distp']={s:(None if prev is None else (s-prev)*1) for s in range(10)}   # 方向
    # 上 3 期是否同段/交替
    if k>=3:
        a,b,c=ss[k-3],ss[k-2],ss[k-1]
        tag='same3' if a==b==c else ('alt2' if a==c!=b else ('two' if len({a,b,c})==2 else 'three'))
    else: tag=None
    f['pat']={s:tag for s in range(10)}
    nums=ao[k]['nums']
    heads=[n//10 for n in nums]
    sp=r['a']//10
    f['pmax']={s:(max(heads),) for s in range(10)}
    f['pmin']={s:(min(heads),) for s in range(10)}
    f['pnd']={s:(len(set(heads)),) for s in range(10)}
    f['psum']={s:(sum(nums)//25,) for s in range(10)}
    f['pspan']={s:((max(nums)-min(nums))//10,) for s in range(10)}
    f['sphead']={s:(sp,) for s in range(10)}
    f['sptail']={s:(r['a']%10,) for s in range(10)}
    f['hkhead']={s:(r['hs']//10,) for s in range(10)}
    f['hktail']={s:(r['hs']%10,) for s in range(10)}
    f['mon']={s:(r['d'][5:7],) for s in range(10)}
    f['phead']={s:(prev,) for s in range(10)}
    return f
def evaluate(name):
    tab=defaultdict(lambda: defaultdict(int)); tot=defaultdict(int)
    for k in range(cut):
        fs=feats(k).get(name) if name!='gap' else feats(k)['gap']
        if not fs: continue
        for s in range(10):
            v=fs[s]
            if v is None: continue
            tot[(v,)] if False else None
            tab[v][s]+=1
    cold={}
    for v,d in tab.items():
        n=sum(d.values())
        if n<30: continue
        s=min(range(10),key=lambda x:d.get(x,0))
        cold[v]=(s,d.get(s,0)/n,n)
    hit=0; cov=0; detail=defaultdict(lambda:[0,0])
    for k in range(cut,N):
        fs=feats(k)[name]
        for s in range(10):
            v=fs[s]
            if v is None or v not in cold: continue
            cv=cold[v]
            cov+=1
            ok= ss[k]!=cv[0]
            hit+=ok
            detail[v][1]+=1
            detail[v][0]+=ok
    acc=100*hit/cov if cov else 0
    best=max(detail.items(),key=lambda x:(x[1][0]/x[1][1]) if x[1][1]>=40 else 0)
    print('%-8s 覆盖%5.1f%% 排除准确率 %.2f%% (基线90.00, 差%+.2f) 训练最冷样本%d  最优格 %s→%.2f%%(%d样本)'%(
        name,100*cov/(N-cut)/1,acc,acc-90,cold.get(best[0],(0,0,0))[2],best[0],100*best[1][0]/best[1][1],best[1][1]))
for nm in ['gap','dist','distp','pat','pmax','pmin','pnd','psum','pspan','sphead','sptail','hkhead','hktail','mon','phead']:
    evaluate(nm)
print('样本 训练%d 验证%d'%(cut,N-cut))
