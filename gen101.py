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
    elif rule=='mix':   # 1 个按港头 R 最热段，1 个按全局 CR 分散到别的段
        o=[]
        for s in sorted(range(10),key=lambda s:-R[r['hs']//10][s]):
            if s in ps: continue
            sm=[c for c in cand if SG(c)==s]
            if not sm: continue
            o.append(max(sm,key=lambda c:CR[r['pos']][c]))
            if len(o)>=1: break
        best={}
        for c in cand:
            s2=SG(c)
            if s2 in ps or (o and s2==SG(o[0])): continue
            if s2 not in best or CR[r['pos']][c]>CR[r['pos']][best[s2]]: best[s2]=c
        for s2 in sorted(best,key=lambda s2:-CR[r['pos']][best[s2]]):
            o.append(best[s2])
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
TOPS=ns['TOPS']
ZHI=None
def rescue2(r,cd,nz):
    p=set(cd)
    keys={'Z':(ns['zhi'](r['pa'],r['d']) if r['pa'] else '-',r['pos']),'HK':r['hs']}
    for kind,nk in (('Z',nz),('HK',2)):
        for sg in TOPS[kind].get(keys[kind],[])[:nk]:
            a,b=SEG[sg]
            seg=set(range(a,b+1))
            if not (seg&p): p|=seg
    return sorted(p)
def run(K,rule,T,nz=4,lo=0,hi=None):
    hi=hi or len(rows)
    seg=rows[lo:hi]
    streak=0; c6=c7=c8=0; cur=0; mx=0; ok=0; amt=0
    for r in seg:
        cd=rescue2(r,base13(r),nz) if streak>=T else outk(r,K,rule)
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


def runs(K,ru,T,nz):
    streak=0; cur=0; st=None; out=[]
    for i,r in enumerate(rows):
        cd=rescue2(r,base13(r),nz) if streak>=T else outk(r,K,ru)
        h=r['a'] in cd
        if not h:
            cur+=1
            if cur==1: st=i
        else:
            if cur>=6: out.append((cur,rows[st]['d'],rows[st]['d'],rows[i-1]['d'],rows[i-1]['d']))
            cur=0
        streak=0 if h else streak+1
    if cur>=6: out.append((cur,rows[st]['d'],rows[st]['d'],rows[-1]['d'],rows[-1]['d']))
    return out
for nm,(K,ru,T,nz) in (('现 T3Z4',(11,'top',3,4)),('新 T2Z5',(11,'top',2,5))):
    o=runs(K,ru,T,nz)
    print(nm,'≥6串',len(o),'各段长度',sorted([x[0] for x in o],reverse=True))
    for x in sorted(o,reverse=True)[:8]: print('   %d连 %s(%s)→%s(%s)'%x)
