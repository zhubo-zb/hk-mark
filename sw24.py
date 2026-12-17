# -*- coding: utf-8 -*-
"""24 码池参数扫描：池命中 + 7尾(300/100/30 层权) 双指标"""
import os,json,subprocess,sys,itertools,numpy as np
dr=json.load(open('ao_draws.json',encoding='utf-8')); dr.sort(key=lambda r:(r['date'],r['period']))
M={k:json.load(open(f,encoding='utf-8')) for k,f in (('38','m38_auto.json'),('28','m28_auto.json'))}
tails_by_spec=None
def tails_of(hist,a):
    N=len(hist); sub=a[-N:]
    assert N<=len(a)
    return np.array([int(h[2])%10 for h in hist]), sub
BLO=[(300+round(k*(2164-300)/6), 300+round((k+1)*(2164-300)/6)) for k in range(6)]
def counts(poolstr):
    c=np.zeros(10,dtype=int)
    for v in str(poolstr).split(): c[int(v)%10]+=1
    return c
C28={}; C38={}
def prep():
    for k,st in (('28',C28),('38',C38)):
        h=M[k]['hist']; N=len(h)
        for i in range(N): st[i]=counts(h[i][3])
prep()
C28=np.array([C28[i] for i in range(2164)]); C38=np.array([C38[i] for i in range(2164)])
h38=M['38']['hist']; A=dr[-2164:]
tails=np.array([int(h38[i][2])%10 for i in range(2164)])
def hit_share(s,i,K=7):
    v=sorted(s,reverse=True); th=v[K-1]
    if s[tails[i]]>th: return 1.0
    if s[tails[i]]<th: return 0.0
    above=sum(1 for t in range(10) if s[t]>th); eq=[t for t in range(10) if s[t]==th]
    return (K-above)/float(len(eq))
def metrics(j,label):
    h=j['hist']; N=len(h)
    rate=j['meta']['rate']; r26=j['meta']['rate26']
    assert N==2164
    C24=np.array([counts(h[i][3]) for i in range(N)])
    s=[sum(hit_share(300*C24[i]+100*C28[i]+30*C38[i]+0.0,i) for i in range(b1,b2))/(b2-b1) for b1,b2 in BLO]
    ht=sum(hit_share(300*C24[i]+100*C28[i]+30*C38[i]+0.0,i) for i in range(300,N))/(N-300)
    print('%-44s 池 %.2f%% (近 349 期 %.2f%%) | 7尾 %.2f%% 最差块 %.2f%%'%(label,rate,r26,ht*100,min(s)*100))
    return dict(label=label,rate=rate,r26=r26,t7=ht*100,t7min=min(s)*100,cfg=label)
res=[]
def run(env,label):
    e=dict(os.environ); e.update(env); e['OUT']='/tmp/sw24/o.json'; e['OUTR']='/tmp/sw24/o_r.json'; e['OUTR2']='/tmp/sw24/o_r2.json'
    p=subprocess.run(['/opt/python3.12/bin/python3','gen24_sweep.py'],env=e,capture_output=True,text=True)
    if p.returncode!=0:
        print('FAIL',label,p.stderr[-300:]); return None
    j=json.load(open('/tmp/sw24/o.json',encoding='utf-8'))
    m=metrics(j,label); res.append(m); return m
run({},'基线 K100 FW300 CAP24 QT4 ZD7 RC38')
print('\n--- 单维扫描 ---')
for k,v in (('KK',[60,80,120,150,200]),('KFW',[200,250,400,500]),('KQT',[3,5,6]),('KZD',[5,6,8,9]),('KRCAP',[34,42,45]),('KWREP',[0.6,0.75,1.0]),('KQTM',[0,2])):
    for val in v: run({k:str(val)},'%s=%s'%(k,val))
rows=sorted(res,key=lambda x:-x['t7'])
print('\n--- 按 7尾 排序前 8 ---')
seen=set()
for r in rows[:8]: print('  %-40s 池 %.2f 7尾 %.2f 最差块 %.2f'%(r['label'],r['rate'],r['t7'],r['t7min']))
json.dump(res,open('/tmp/sw24/res_single.json','w'),ensure_ascii=False)
