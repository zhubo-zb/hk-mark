import json,math,re
from collections import Counter,defaultdict
import numpy as np
from scipy.stats import chi2_contingency
ao=json.load(open('ao_draws.json'));hk=json.load(open('hk_draws.json'))
N=len(ao)
BO={}
for n in [1,2,7,8,12,13,18,19,23,24,29,30,34,35,40,45,46]: BO[n]='红'
for n in [3,4,9,10,14,15,20,25,26,31,36,37,41,42,47,48]: BO[n]='蓝'
for n in [5,6,11,16,17,21,22,27,28,32,33,38,39,43,44,49]: BO[n]='绿'
W=['红','蓝','绿'];sp=[x['sp'] for x in ao];bw=[BO[x] for x in sp]
SZ={'红':17,'蓝':16,'绿':16}
def BW(w): return {n for n in range(1,50) if BO[n]==w}
# A 分布
dist=[]
for w in W:
    c=sum(1 for x in bw if x==w); th=SZ[w]/49
    dist.append({"w":w,"codes":SZ[w],"theo":100*th,"act":100*c/N,"n":c,
                 "z":(c/N-th)/math.sqrt(th*(1-th)/N)})
c26=Counter(x for i,x in enumerate(bw) if ao[i]['date'].startswith('2026'));n26=sum(c26.values())
dist26={w:100*c26[w]/n26 for w in W}
# B 转移
T=defaultdict(Counter)
for i in range(1,N): T[bw[i-1]][bw[i]]+=1
mat=np.array([[T[a][b] for b in W] for a in W])
chi,p,df,_=chi2_contingency(mat)
trans={"rows":[{"w":a,"n":int(mat[i].sum()),"p":[100*mat[i][j]/mat[i].sum() for j in range(3)]} for i,a in enumerate(W)],
       "chi":chi,"df":df,"p":p}
T2=defaultdict(Counter)
for i in range(2,N): T2[(bw[i-2],bw[i-1])][bw[i]]+=1
mat2=np.array([[T2[(a,b)][c] for c in W] for a in W for b in W])
chi2b,pb,dfb,_=chi2_contingency(mat2)
trans["chi2"]=chi2b;trans["df2"]=dfb;trans["p2"]=pb
# C 上期7号构成
def comp(nums,s):
    c=Counter(BO[x] for x in nums+[s]); return (c['红'],c['蓝'],c['绿'])
cnt=defaultdict(Counter)
for i in range(1,N): cnt[comp(ao[i-1]['nums'],ao[i-1]['sp'])][bw[i]]+=1
keys=sorted(cnt,key=lambda k:-sum(cnt[k].values()))
m3=np.array([[cnt[k][w] for w in W] for k in keys]);chi3,p3,df3,_=chi2_contingency(m3)
comp_tab=[{"k":k,"n":sum(cnt[k].values()),"p":[100*cnt[k][w]/sum(cnt[k].values()) for w in W]} for k in keys]
# D 港彩构成
import datetime
def Dt(s): return datetime.date(int(s[:4]),int(s[5:7]),int(s[8:10]))
hd={}
for x in hk: hd.setdefault(x['date'],[]).append(x)
hkdates=sorted(hd);cnte=defaultdict(Counter)
for i,x in enumerate(ao):
    prev=[q for q in hkdates if q<x['date']]
    if not prev: continue
    h=hd[prev[-1]][0];k=comp(h['nums'],h['sp']);cnte[k][bw[i]]+=1
keys2=sorted(cnte,key=lambda k:-sum(cnte[k].values()))
m4=np.array([[cnte[k][w] for w in W] for k in keys2]);chi4,p4,df4,_=chi2_contingency(m4)
hk_tab=[{"k":k,"n":sum(cnte[k].values()),"p":[100*cnte[k][w]/sum(cnte[k].values()) for w in W]} for k in keys2]
# E 波×尾
cell=Counter((BO[n],n%10) for n in range(1,50));obs=Counter((BO[x],x%10) for x in sp)
bwt=[]
for w in W:
    for t in range(10):
        k=cell[(w,t)];o=obs[(w,t)]
        if k==0: bwt.append({"w":w,"t":t,"k":0,"o":o,"e":0,"z":None});continue
        e=N*k/49;z=(o-e)/math.sqrt(e*(1-k/49))
        bwt.append({"w":w,"t":t,"k":k,"o":o,"e":e,"z":z})
# 波×头
obsH=Counter((BO[x],x//10) for x in sp)
cellH=Counter((BO[n],n//10) for n in range(1,50))
bwh=[]
for w in W:
    for hh in range(5):
        k=cellH[(w,hh)];o=obsH[(w,hh)]
        if k==0: continue
        e=N*k/49;bwh.append({"w":w,"h":hh,"k":k,"o":o,"e":e,"z":(o-e)/math.sqrt(e*(1-k/49))})
# F 策略
def pool38(hist,k=38):
    c=Counter(x['sp'] for x in hist)
    return set(sorted(range(1,50),key=lambda n:(-c.get(n,0),n))[:k])
raw=open('mat_tail2.txt').read()
K={m.group(1):{int(m.group(2)),int(m.group(3))} for m in re.finditer(r'第(\d{3})期\s*(\d)\s+(\d)',raw)}
def run(pf,idxs):
    t=h=net=0;cur=mx=0;sz=0
    for i in idxs:
        p=pf(i)
        if not p: continue
        n=len(p);hit=sp[i] in p
        sz+=n;net+=(47-n) if hit else -n;t+=1;h+=hit
        if hit: cur=0
        else: cur+=1;mx=max(mx,cur)
    if t==0: return None
    return {"t":t,"sz":sz/t,"h":100*h/t,"bk":100*(sz/t)/47,"per":net/t,"net":net,"mx":mx}
ALL=list(range(800,N));A26=[i for i in range(N) if ao[i]['date'].startswith('2026')]
def recent(i,k=10):
    c=Counter(bw[i-k:i]);return max(W,key=lambda w:c[w]),min(W,key=lambda w:c[w])
def last2(i): return bw[i-1] if bw[i-1]==bw[i-2] else None
strategies=[
 ("押上期同波", lambda i:BW(bw[i-1]), ALL),
 ("杀上期同波(押2波)", lambda i:set(range(1,50))-BW(bw[i-1]), ALL),
 ("上两期同波→押该波", lambda i:BW(last2(i)) if last2(i) else None, [i for i in ALL if last2(i)]),
 ("上两期同波→杀该波", lambda i:set(range(1,50))-BW(last2(i)) if last2(i) else None, [i for i in ALL if last2(i)]),
 ("固定押红", lambda i:BW('红'), ALL),
 ("固定押蓝", lambda i:BW('蓝'), ALL),
 ("固定押绿", lambda i:BW('绿'), ALL),
 ("固定杀红", lambda i:set(range(1,50))-BW('红'), ALL),
 ("固定杀蓝", lambda i:set(range(1,50))-BW('蓝'), ALL),
 ("固定杀绿", lambda i:set(range(1,50))-BW('绿'), ALL),
 ("押近10期最热波", lambda i:BW(recent(i)[0]), ALL),
 ("押近10期最冷波", lambda i:BW(recent(i)[1]), ALL),
 ("杀近10期最热波", lambda i:set(range(1,50))-BW(recent(i)[0]), ALL),
 ("杀近10期最冷波", lambda i:set(range(1,50))-BW(recent(i)[1]), ALL),
 ("38池 全押", lambda i:pool38(ao[:i]), ALL),
 ("38池 ∩ 上期同波", lambda i:pool38(ao[:i])&BW(bw[i-1]), ALL),
]
strat=[{"n":n,"r":run(f,idx)} for n,f,idx in strategies]
s26=[("押上期同波", lambda i:BW(bw[i-1])),("固定押红", lambda i:BW('红')),
     ("固定杀蓝", lambda i:set(range(1,50))-BW('蓝')),("押近10期最热波", lambda i:BW(recent(i)[0])),
     ("押近10期最冷波", lambda i:BW(recent(i)[1]))]
s26r=[{"n":n,"r":run(f,A26)} for n,f in s26]
def p30(i):
    p=pool38(ao[:i]);k=K.get(str(ao[i]['period']),{3,9})
    return {n for n in p if n%10 not in k}
s26b=[("30码(38∩杀2尾)",lambda i:p30(i)),("30码 ∩ 上期同波",lambda i:p30(i)&BW(bw[i-1])),
      ("30码 ∩ 上期反波",lambda i:p30(i)&(set(range(1,50))-BW(bw[i-1])))]
s26b=[{"n":n,"r":run(f,A26)} for n,f in s26b]
# G 349
last=bw[-1]
NEXT=sorted({n for n in pool38(ao) if n%10 not in K.get('349',{3,9})})
plan={"last":sp[-1],"lastw":last,"red":sorted(BW('红')),
      "cap":sorted(BW(last)),"x30":NEXT,"x10":sorted(set(NEXT)&BW(last))}
DATA={"meta":{"n":N,"d0":ao[0]['date'],"d1":ao[-1]['date'],"n26":n26},
 "dist":dist,"dist26":dist26,"trans":trans,
 "comp":comp_tab,
 "comp_chi":{"chi":chi3,"df":df3,"p":p3},
 "hk":hk_tab,
 "hk_chi":{"chi":chi4,"df":df4,"p":p4},
 "bwt":[{"w":x["w"],"t":x["t"],"k":x["k"],"o":x["o"],"e":round(x["e"],1),"z":x["z"]} for x in bwt],
 "bwh":[{"w":x["w"],"h":x["h"],"k":x["k"],"o":x["o"],"e":round(x["e"],1),"z":round(x["z"],2)} for x in bwh],
 "strat":strat,"s26":s26r,"s26b":s26b,"plan":plan}
json.dump(DATA,open('bo_data.json','w'),ensure_ascii=False)
print(json.dumps({"dist":dist,"trans":{"p":round(p,4),"p2":round(pb,4)},"bwt_top":sorted([x for x in bwt if x['z'] is not None],key=lambda x:-abs(x['z']))[:3],"strat":[(x['n'],round(x['r']['per'],2) if x['r'] else None) for x in strat],"plan":plan},ensure_ascii=False,indent=1))
