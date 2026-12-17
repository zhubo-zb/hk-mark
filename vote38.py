# -*- coding: utf-8 -*-
"""多构造池投票：生成若干异构池 → 投票+打分补位 → 评估"""
import json, os, subprocess, itertools, numpy as np
PY_='/opt/python3.12/bin/python3'
B={'W1':0.35,'W2':0.25,'W3':0.4,'RCAP':34,'WNP':0.45,'PB':0.15,'PB2':0.1,'H5':0.1,'PWB':0.3,'WN5':0.35,'WREP':0.9,'RX':1,'NE1':5}
VAR={
 'A':dict(B),
 'B':dict(B,NE1=4),
 'C':dict(B,NE1=6),
 'D':dict(B,RCAP=38,RX=2),
 'E':dict(B,SEGMUL=1.2),
 'F':dict(B,W3=0.5,W1=0.3,W2=0.2),
 'G':dict(B,QT=5,ZD=9),
 'H':dict(B,RCAP=30,RX=3),
}
pools={}; metas={}
for nm,cfg in VAR.items():
    out='/tmp/vt_%s.json'%nm
    env=dict(os.environ); env.update({'OUT':out,'STATE_OUT':'/tmp/st_%s.json'%nm,'ROLL_OUT':'/tmp/rt_%s.json'%nm})
    env.update({k:str(v) for k,v in cfg.items()})
    subprocess.run([PY_,'gen38m.py'],env=env,capture_output=True,text=True)
    d=json.load(open(out,encoding='utf-8')); H=d['hist']
    metas[nm]=d['meta']['rate']
    pools[nm]=[set(int(v) for v in str(H[i][3]).split()) for i in range(len(H))]
print('单池率:',metas)
n=len(pools['A'])
base=json.load(open('/tmp/vt_A.json',encoding='utf-8'))['hist']
sp=[int(base[i][2]) for i in range(n)]
peri=[int(base[i][1]) for i in range(n)]
DU=json.load(open('/tmp/dump38.json')); sc={}
for r in DU: sc[(r['p'],r['c'])]=r['sc']
def build(names,thr,fill_by='sc'):
    sel=[]
    for i in range(n):
        cnt={}
        for nm in names:
            for c in pools[nm][i]: cnt[c]=cnt.get(c,0)+1
        S={c for c in cnt if cnt[c]>=thr}
        if len(S)<38:
            rest=[c for c in range(1,50) if c not in S]
            if fill_by=='sc':
                rest.sort(key=lambda c:-sc.get((peri[i],c),-9))
            elif fill_by=='vote':
                rest.sort(key=lambda c:(-cnt.get(c,0),-sc.get((peri[i],c),-9)))
            S|=set(rest[:38-len(S)])
        elif len(S)>38:
            S=set(sorted(S,key=lambda c:(-cnt.get(c,0),-sc.get((peri[i],c),-9)))[:38])
        sel.append(S)
    return sel
def rate(sel,a0=300,a1=None):
    a1=a1 or n; return sum(1 for i in range(a0,a1) if sp[i] in sel[i])*100.0/(a1-a0)
BLO=[(300+round(k*(n-300)/6), 300+round((k+1)*(n-300)/6)) for k in range(6)]
def rep(tag,sel):
    bl=[rate(sel,x,y) for x,y in BLO]
    print('%-30s 全 %6.2f 最差 %6.2f 留出 %6.2f 前段 %6.2f 后段 %6.2f'%(tag,rate(sel),min(bl),rate(sel,n-364,n),rate(sel,300,1082),rate(sel,1082,n)))
for nm in VAR: rep('单 '+nm,pools[nm])
combos={
 'AB':['A','B'],'AC':['A','C'],'AD':['A','D'],'AE':['A','E'],'AG':['A','G'],
 'ABE':['A','B','E'],'ABC':['A','B','C'],'ABCD':['A','B','C','D'],
 'ABCDE':['A','B','C','D','E'],'ALL':list(VAR),
}
for tag,names in combos.items():
    for thr in (2,3):
        rep('%s≥%d'%(tag,thr), build(names,thr))
