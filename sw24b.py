# -*- coding: utf-8 -*-
"""继续扫 KQT 高段 + 组合"""
import os,json,subprocess,numpy as np
exec(open('sw24.py',encoding='utf-8').read().split("res=[]")[0])
res=[]
def run(env,label):
    e=dict(os.environ); e.update(env); e['OUT']='/tmp/sw24/o.json'; e['OUTR']='/tmp/sw24/o_r.json'; e['OUTR2']='/tmp/sw24/o_r2.json'
    p=subprocess.run(['/opt/python3.12/bin/python3','gen24_sweep.py'],env=e,capture_output=True,text=True)
    if p.returncode!=0: print('FAIL',label,p.stderr[-200:]); return
    j=json.load(open('/tmp/sw24/o.json',encoding='utf-8'))
    res.append(metrics(j,label))
run({'KQT':'6'},'QT6')
for q in ('7','8','9','10'):
    run({'KQT':q},'QT%s'%q)
print('\n--- 组合 ---')
for comb in [('KQT','6','KK','60'),('KQT','6','KK','120'),('KQT','6','KZD','8'),('KQT','6','KWREP','1.0'),
             ('KQT','7','KK','60'),('KQT','7','KZD','8'),('KQT','6','KQTM','0'),('KQT','8','KK','60'),
             ('KQT','6','KFW','250'),('KQT','6','KFW','400')]:
    run({comb[0]:comb[1],comb[2]:comb[3]},'%s=%s %s=%s'%(comb[0],comb[1],comb[2],comb[3]))
rows=sorted(res,key=lambda x:-x['t7'])
print('\n--- 排序（7尾）---')
for r in rows: print('  %-30s 池 %.2f 近349 %.2f 7尾 %.2f 最差 %.2f'%(r['label'],r['rate'],r['r26'],r['t7'],r['t7min']))
rows2=sorted(res,key=lambda x:-x['t7min'])
print('\n--- 排序（最差块）---')
for r in rows2[:6]: print('  %-30s 池 %.2f 7尾 %.2f 最差 %.2f'%(r['label'],r['rate'],r['t7'],r['t7min']))
