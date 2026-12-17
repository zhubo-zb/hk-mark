# -*- coding: utf-8 -*-
"""28 码池旋钮扫描：池命中 + 7尾（24尾池 + 28变体 + 38）双指标"""
import os,json,subprocess,numpy as np,itertools
dr=json.load(open('ao_draws.json',encoding='utf-8')); dr.sort(key=lambda r:(r['date'],r['period']))
N=2164; A=dr[-N:]
M38=json.load(open('m38_auto.json',encoding='utf-8')); M28=json.load(open('m28_auto.json',encoding='utf-8')); M24T=json.load(open('m24_tail.json',encoding='utf-8'))
tails=np.array([int(M38['hist'][i][2])%10 for i in range(N)])
assert sum(1 for i in range(N) if int(M38['hist'][i][2])!=int(A[i]['sp']))==0
def counts(s):
    c=np.zeros(10,dtype=int)
    for v in str(s).split(): c[int(v)%10]+=1
    return c
C38=np.array([counts(M38['hist'][i][3]) for i in range(N)])
C24T=np.array([counts(M24T['hist'][i][3]) for i in range(N)])
def hit_share(s,i,K=7):
    v=sorted(s,reverse=True); th=v[K-1]
    if s[tails[i]]>th: return 1.0
    if s[tails[i]]<th: return 0.0
    above=sum(1 for t in range(10) if s[t]>th); eq=[t for t in range(10) if s[t]==th]
    return (K-above)/float(len(eq))
BLO=[(300+round(k*(N-300)/6), 300+round((k+1)*(N-300)/6)) for k in range(6)]
def ev(f,a0=300,b0=N): return sum(hit_share(f(i),i) for i in range(a0,b0))/(b0-a0)
res=[]
def run(env,label,ovr=True):
    e=dict(os.environ); e.update(env); e['OUT']='/tmp/sw24/s28.json'; e['OUTR']='/tmp/sw24/s28r.json'; e['OUTR2']='/tmp/sw24/s28r2.json'
    p=subprocess.run(['/opt/python3.12/bin/python3','gen28_sweep.py'],env=e,capture_output=True,text=True)
    if p.returncode!=0: print('FAIL',label,p.stderr[-200:]); return None
    j=json.load(open('/tmp/sw24/s28.json',encoding='utf-8'))
    Cv=np.array([counts(j['hist'][i][3]) for i in range(N)])
    f=lambda i: 300*C24T[i]+100*Cv[i]+30*C38[i]
    bl=[ev(f,x,y) for x,y in BLO]
    r=dict(label=label,rate=j['meta']['rate'],r26=j['meta']['rate26'],t7=ev(f)*100,t7min=min(bl)*100,t7hold=ev(f,1500,N)*100)
    res.append(r)
    print('%-26s 池 %.2f%% 近349 %.2f%% | 7尾 %.2f%% 最差块 %.2f%%'%(label,r['rate'],r['r26'],r['t7'],r['t7min']))
    return Cv,j
print('基线 Q40 QT4')
run({},'基线 KK40 QT4')
for q in (3,5,6,7,8,9,10): run({'KQT':str(q)},'QT%d'%q)
for k in (20,30,60,80): run({'KK':str(k)},'KK%d'%k)
for z in (5,6,8,9): run({'KZD':str(z)},'ZD%d'%z)
print('\n--- 组合 ---')
for comb in [('KQT','7','KK','20'),('KQT','7','KK','60'),('KQT','7','KZD','8'),('KQT','8','KK','20'),('KQT','6','KK','20')]:
    run({comb[0]:comb[1],comb[2]:comb[3]},'%s=%s %s=%s'%(comb[0],comb[1],comb[2],comb[3]))
print('\n--- 按 7尾 排序 ---')
for r in sorted(res,key=lambda x:-x['t7'])[:10]:
    print('  %-24s 池 %.2f 7尾 %.2f 最差块 %.2f 留出 %.2f'%(r['label'],r['rate'],r['t7'],r['t7min'],r['t7hold']))
json.dump(res,open('/tmp/sw24/res28.json','w'),ensure_ascii=False)
