# -*- coding: utf-8 -*-
"""38 码池旋钮扫描（gen38m/genN）：池命中 + 7尾（24尾池/28尾池/38变体）"""
import os,json,subprocess,numpy as np,itertools
dr=json.load(open('ao_draws.json',encoding='utf-8')); dr.sort(key=lambda r:(r['date'],r['period']))
N=2164; A=dr[-N:]
M38=json.load(open('m38_auto.json',encoding='utf-8'))
tails=np.array([int(M38['hist'][i][2])%10 for i in range(N)])
def counts(s):
    c=np.zeros(10,dtype=int)
    for v in str(s).split(): c[int(v)%10]+=1
    return c
C24T=np.array([counts(json.load(open('m24_tail.json',encoding='utf-8'))['hist'][i][3]) for i in range(N)])
C28T=np.array([counts(json.load(open('m28_tail.json',encoding='utf-8'))['hist'][i][3]) for i in range(N)])
def hit_share(s,i,K=7):
    v=sorted(s,reverse=True); th=v[K-1]
    if s[tails[i]]>th: return 1.0
    if s[tails[i]]<th: return 0.0
    above=sum(1 for t in range(10) if s[t]>th); eq=[t for t in range(10) if s[t]==th]
    return (K-above)/float(len(eq))
BLO=[(300+round(k*(N-300)/6), 300+round((k+1)*(N-300)/6)) for k in range(6)]
def ev(f,a0=300,b0=N): return sum(hit_share(f(i),i) for i in range(a0,b0))/(b0-a0)
res=[]
def run(env,label):
    e=dict(os.environ); e.update(env); e['OUT']='/tmp/sw24/g38.json'; e['STATE_OUT']='/tmp/sw24/g38s.json'; e['ROLL_OUT']='/tmp/sw24/g38r.json'
    p=subprocess.run(['/opt/python3.12/bin/python3','gen38m.py'],env=e,capture_output=True,text=True)
    if p.returncode!=0: print('FAIL',label,p.stderr[-200:]); return None
    j=json.load(open('/tmp/sw24/g38.json',encoding='utf-8'))
    Cv=np.array([counts(j['hist'][i][3]) for i in range(N)])
    f=lambda i: 300*C24T[i]+150*C28T[i]+30*Cv[i]
    bl=[ev(f,x,y) for x,y in BLO]
    r=dict(label=label,rate=j['meta']['rate'],r26=j['meta']['rate26'],t7=ev(f)*100,t7min=min(bl)*100,t7hold=ev(f,1500,N)*100)
    res.append(r); print('%-22s 池 %.2f%% 近349 %.2f%% | 7尾 %.2f%% 最差 %.2f%% 留出 %.2f%%'%(label,r['rate'],r['r26'],r['t7'],r['t7min'],r['t7hold']))
    return Cv
print('基线（生产参数 QT4）')
run({},'基线')
for q in (3,5,6,7,8): run({'QT':str(q)},'QT%s'%q)
for z in (5,6,8,9): run({'ZD':str(z)},'ZD%s'%z)
for k in (20,60,80): run({'KS':str(k)},'KS%s'%k)
for ns in (0.70,1.15,1.30): run({'NS':str(ns)},'NS%s'%ns)
for r in (0.5,1.2,2.5,3.0): run({'RT2':str(r)},'RT2=%s'%r)
for rc in (34,42): run({'RCAP':str(rc)},'RCAP%s'%rc)
print('\n--- 按 7尾 排序 ---')
for r in sorted(res,key=lambda x:-x['t7'])[:10]:
    print('  %-20s 池 %.2f 7尾 %.2f 最差 %.2f 留出 %.2f'%(r['label'],r['rate'],r['t7'],r['t7min'],r['t7hold']))
json.dump(res,open('/tmp/sw24/res38.json','w'),ensure_ascii=False)
