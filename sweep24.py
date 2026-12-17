# -*- coding: utf-8 -*-
import json,os,subprocess
PY_='/opt/python3.12/bin/python3'
ROOT='/home/user/Doubao/chats/38439444654576130'
def run(cfg,i=0):
    env=dict(os.environ); env.update({'OUT':'/tmp/s24.json','OUTR':'/tmp/rs24.json','OUTR2':'/tmp/rl24.json'})
    env.update({k:str(v) for k,v in cfg.items()})
    p=subprocess.run([PY_,'gen24_sweep.py'],env=env,capture_output=True,text=True,cwd=ROOT)
    if p.returncode: return None
    d=json.load(open('/tmp/s24.json',encoding='utf-8'))
    H=d['hist']; n=len(H)
    hit=[1 if int(H[k][2]) in set(int(v) for v in str(H[k][3]).split()) else 0 for k in range(n)]
    f=lambda a,b: sum(hit[a:b])*100.0/(b-a)
    B6=[(300+round(j*(n-300)/6),300+round((j+1)*(n-300)/6)) for j in range(6)]
    return dict(rate=d['meta']['rate'],r26=d['meta']['rate26'],h1=f(0,n//2),h2=f(n//2,n),worst=min(f(x,y) for x,y in B6),hold=f(n-364,n))
tests=[{}]
for k in ('KRCAP',):
    for v in (30,34,42): tests.append({k:v})
for k,vs in (('KK',(60,100,140)),('KFW',(200,400)),('KBURN',(200,400)),('KWREP',(0.7,1.0)),('KQT',(3,5)),('KZD',(6,8)),('KQTM',(0,2))):
    for v in vs: tests.append({k:v})
for t in tests:
    r=run(t)
    if r: print('%-20s 全%6.2f 26:%6.2f 前%6.2f 后%6.2f 最差%6.2f 留出%6.2f'%(' '.join('%s=%s'%kv for kv in t.items()) or 'BASE',r['rate'],r['r26'],r['h1'],r['h2'],r['worst'],r['hold']))
