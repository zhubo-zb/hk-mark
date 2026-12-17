# -*- coding: utf-8 -*-
"""gen38m 参数扫描器：给定 config 列表，逐次运行并统计四项指标"""
import json, os, subprocess, sys, itertools

PY='/opt/python3.12/bin/python3'
TMP='/tmp/m38s.json'

def metrics(path):
    d=json.load(open(path,encoding='utf-8'))
    H=d['hist']; n=len(H)
    hit=[1 if int(H[i][2]) in set(int(v) for v in str(H[i][3]).split()) else 0 for i in range(n)]
    def rate(a,b): return sum(hit[a:b])*100.0/(b-a) if b>a else 0
    BLO=[(300+round(k*(n-300)/6), 300+round((k+1)*(n-300)/6)) for k in range(6)]
    bl=[rate(x,y) for x,y in BLO]
    return dict(n=n, full=rate(0,n), steady=rate(300,n), worst=min(bl), hold=rate(n-364,n),
                y26=rate(n-349,n))

def run(cfg):
    env=dict(os.environ); env.update({'OUT':TMP,'STATE_OUT':'/tmp/s38s.json','ROLL_OUT':'/tmp/r38s.json'})
    env.update({k:str(v) for k,v in cfg.items()})
    p=subprocess.run([PY,'gen38m.py'],env=env,capture_output=True,text=True,cwd='/home/user/Doubao/chats/38439444654576130')
    if p.returncode!=0:
        print('ERR',cfg,p.stderr[-300:]); return None
    return metrics(TMP)

def show(cfg,m):
    tag=' '.join('%s=%s'%(k,v) for k,v in cfg.items()) or 'BASE'
    print('%-46s 全 %6.2f 稳 %6.2f 最差 %6.2f 留出 %6.2f 26 %6.2f'%(tag,m['full'],m['steady'],m['worst'],m['hold'],m['y26']))

if __name__=='__main__':
    cfgs=json.load(open(sys.argv[1],encoding='utf-8'))
    rows=[]
    for cfg in cfgs:
        m=run(cfg)
        if m: show(cfg,m); rows.append((cfg,m))
    rows.sort(key=lambda r:-r[1]['full'])
    print('\n--- 按全窗口排序前 8 ---')
    for cfg,m in rows[:8]: show(cfg,m)
    rows.sort(key=lambda r:-r[1]['worst'])
    print('\n--- 按最差块排序前 8 ---')
    for cfg,m in rows[:8]: show(cfg,m)
