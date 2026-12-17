import json, math
from collections import Counter, defaultdict
src = open('daily_pick.py').read().split('# ---------- 全量回测')[0]
src = src.replace("ao,na=upd('ao_draws.json','2'); hk,nh=upd('hk_draws.json','1')",
                  "ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))")
ns = {}; exec(src, ns)
rows = ns['rows']; SEG = ns['SEG']; N = len(rows); zhi = ns['zhi']; pick = ns['pick']; codes = ns['codes']
NM = ['01-05','06-09','10-14','15-19','20-24','25-29','30-34','35-39','40-44','45-49']
HD = ['0头','1头','2头','3头','4头']
def head(c): return min(c // 10, 4)
def segof(c):
    for i, (a, b) in enumerate(SEG):
        if a <= c <= b: return i
    return 9
def build(tr):
    cnt = defaultdict(Counter)
    for k in tr: cnt[rows[k]['pos']][segof(rows[k]['a'])] += 1
    PJ = {p: [s for s,_ in sorted(cnt[p].items(), key=lambda x:-x[1])[:4]] for p in range(1,7)}
    PJ = {p: (PJ[p] or list(range(4))) for p in PJ}
    h = defaultdict(Counter); n = Counter()
    for k in tr: h[rows[k]['pos']][rows[k]['a']] += 1; n[rows[k]['pos']] += 1
    CR = {p: {c: h[p][c]/n[p] for c in range(1,50)} for p in range(1,7)}
    R = defaultdict(Counter); rn = Counter()
    for k in tr: R[rows[k]['hs']//10][segof(rows[k]['a'])] += 1; rn[rows[k]['hs']//10] += 1
    Rr = {g: [R[g][s]/max(rn[g],1) for s in range(10)] for g in range(5)}
    TOP = {'Z': defaultdict(Counter), 'HK': defaultdict(Counter)}
    for k in tr:
        r = rows[k]
        TOP['Z'][(zhi(r['pa'], r['d']) if r['pa'] else '-', r['pos'])][segof(r['a'])] += 1
        TOP['HK'][r['hs']][segof(r['a'])] += 1
    TOPS = {k: {key: [s for s,_ in sorted(v.items(), key=lambda x:-x[1])] for key,v in d.items() if sum(v.values())>=30}
            for k,d in TOP.items()}
    return PJ, CR, Rr, TOPS
def base(r, PJ): return sorted(sum([list(range(SEG[s][0],SEG[s][1]+1)) for s in PJ[r['pos']]], []))
def out13(r, PJ, CR):
    pool = base(r, PJ)
    cd = sorted(pool, key=lambda c:-CR[r['pos']][c])[:11]
    outs = sorted([c for c in range(1,50) if c not in pool], key=lambda c:-CR[r['pos']][c])
    return sorted(cd+outs[:2])
def rescue(r, cd, nz, TOPS):
    p = set(cd)
    keys = {'Z': (zhi(r['pa'], r['d']) if r['pa'] else '-', r['pos']), 'HK': r['hs']}
    for kind, nk in (('Z', nz), ('HK', 2)):
        for sg in TOPS[kind].get(keys[kind], [])[:nk]:
            a,b = SEG[sg]; seg = set(range(a,b+1))
            if not (seg & p): p |= seg
    return sorted(p)

def pick2(pos,g,gw,mode):
    if mode=='spec' or not (pos<=3 and g>=3 and gw<=4):
        return pick(pos,g,gw)
    # 去掉特例：退回位置骨架+港头插换
    import daily_pick as dp
    base=PJ[pos]
    hot=max(range(10),key=lambda s:Rr[g][s])
    if hot not in base: base=base[:3]+[hot]
    return list(range(4)),base,None
def sim(mode):
    tot=0;ok=0;mx=0;cur=0;spn=0;sph=0;err=[]
    for start in (800,1000,1200,1400,1600,1800,2000,2200):
        end=min(start+200,N)
        PJ,CR,Rr,TOPS=build(list(range(max(start,200))))
        st=0
        for k in range(start,end):
            r=rows[k]
            sp = (r['pos']<=3 and r['hs']//10>=3 and r['hs']%10<=4)
            if mode=='nospec' and sp:
                segs=list(PJ[r['pos']])
                hot=max(range(10),key=lambda s:Rr[r['hs']//10][s])
                if hot not in segs: segs=segs[:3]+[hot]
                pool=codes(segs)
            else:
                pool=base(r,PJ)
            if sp:
                spn+=1; sph+= r['a'] in (pool if mode=='nospec' else codes(pick(r['pos'],r['hs']//10,r['hs']%10)[1]))
            cd = rescue(r,pool,3+st,TOPS) if st>=2 else out13(r,PJ,CR)
            h=r['a'] in cd
            ok+=h;tot+=1
            if not h: cur+=1; mx=max(mx,cur)
            else: cur=0
            st=0 if h else st+1
        if cur: mx=max(mx,cur)
    return 100*ok/tot,mx,spn,100*sph/max(spn,1)
for m,lab in (('spec','含特例(现)'),('nospec','去掉特例')):
    h,mx,spn,hr=sim(m)
    print('%-10s 命中 %.2f%%  最长连错 %d  特例触发 %d 期, 特例命中率 %.1f%%'%(lab,h,mx,spn,hr))
