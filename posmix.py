# -*- coding: utf-8 -*-
"""按 pos 分组：各构造在 pos1/pos2/... 上的命中率，并试验混合池"""
import json, os, subprocess, itertools
PY_='/opt/python3.12/bin/python3'
ROOT='/home/user/Doubao/chats/38439444654576130'
B={'W1':0.35,'W2':0.25,'W3':0.40,'RCAP':34,'RX':1,'WNP':0.45,'PB':0.15,'PB2':0.10,'H5':0.10,
   'PWB':0.30,'WN5':0.35,'WREP':0.90,'NE1':5,'NETH':13}
CFG={
 'A':dict(B),
 'B':dict(B,NE1=4),
 'C':dict(B,NE1=6),
 'D':dict(B,RCAP=38,RX=2),
 'E':dict(B,SEGMUL=1.2),
 'F':dict(B,W3=0.50,W1=0.30),
 'G':dict(B,QT=5,ZD=9),
 'H':dict(B,RCAP=30,RX=3),
}
def run(cfg,tag):
    env=dict(os.environ); env.update({'OUT':'/tmp/pm_%s.json'%tag,'STATE_OUT':'/tmp/ps_%s.json'%tag,'ROLL_OUT':'/tmp/pr_%s.json'%tag})
    env.update({k:str(v) for k,v in cfg.items()})
    p=subprocess.run([PY_,'gen38m.py'],env=env,capture_output=True,text=True,cwd=ROOT)
    if p.returncode: print('ERR',tag,p.stderr[-200:]); return None
    d=json.load(open('/tmp/pm_%s.json'%tag,encoding='utf-8'))
    return {int(h[1]):set(int(v) for v in str(h[3]).split()) for h in d['hist']}, d['hist']
res={}
for t,c in CFG.items():
    r=run(c,t); res[t]=r
    if r: print(t,'ok',len(r[0]))
