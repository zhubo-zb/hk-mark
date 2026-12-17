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
def run(train, test, rescue_on=True):
    PJ,CR,TOPS = build(train)
    rec=[];st=0
    for k in test:
        r=rows[k]
        if rescue_on and st>=2: cd=rescue(r,base(r,PJ),3+st,TOPS)
        else: cd=out13(r,PJ,CR)
        h=r['a'] in cd
        rec.append(dict(d=r['d'],a=r['a'],n=len(cd),hit=1 if h else 0))
        st=0 if h else st+1
    n=len(rec);ok=sum(x['hit'] for x in rec);amt=sum(x['n'] for x in rec);net=ok*47-amt
    cur=0;lng=0
    for x in rec:
        cur = 0 if x['hit'] else cur+1; lng=max(lng,cur)
    mon=defaultdict(lambda:[0,0,0])
    for x in rec:
        m=x['d'][:7];mon[m][0]+=1;mon[m][1]+=x['hit'];mon[m][2]+=x['n']
    win=sum(1 for m,v in mon.items() if v[1]*47-v[2]>0)
    return dict(n=n,hit=100*ok/n,amt=amt/n,net=net,per=net/n,lng=lng,mon=len(mon),win=win)

print('口径阶梯（同一算法、同一救援规则，只改“训练用到哪些数据”）')
print()
a = run(list(range(N)), list(range(N)))
print(f'A 全量建参 → 全量回测        {a["n"]:4d}期 命中{a["hit"]:5.2f}% 均码{a["amt"]:5.2f} 净{a["net"]:+6d} 每期{a["per"]:+5.2f} 最长{a["lng"]:2d} 月赚{a["win"]}/{a["mon"]}')
bb = run(list(range(800)), list(range(800,N)))
print(f'B 前800期建参 → 后1663期回测  {bb["n"]:4d}期 命中{bb["hit"]:5.2f}% 均码{bb["amt"]:5.2f} 净{bb["net"]:+6d} 每期{bb["per"]:+5.2f} 最长{bb["lng"]:2d} 月赚{bb["win"]}/{bb["mon"]}')
cc = run(list(range(2200)), list(range(2200,N)))
print(f'C 前2200期建参 → 后263期回测  {cc["n"]:4d}期 命中{cc["hit"]:5.2f}% 均码{cc["amt"]:5.2f} 净{cc["net"]:+6d} 每期{cc["per"]:+5.2f} 最长{cc["lng"]:2d} 月赚{cc["win"]}/{cc["mon"]}')
dd = run(list(range(max(800,200))), list(range(800,N)), rescue_on=False)
print(f'D 前800期建参·不救援         {dd["n"]:4d}期 命中{dd["hit"]:5.2f}% 均码{dd["amt"]:5.2f} 净{dd["net"]:+6d} 每期{dd["per"]:+5.2f} 最长{dd["lng"]:2d} 月赚{dd["win"]}/{dd["mon"]}')
json.dump(dict(a=a,b=bb,c=cc,d=dd), open('leak.json','w'))
