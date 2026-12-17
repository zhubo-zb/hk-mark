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

from collections import defaultdict
def full(K,rule,T,nz,lo=0,hi=None):
    hi=hi or len(rows); seg=rows[lo:hi]
    streak=0; cur=0; mx=0; hits=[]
    for r in seg:
        cd=rescue2(r,base13(r),nz) if streak>=T else outk(r,K,rule)
        h=r['a'] in cd; hits.append((h,len(cd)))
        amp=0
        if not h: cur+=1; mx=max(mx,cur)
        else: cur=0
        streak=streak+1 if not h else 0
    ok=sum(1 for h,_ in hits if h); amt=sum(c for _,c in hits)
    m=defaultdict(lambda:[0,0])
    for k,(h,c) in enumerate(hits):
        key=seg[k]['d'][:7]; m[key][1]+=c; m[key][0]+=h
    nets=[v[0]*47-v[1] for v in m.values()]
    c6=0
    cur2=0
    for h,_ in hits:
        if not h: cur2+=1
        else:
            if cur2>=6: c6+=1
            cur2=0
    if cur2>=6: c6+=1
    return dict(hit=100*ok/len(seg),avg=amt/len(seg),net=ok*47-amt,
                mn=sum(nets)/len(nets),win=sum(1 for x in nets if x>0),mt=len(nets),mx=mx,c6=c6)
cut=int(len(rows)*.6)
cands={'现方案 T3Z4 K11top':(11,'top',3,4),'T2Z4 K11top':(11,'top',2,4),'T2Z5 K11top':(11,'top',2,5),
       'T1Z5 K11top':(11,'top',1,5),'T2Z5 K10top':(10,'top',2,5),'T2Z5 K12top':(12,'top',2,5)}
print('%-18s %7s %6s %6s %6s %6s %4s %3s %3s'%('配置','段','命中%','均码','净','月净','赚月','最长','≥6'))
for nm,(K,ru,T,nz) in cands.items():
    for lab,(lo,hi) in (('全量',(0,None)),('训练',(0,cut)),('验证',(cut,None))):
        d=full(K,ru,T,nz,lo,hi)
        print('%-18s %7s %6.2f %6.2f %+6d %+6.0f %3d/%-2d %3d %3d'%(nm,lab,d['hit'],d['avg'],d['net'],d['mn'],d['win'],d['mt'],d['mx'],d['c6']))
