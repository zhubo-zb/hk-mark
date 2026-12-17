# -*- coding: utf-8 -*-
"""对比候选配置在 前半/后半/留出 的表现"""
import json, os, subprocess
PY_='/opt/python3.12/bin/python3'; TMP='/tmp/m38h.json'
def run(cfg):
    env=dict(os.environ); env.update({'OUT':TMP,'STATE_OUT':'/tmp/s38h.json','ROLL_OUT':'/tmp/r38h.json'})
    env.update({k:str(v) for k,v in cfg.items()})
    p=subprocess.run([PY_,'gen38m.py'],env=env,capture_output=True,text=True)
    d=json.load(open(TMP,encoding='utf-8')); H=d['hist']; n=len(H)
    hit=[1 if int(H[i][2]) in set(int(v) for v in str(H[i][3]).split()) else 0 for i in range(n)]
    def r(a,b): return sum(hit[a:b])*100.0/(b-a)
    return dict(h1=r(0,1082),h2=r(1082,n),full=r(0,n),hold=r(n-364,n))
CFG=[{}, {'W1':0.6,'W2':0,'W3':0.4}, {'W1':0.55,'W2':0,'W3':0.45}, {'W1':0.5,'W2':0,'W3':0.5},
     {'W1':0.35,'W2':0.25,'W3':0.4,'RCAP':34,'WNP':0.45}, {'RCAP':34}, {'WNP':0.45}]
print('%-42s 前半 后半 全窗 留出'%'配置')
for c in CFG:
    m=run(c); print('%-42s %6.2f %6.2f %6.2f %6.2f'%(' '.join('%s=%s'%(k,v) for k,v in c.items()) or 'BASE', m['h1'],m['h2'],m['full'],m['hold']))
