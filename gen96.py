# 组号方式网格：主段 K 码 + (13-K) 跨段码，跨段码四种选法
import json
src=open('daily_pick.py').read().split('# ---------- 全量回测')[0]
src=src.replace("ao,na=upd('ao_draws.json','2'); hk,nh=upd('hk_draws.json','1')",
                "ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))")
ns={}; exec(src,ns)
rows=ns['rows']; CR=ns['CR']; base13=ns['base13']; rescue=ns['rescue']
SEG=ns['SEG']; NM=ns['NM']; R=ns['R']
def SG(c):
    for i,(a,b) in enumerate(SEG):
        if a<=c<=b: return i
    return 9
def outk(r,K,rule):
    pool=sorted(base13(r)); ps={SG(c) for c in pool}
    main=sorted(pool,key=lambda c:-CR[r['pos']][c])[:K]
    need=13-K
    if need<=0: return sorted(main)
    cand=[c for c in range(1,50) if c not in pool]
    if rule=='top':
        o=sorted(cand,key=lambda c:-CR[r['pos']][c])[:need]
    elif rule=='spread':
        best={}
        for c in cand:
            s=SG(c)
            if s not in best or CR[r['pos']][c]>CR[r['pos']][best[s]]: best[s]=c
        o=[best[s] for s in sorted(best,key=lambda s:-CR[r['pos']][best[s]])[:need]]
    elif rule=='rseg':   # 港头历史上最热的、池子没覆盖的段，取段内 CR 最高
        o=[]
        for s in sorted(range(10),key=lambda s:-R[r['hs']//10][s]):
            if s in ps: continue
            sm=[c for c in cand if SG(c)==s]
            if not sm: continue
            o.append(max(sm,key=lambda c:CR[r['pos']][c]))
            if len(o)>=need: break
    elif rule=='rcold':  # 港头最冷的池外段（对冲）
        o=[]
        for s in sorted(range(10),key=lambda s:R[r['hs']//10][s]):
            if s in ps: continue
            sm=[c for c in cand if SG(c)==s]
            if not sm: continue
            o.append(max(sm,key=lambda c:CR[r['pos']][c]))
            if len(o)>=need: break
    return sorted(main+o)
def run(K,rule,T):
    streak=0; c6=c7=c8=0; cur=0; mx=0; ok=0; amt=0
    for r in rows:
        cd=rescue(r,base13(r)) if streak>=T else outk(r,K,rule)
        h=r['a'] in cd; ok+=h; amt+=len(cd)
        if not h:
            cur+=1; mx=max(mx,cur)
        else:
            if cur>=6: c6+=1
            if cur>=7: c7+=1
            if cur>=8: c8+=1
            cur=0
        streak=streak+1 if not h else 0
    if cur>=6: c6+=1
    if cur>=7: c7+=1
    if cur>=8: c8+=1
    return ok,amt,mx,c6,c7,c8
res=[]
for rule in ['top','spread','rseg','rcold']:
    for K in [9,10,11,12,13]:
        ok,amt,mx,c6,c7,c8=run(K,rule,3)
        res.append((ok/len(rows)*100,amt/len(rows),ok*47-amt,mx,c6,c7,c8,rule,K))
print('命中%  均码  净     最长 ≥6 ≥7 ≥8  规则 K')
for h,a,n,mx,c6,c7,c8,rule,K in sorted(res,key=lambda x:(-x[6],x[3])):
    print('%5.2f %5.2f %+6d %3d %3d %3d %3d  %-6s %d'%(h,a,n,mx,c6,c7,c8,rule,K))
