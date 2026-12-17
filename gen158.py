import json, numpy as np
from collections import Counter, defaultdict
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
src = open('daily_pick.py').read().split('# ---------- 全量回测')[0]
src = src.replace("ao,na=upd('ao_draws.json','2'); hk,nh=upd('hk_draws.json','1')",
                  "ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))")
ns = {}; exec(src, ns)
rows = ns['rows']; SEG = ns['SEG']; N = len(rows)
def segof(c):
    for i,(a,b) in enumerate(SEG):
        if a<=c<=b: return i
    return 9
ss = [segof(r['a']) for r in rows]
def build(tr):
    cnt = defaultdict(Counter)
    for k in tr: cnt[rows[k]['pos']][ss[k]] += 1
    PJ = {p:[s for s,_ in sorted(cnt[p].items(), key=lambda x:-x[1])[:4]] for p in range(1,7)}
    PJ = {p:(PJ[p] or list(range(4))) for p in PJ}
    h = defaultdict(Counter); n = Counter()
    for k in tr: h[rows[k]['pos']][rows[k]['a']] += 1; n[rows[k]['pos']] += 1
    CR = {p:{c:(h[p][c]/n[p] if n[p] else 0) for c in range(1,50)} for p in range(1,7)}
    return PJ, CR
def base(r,PJ): return sorted(sum([list(range(SEG[s][0],SEG[s][1]+1)) for s in PJ[r['pos']]],[]))
def feats(r, c, k, CR, recf, L, T, PJ):
    sg = segof(c); a,b = SEG[sg]
    pm = r.get('nums', [])
    tl = lambda x: x%10
    hs = lambda x: (x//10+x%10)%10
    prev = rows[k-1]['a'] if k>0 else 0
    return [
        CR[r['pos']][c], recf.get(c,0)/50, T-L.get(c,-999), len(L),
        c-(a), b-a+1, 1 if (c==a or c==b) else 0,
        1 if tl(c)==tl(r['hs']) else 0,
        1 if hs(c)==hs(r['hs']) else 0,
        1 if c==(50-r['hs']) else 0,
        abs(c-prev)/49,
        1 if any(tl(c)==tl(x) for x in pm) else 0,
        c/49, (c//10)/5, (c%10)/10, (r['hs']//10)/5, (r['hs']%10)/10,
    ]
K=11
models = {'GBDT': lambda: HistGradientBoostingClassifier(max_iter=120, learning_rate=0.06, max_depth=3, random_state=0),
          'RF': lambda: RandomForestClassifier(n_estimators=200, max_depth=5, min_samples_leaf=20, random_state=0, n_jobs=4),
          'LR': lambda: LogisticRegression(max_iter=300)}
res = {m:0 for m in models}; res['baseline_CR']=0; res['random']=0; tot=0
for start in (800,1000,1200,1400,1600,1800,2000,2200):
    end=min(start+200,N); tr=list(range(max(start,200)))
    PJ, CR = build(tr)
    recf = {p: Counter(rows[k]['a'] for k in tr[-200:] if rows[k]['pos']==p) for p in range(1,7)}
    L = {}
    for p in range(1,7):
        d = {}
        for i,k in enumerate(tr):
            if rows[k]['pos']==p: d[rows[k]['a']] = i
        L[p]=(d,len(tr))
    X=[];y=[]
    for k in tr:
        r=rows[k]; pool=base(r,PJ)
        Lp,T=L[r['pos']]; recp=recf[r['pos']]
        for c in pool:
            X.append(feats(r,c,k,CR,recp,Lp,T,PJ)); y.append(1 if c==r['a'] else 0)
    X=np.array(X); y=np.array(y)
    for name, mk in models.items():
        mdl = mk(); mdl.fit(X,y)
        for k in range(start,end):
            r=rows[k]; pool=base(r,PJ); a=r['a']
            if a not in pool: continue
            tot += 0  # 计数在下面
            Lp,T=L[r['pos']]; recp=recf[r['pos']]
            Xt=np.array([feats(r,c,k,CR,recp,Lp,T,PJ) for c in pool])
            sc=mdl.predict_proba(Xt)[:,1]
            order=[pool[i] for i in np.argsort(-sc)[:K]]
            if a in order: res[name]+=1
    # 基线
    for k in range(start,end):
        r=rows[k]; pool=base(r,PJ); a=r['a']
        if a not in pool: continue
        tot+=1
        srt=sorted(pool,key=lambda c:-CR[r['pos']][c])
        if a in srt[:K]: res['baseline_CR']+=1
        import random as _r
        rr=_r.Random(k); s=pool[:]; rr.shuffle(s)
        if a in s[:K]: res['random']+=1
print(f'条件样本 {tot} 期')
for name in ['GBDT','RF','LR','baseline_CR','random']:
    print(f'  {name:12s} {100*res[name]/tot:5.2f}%')
