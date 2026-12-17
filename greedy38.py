# -*- coding: utf-8 -*-
"""38码贪心爬山：逐参数试值，按（全窗口为主、最差块不低于基线-0.3）择优"""
import json, os, subprocess, sys
PY_='/opt/python3.12/bin/python3'; TMP='/tmp/m38g.json'
CACHE={}
def run(cfg):
    key=json.dumps(cfg,sort_keys=True)
    if key in CACHE: return CACHE[key]
    env=dict(os.environ); env.update({'OUT':TMP,'STATE_OUT':'/tmp/s38g.json','ROLL_OUT':'/tmp/r38g.json'})
    env.update({k:str(v) for k,v in cfg.items()})
    p=subprocess.run([PY_,'gen38m.py'],env=env,capture_output=True,text=True)
    if p.returncode!=0: print('ERR',cfg,p.stderr[-200:]); return None
    d=json.load(open(TMP,encoding='utf-8')); H=d['hist']; n=len(H)
    hit=[1 if int(H[i][2]) in set(int(v) for v in str(H[i][3]).split()) else 0 for i in range(n)]
    def r(a,b): return sum(hit[a:b])*100.0/(b-a)
    BLO=[(300+round(k*(n-300)/6), 300+round((k+1)*(n-300)/6)) for k in range(6)]
    m=dict(full=r(0,n),h1=r(0,n//2),h2=r(n//2,n),hold=r(n-364,n),y26=r(n-349,n),
           worst=min(r(x,y) for x,y in BLO))
    CACHE[key]=m; return m
GRID={
 'W3':[0.35,0.4,0.45,0.5],
 'PB':[0,0.05,0.1,0.15],
 'PB2':[0,0.05,0.1],
 'H5':[0,0.05,0.1],
 'PWB':[0,0.1,0.2,0.3],
 'WC0':[0.0,0.09,0.2,0.3],
 'WC3':[-0.09,-0.2,-0.3],
 'WN1':[0.2,0.35,0.5],
 'WN5':[0.2,0.35,0.5],
 'WREP':[0.7,0.9,1.1],
 'WN2':[0.4,0.6,0.8],
 'WNP':[0.3,0.45,0.6],
 'HD':[0,0.05,0.1],
 'RCAP':[34,38],
 'MW':[6,10,16],
 'BLK':[30,50,80],
 'NS':[0.9,1.0,1.1],
 'FW':[200,300],
 'QT':[3,4,5],
 'ZD':[7,9],
 'RX':[1,2,3],
}
START={'W1':0.35,'W2':0.25,'W3':0.4,'RCAP':34,'WNP':0.45}
def norm(c):
    if 'W3' in c:
        w3=c['W3']; rest=1.0-w3
        cur=(c.get('W1',0.35), c.get('W2',0.25))
        s=cur[0]+cur[1]
        c['W1']=round(rest*cur[0]/s,3); c['W2']=round(rest*cur[1]/s,3)
    return c
cur=dict(START); best=run(cur)
print('起始 全 %.2f 前 %.2f 后 %.2f 最差 %.2f 留出 %.2f 26 %.2f'%(best['full'],best['h1'],best['h2'],best['worst'],best['hold'],best['y26']))
for knob in sys.argv[1:] or list(GRID):
    vals=GRID.get(knob,[]); improved=False
    for v in vals:
        trial=norm(dict(cur, **{knob:v}))
        if trial==cur: continue
        m=run(trial)
        if not m: continue
        # 判据：全窗口不降且(最差块>=基线-0.3)；或全窗口涨>=0.05 且最差块不降
        if (m['full']>best['full']-1e-9 and m['worst']>=best['worst']-0.31) or (m['full']>=best['full']+0.05 and m['worst']>=best['worst']-0.05):
            cur, best, improved = trial, m, True
            print('  %s=%s → 全 %.2f 前 %.2f 后 %.2f 最差 %.2f 留出 %.2f 26 %.2f'%(knob,v,m['full'],m['h1'],m['h2'],m['worst'],m['hold'],m['y26']))
    if not improved: print('  %s 无改进'%knob)
print('\n最终配置',json.dumps(cur,ensure_ascii=False))
m=run(cur); print('全 %.2f 前 %.2f 后 %.2f 最差 %.2f 留出 %.2f 26 %.2f'%(m['full'],m['h1'],m['h2'],m['worst'],m['hold'],m['y26']))
json.dump(cur,open('best38_cfg.json','w'),ensure_ascii=False)
