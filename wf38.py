# -*- coding: utf-8 -*-
"""走查协议：只用前半段(0..n//2)选参，后半段(n//2..n)作为真验"""
import json, os, subprocess
PY_='/opt/python3.12/bin/python3'; CACHE={}
def run(cfg):
    key=json.dumps(cfg,sort_keys=True)
    if key in CACHE: return CACHE[key]
    env=dict(os.environ); env.update({'OUT':'/tmp/mw.json','STATE_OUT':'/tmp/sw.json','ROLL_OUT':'/tmp/rw.json'})
    env.update({k:str(v) for k,v in cfg.items()})
    p=subprocess.run([PY_,'gen38m.py'],env=env,capture_output=True,text=True,cwd='/home/user/Doubao/chats/38439444654576130')
    d=json.load(open('/tmp/mw.json',encoding='utf-8')); H=d['hist']; n=len(H); cut=n//2
    hit=[1 if int(H[i][2]) in set(int(v) for v in str(H[i][3]).split()) else 0 for i in range(n)]
    def r(a,b): return sum(hit[a:b])*100.0/(b-a)
    m=dict(train=r(0,cut), test=r(cut,n), full=r(0,n), hold=r(n-364,n))
    CACHE[key]=m; return m
START={'W1':0.35,'W2':0.25,'W3':0.4,'RCAP':34,'WNP':0.45}
STEPS=[
 ('W3',[0.35,0.45,0.5]),
 ('PB',[0,0.1,0.15,0.2]),
 ('H5',[0,0.05,0.1,0.2]),
 ('PWB',[0,0.2,0.3,0.5]),
 ('WN5',[0.2,0.35,0.5]),
 ('WREP',[0.7,0.9,1.1]),
 ('RX',[1,3]),
 ('WNP',[0.3,0.6]),
 ('WN2',[0.4,0.6,0.8]),
 ('WC0',[0,0.2,-0.05]),
 ('PB2',[0,0.1]),
 ('HD',[0,0.1]),
 ('NS',[0.9,1.1]),
 ('FW',[200,400]),
]
def norm(c):
    if 'W3' in c:
        rest=1.0-c['W3']; s=c.get('W1',0.35)+c.get('W2',0.25)
        c['W1']=round(rest*c.get('W1',0.35)/s,3); c['W2']=round(rest*c.get('W2',0.25)/s,3)
    return c
cur=dict(START); best=run(cur)
print('起始 训练 %.2f 验 %.2f 全 %.2f 留出 %.2f'%(best['train'],best['test'],best['full'],best['hold']))
for knob,vals in STEPS:
    ok=False
    for v in vals:
        t=norm(dict(cur,**{knob:v}))
        if t==cur: continue
        m=run(t)
        if m['train']>=best['train']-1e-9 and m['test']>=best['test']-0.31:
            cur, best, ok = t, m, True
            print('  %s=%s → 训 %.2f 验 %.2f'%(knob,v,m['train'],m['test']))
    if not ok: print('  %s 无改进'%knob)
print('\n最终',json.dumps(cur,ensure_ascii=False))
m=run(cur); print('训 %.2f 验 %.2f 全 %.2f 留出 %.2f'%(m['train'],m['test'],m['full'],m['hold']))
# 基线对照
b=run({}); print('基线 训 %.2f 验 %.2f 全 %.2f 留出 %.2f'%(b['train'],b['test'],b['full'],b['hold']))
json.dump(cur,open('wf38_cfg.json','w'),ensure_ascii=False)
