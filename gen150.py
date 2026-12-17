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
def base(r,PJ): return sorted(sum([list(range(SEG[s][0],SEG[s][1]+1)) for s in PJ[r['pos']]],[]))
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

# 全量建参数（含未来），回测全部
PJ, CR, TOPS = build(list(range(N)))
rec = []
st = 0
for k in range(N):
    r = rows[k]
    if st >= 2: cd = rescue(r, base(r,PJ), 3+st, TOPS); kind='rescue'
    else: cd = out13(r,PJ,CR); kind='normal'
    h = r['a'] in cd
    rec.append(dict(k=k,d=r['d'],a=r['a'],n=len(cd),hit=1 if h else 0,kind=kind))
    st = 0 if h else st+1
n=len(rec); ok=sum(x['hit'] for x in rec); amt=sum(x['n'] for x in rec); net=ok*47-amt
print(f'全量建参+全量回测 {n} 期：命中 {100*ok/n:.2f}%  均码 {amt/n:.2f}  净 {net:+d}  每期 {net/n:+.2f}')
streaks=[];cur=0;longest=0
for x in rec:
    if x['hit']:
        if cur: streaks.append(cur); cur=0
    else:
        cur+=1; longest=max(longest,cur)
if cur: streaks.append(cur)
mon=defaultdict(lambda:[0,0,0])
for x in rec:
    m=x['d'][:7]; mon[m][0]+=1; mon[m][1]+=x['hit']; mon[m][2]+=x['n']
win=sum(1 for m,v in mon.items() if v[1]*47-v[2]>0)
print(f'最长连错 {longest}  连错>=6 串 {sum(1 for s in streaks if s>=6)}  月赚 {win}/{len(mon)}')
print('连错分布', dict(sorted(Counter(streaks).items())))
