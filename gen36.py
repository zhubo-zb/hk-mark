import json
from bisect import bisect_left
from collections import Counter
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
def hd(x):
    if x<=0: return 0
    while x>49: x//=10
    return x//10
def codes(hs): return sum(9 if x==0 else 10 for x in hs)
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date'])
    hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]['sp']
    for j in range(lo,hi):
        r=ao[j]; a=r['sp']
        S=hd(2*h); D=0; V=1; M=hd(h*h)
        rows.append(dict(d=r['date'],p=r['period'],h=h,a=a,gh=h//10,ah=a//10,
                         pos=min(j-lo+1,6),S=S,D=D,V=V,M=M,U={S,D,V,M}))
print('覆盖期数',len(rows),'窗口',len(hk))
print('h=11 四指令 ->', {k:rows[0][k] for k in 'SDVM'} if rows[0]['h']==11 else '')
# 当期 h=11 示例
for k in 'SDVM':
    pass
def ev(rr,Ukey):
    n=len(rr); hit=sum(1 for r in rr if r['ah'] in r[Ukey]); k=sum(codes(r[Ukey]) for r in rr)
    mk=k/n; hr=100.0*hit/n; net=hit*47-n
    return dict(n=n,hit=hit,hr=hr,k=round(mk,2),net=net,base=round(100.0*mk/49,2),be=round(100.0*mk/47,2))
def monthly(rr,Ukey):
    from collections import defaultdict
    m=defaultdict(lambda:[0,0])
    for r in rr:
        k=r['d'][:7]; m[k][1]+=1
        if r['ah'] in r[Ukey]: m[k][0]+=1
    errs=[v[1]-v[0] for v in m.values()]; nets=[v[0]*47-v[1]*sum(0 for _ in [0]) for v in m.values()]
    nets=[v[0]*47*1 for v in m.values()]
    return len(m),sum(errs)/len(m),sum(1 for e,j in zip(errs,m.values()) if e>j[1]/2)
def runstat(rr,Ukey):
    err=[];cur=0;wc=[];w=0
    for r in rr:
        if r['ah'] in r[Ukey]:
            if cur: err.append(cur);cur=0
            w+=1
        else:
            if w: wc.append(w);w=0
            cur+=1
    if cur: err.append(cur)
    if w: wc.append(w)
    return max(err),round(sum(err)/len(err),2),max(wc)
# 用"U"这个 key 名：rows 里是 set，不带 key。改：加字段 U4 表示 set，ev 里判断 r['ah'] in r[Ukey]
for r in rows: r['U4']=r['U']
U4=ev(rows,'U4'); print('并集四指令',U4,'连错',runstat(rows,'U4'))
# 单品
for k,nm in [('S','和'),('D','差'),('V','商'),('M','积')]:
    rr=[dict(ah=r['ah'],S={r['S']},D={r['D']},V={r['V']},M={r['M']},d=r['d'],pos=r['pos'],gh=r['gh']) for r in rows]
    e=ev(rr,k); print(nm,'单买 码%.2f 命中%.2f%% 净%+d 基线%.2f 保本%.2f'%(e['k'],e['hr'],e['net'],e['base'],e['be']))
# 训练/验证
cut=int(len(rows)*0.6); tr=rows[:cut]; va=rows[cut:]
print('训练',ev(tr,'U4'),'验证',ev(va,'U4'))
# 两指令优化（按 pos 在训练段选 top2）
iop={}
for p in range(1,7):
    rp=[r for r in tr if r['pos']==p]
    sc={k:sum(1 for r in rp if r['ah']==r[k])/len(rp) for k in 'SDVM'}
    top2=sorted(sc,key=lambda k:-sc[k])[:2]
    iop[p]=top2
    print('pos%d 训练命中率'%p,{k:round(100*sc[k],1) for k in 'SDVM'},'-> top2',top2)
def U2(r): return {r[k] for k in iop[r['pos']]}
for r in rows: r['U2']=U2(r)
print('验证段 top2',ev(va,'U2'),'全样本',ev(rows,'U2'),'连错',runstat(rows,'U2'))
json.dump(dict(rows=len(rows),u4=U4,u4_rs=runstat(rows,'U4'),tr=ev(tr,'U4'),va=ev(va,'U4'),
               u2_all=ev(rows,'U2'),u2_va=ev(va,'U2'),u2_rs=runstat(rows,'U2'),iop=iop),
          open('p30.json','w'),ensure_ascii=False,default=int)
print('saved p30')
print('h=11 号集: 头',sorted({hd(22),0,1,hd(121)}),'=01-29 共29码')
