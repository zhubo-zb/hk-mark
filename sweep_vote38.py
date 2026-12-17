# -*- coding: utf-8 -*-
"""38 池「段配额投票」超参扫描（此前从未扫过）。
被参数化的位置：genN.py 的 RSKIP 分支里，把三路票源（生肖投位 TOPS['Z']、
港彩头段 HKH、港彩特号 TOPS['HK']）汇聚成段投票时的
  VL = 每路列表长度（原 10）
  VT = 每路取前几段（原 5）
  VE = 权重衰减指数，1/(1+i)^VE（原 1.0）
  VWZ/VWH/VWK = 三路权重（原 1:1:1）
"""
import itertools
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

PY = '/opt/python3.12/bin/python3'
BASE = dict(VL=10, VT=5, VE=1.0, VWZ=1.0, VWH=1.0, VWK=1.0)

def run(tag, env):
    e = dict(os.environ)
    e['PYTHONUTF8'] = '1'
    e.update({k: str(v) for k, v in env.items()})
    e['OUT'] = '/tmp/sw_%s.json' % tag
    e['STATE_OUT'] = '/tmp/sws_%s.json' % tag
    e['ROLL_OUT'] = '/tmp/swr_%s.json' % tag
    p = subprocess.run([PY, 'gen38m.py'], env=e, capture_output=True, text=True, timeout=600)
    if p.returncode != 0:
        return tag, None, (p.stderr or '')[-300:]
    try:
        return tag, json.load(open(e['OUT'], encoding='utf-8'))['meta']['rate'], ''
    except Exception as ex:
        return tag, None, str(ex)

jobs = []
for VL, VT, VE in itertools.product((5, 10, 15, 20), (3, 5, 8, 10), (0.0, 0.5, 1.0, 2.0)):
    jobs.append(('VL%s_VT%s_VE%s' % (VL, VT, VE), dict(BASE, VL=VL, VT=VT, VE=VE)))
for VW in ((1.0, 1.0, 1.0), (0.5, 1.0, 1.0), (1.0, 0.5, 1.0), (1.0, 1.0, 0.5), (1.0, 1.5, 1.0), (1.5, 1.0, 1.0), (1.0, 1.0, 1.5), (2.0, 1.0, 1.0), (1.0, 2.0, 1.0), (1.0, 1.0, 2.0)):
    jobs.append(('VW%s_%s_%s' % VW, dict(BASE, VWZ=VW[0], VWH=VW[1], VWK=VW[2])))

print('共 %d 组，基线 89.83%%' % len(jobs))
res = []
with ThreadPoolExecutor(max_workers=4) as ex:
    for tag, rate, err in ex.map(lambda j: run(*j), jobs):
        if rate is None:
            print('  %-22s 失败 %s' % (tag, err))
        else:
            res.append((rate, tag))
            if rate > 89.83:
                print('  %-22s %.2f%%  ← 超过基线' % (tag, rate))
res.sort(reverse=True)
print('\n前 10：')
for rate, tag in res[:10]:
    print('  %-22s %.2f%%' % (tag, rate))
print('最差 %.2f%%' % res[-1][0])
