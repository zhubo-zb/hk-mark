# -*- coding: utf-8 -*-
"""28 池参数扫描（gen28_sweep.py）"""
import json, os, subprocess, sys
PY_='/opt/python3.12/bin/python3'
def run(cfg):
    env=dict(os.environ); env.update({'OUT':'/tmp/m28s.json','OUTR':'/tmp/r28s.json','OUTR2':'/tmp/rl28s.json'})
    env.update({k:str(v) for k,v in cfg.items()})
    p=subprocess.run([PY_,'gen28_sweep.py'],env=env,capture_output=True,text=True,
                     cwd='/home/user/Doubao/chats/38439444654576130')
    if p.returncode!=0: print('ERR',cfg,p.stderr[-300:]); return None
    d=json.load(open('/tmp/m28s.json',encoding='utf-8')); H=d['hist']; n=len(H)
    hit=[1 if int(H[i][2]) in set(int(v) for v in str(H[i][3]).split()) else 0 for i in range(n)]
    def r(a,b): return sum(hit[a:b])*100.0/(b-a)
    BLO=[(300+round(k*(n-300)/6), 300+round((k+1)*(n-300)/6)) for k in range(6)]
    return dict(meta=d['meta']['rate'],meta26=d['meta']['rate26'],full=r(0,n),h1=r(0,n//2),h2=r(n//2,n),
                worst=min(r(x,y) for x,y in BLO),hold=r(n-364,n))
if __name__=='__main__':
    cfgs=json.load(open(sys.argv[1],encoding='utf-8'))
    rows=[]
    for cfg in cfgs:
        m=run(cfg)
        if m:
            print('%-38s 官方 %6.2f 26 %6.2f | 前 %6.2f 后 %6.2f 最差 %6.2f 留出 %6.2f'%(
                ' '.join('%s=%s'%(k,v) for k,v in cfg.items()) or 'BASE', m['meta'],m['meta26'],m['h1'],m['h2'],m['worst'],m['hold']))
            rows.append((cfg,m))
    rows.sort(key=lambda x:-x[1]['meta'])
    print('\n前5:',[(r[0],r[1]['meta']) for r in rows[:5]])
