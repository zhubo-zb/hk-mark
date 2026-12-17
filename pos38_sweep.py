# -*- coding: utf-8 -*-
"""38 池：按 pos 分档的配额扫描（pos>=3 期信息更弱，试单独放宽/收紧段配额）"""
import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor

PY = '/opt/python3.12/bin/python3'

def run(k, v):
    e = dict(os.environ)
    e['PYTHONUTF8'] = '1'
    tag = '%s_%s' % (k, v)
    e['OUT'] = '/tmp/pos_%s.json' % tag
    e['STATE_OUT'] = '/tmp/poss_%s.json' % tag
    e['ROLL_OUT'] = '/tmp/posr_%s.json' % tag
    if k == 'RCAP3':
        e['RCAP3'] = str(v)
    else:
        e['RX3'] = str(v)
    p = subprocess.run([PY, 'gen38m.py'], env=e, capture_output=True, text=True, timeout=600)
    if p.returncode:
        return k, v, None, (p.stderr or '')[-200:]
    return k, v, json.load(open(e['OUT'], encoding='utf-8'))['meta']['rate'], ''

jobs = [('RCAP3', v) for v in (20, 22, 26, 28, 30, 32, 34, 36, 38)] + \
       [('RX3', v) for v in (1, 2, 4, 6, 8, 10, 12)]
res = []
with ThreadPoolExecutor(max_workers=4) as ex:
    for k, v, r, err in ex.map(lambda j: run(*j), jobs):
        if r is None:
            print('  %-6s %-3s ERR %s' % (k, v, err))
        else:
            print('  %-6s %-3s %.2f%%%s' % (k, v, r, '  ← 超过基线' if r > 89.83 else ''))
            res.append((r, k, v))
res.sort(reverse=True)
print('\n前三：', res[:3], '\n基线 89.83%')
