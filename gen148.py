import json
from collections import Counter, defaultdict
src = open('daily_pick.py').read().split('# ---------- 全量回测')[0]
src = src.replace("ao,na=upd('ao_draws.json','2'); hk,nh=upd('hk_draws.json','1')",
                  "ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))")
ns = {}; exec(src, ns)
rows = ns['rows']; SEG = ns['SEG']; N = len(rows); zhi = ns['zhi']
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
    CR = {p:{c:h[p][c]/n[p] for c in range(1,50)} for p in range(1,7)}
    TOP = {'Z':defaultdict(Counter),'HK':defaultdict(Counter)}
    for k in tr:
        r = rows[k]
        TOP['Z'][(zhi(r['pa'],r['d']) if r['pa'] else '-',r['pos'])][ss[k]] += 1
        TOP['HK'][r['hs']][ss[k]] += 1
    TOPS = {k:{key:[s for s,_ in sorted(v.items(),key=lambda x:-x[1])] for key,v in d.items() if sum(v.values())>=30}
            for k,d in TOP.items()}
    return PJ, CR, TOPS
def base(r,PJ):
    return sorted(sum([list(range(SEG[s][0],SEG[s][1]+1)) for s in PJ[r['pos']]],[]))
def out13(r,PJ,CR):
    pool = base(r,PJ)
    cd = sorted(pool, key=lambda c:-CR[r['pos']][c])[:11]
    outs = sorted([c for c in range(1,50) if c not in pool], key=lambda c:-CR[r['pos']][c])
    return sorted(cd+outs[:2])
def rescue(r,cd,nz,TOPS):
    p = set(cd)
    keys = {'Z':(zhi(r['pa'],r['d']) if r['pa'] else '-',r['pos']),'HK':r['hs']}
    for kind,nk in (('Z',nz),('HK',2)):
        for sg in TOPS[kind].get(keys[kind],[])[:nk]:
            a,b = SEG[sg]; seg = set(range(a,b+1))
            if not (seg & p): p |= seg
    return sorted(p)

rec = []
for start in (800,1000,1200,1400,1600,1800,2000,2200):
    end = min(start+200, N)
    PJ, CR, TOPS = build(list(range(max(start,200))))
    st = 0
    for k in range(start,end):
        r = rows[k]
        if st >= 2:
            cd = rescue(r, base(r,PJ), 3+st, TOPS); kind = 'rescue'
        else:
            cd = out13(r,PJ,CR); kind = 'normal'
        h = r['a'] in cd
        rec.append(dict(k=k,pos=r['pos'],d=r['d'],hs=r['hs'],a=r['a'],cd=cd,
                        hit=1 if h else 0, kind=kind, st=st, n=len(cd)))
        st = 0 if h else st+1

n = len(rec); ok = sum(x['hit'] for x in rec); amt = sum(x['n'] for x in rec)
net = ok*47 - amt
print(f'救援版 walk-forward {n} 期：命中 {100*ok/n:.2f}%  均码 {amt/n:.2f}  净 {net:+d}  每期 {net/n:+.2f}  月 {net/n*30:+.0f}')
for kind in ('normal','rescue'):
    sub = [x for x in rec if x['kind']==kind]
    if not sub: continue
    o = sum(x['hit'] for x in sub); a2 = sum(x['n'] for x in sub); nn = len(sub)
    print(f'  {kind:8s} {nn:4d} 期  均码 {a2/nn:5.2f}  命中 {100*o/nn:5.2f}%  保本 {a2/nn/47*100:5.2f}%  净 {o*47-a2:+6d}  每期 {(o*47-a2)/nn:+6.2f}')
# 连错
streaks=[]; cur=0; longest=0; lpos=0
for i,x in enumerate(rec):
    if x['hit']:
        if cur: streaks.append(cur); cur=0
    else:
        cur+=1
        if cur>longest: longest=cur; lpos=i
if cur: streaks.append(cur)
dist = Counter(streaks)
mon = defaultdict(lambda:[0,0,0])
for x in rec:
    m=x['d'][:7]; mon[m][0]+=1; mon[m][1]+=x['hit']; mon[m][2]+=x['n']
seg200=[]
for i in range(0,n,200):
    b=rec[i:i+200]; o=sum(y['hit'] for y in b); a3=sum(y['n'] for y in b)
    seg200.append((b[0]['d'],b[-1]['d'],len(b),o,100*o/len(b),o*47-a3,(o*47-a3)/len(b),a3/len(b)))
miss_head=Counter(); hit_head=Counter()
for x in rec: (hit_head if x['hit'] else miss_head)[x['a']//10]+=1
json.dump(dict(rec=rec,dist=dict(dist),longest=longest,lpos=lpos,mon={k:v for k,v in mon.items()},
               mons=sorted(mon),seg200=seg200,miss_head=dict(miss_head),hit_head=dict(hit_head),
               ok=ok,n=n,amt=amt,net=net), open('stat13r.json','w'))
print('连错分布', dict(sorted(dist.items())), '最长', longest)
print('分段:')
for s in seg200:
    print('  {}~{} {}期 命中{:.2f}% 均码{:.1f} 净{:+d} 每期{:+.2f}'.format(s[0],s[1],s[2],s[4],s[7],s[5],s[6]))
