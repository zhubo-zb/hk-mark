# -*- coding: utf-8 -*-
"""共识分层：给 38 池内每个码标注「同时属于几个池」，
并统计各层的真实开出率（历史），供页面展示。
输出 cons.json：
  {p, lv:{code:3|2|1}, grouped:{3:[codes],2:[],1:[]},
   stat:{3:{cnt,hit,pct},2:{},1:{}}, recent30:{...}, note}
"""
import json
from collections import defaultdict

M38 = json.load(open('m38_auto.json', encoding='utf-8'))
M28 = json.load(open('m28_auto.json', encoding='utf-8'))
M24 = json.load(open('m24_auto.json', encoding='utf-8'))
H38, H28, H24 = M38['hist'], M28['hist'], M24['hist']
n = min(len(H38), len(H28), len(H24))

def toset(s):
    return set(int(v) for v in str(s).split())

# 历史：码次级纯度
acc = {3: [0, 0], 2: [0, 0], 1: [0, 0]}
acc30 = {3: [0, 0], 2: [0, 0], 1: [0, 0]}
per_level = []
for i in range(n):
    p38 = toset(H38[i][3]); p28 = toset(H28[i][3]); p24 = toset(H24[i][3])
    spy = int(H38[i][2])
    lv = {}
    for c in p38:
        level = 1 + (1 if c in p28 else 0) + (1 if c in p24 else 0)
        lv[c] = level
        acc[level][0] += 1
        acc[level][1] += 1 if c == spy else 0
        if i >= n - 30:
            acc30[level][0] += 1
            acc30[level][1] += 1 if c == spy else 0
    per_level.append((i, lv, spy))

def fmt(d):
    out = {}
    for k in (3, 2, 1):
        c, h = d[k]
        out[k] = dict(cnt=c, hit=h, pct=round(h * 100.0 / c, 2) if c else 0.0)
    return out

# 当期（待开期）
p = int(M38['meta']['pend_p'])
q38 = toset(M38['next'][str(p)] if str(p) in M38['next'] else M38['next'])
q28 = toset(M28['next'][str(p)] if str(p) in M28['next'] else M28['next'])
q24 = toset(M24['next'][str(p)] if str(p) in M24['next'] else M24['next'])
lvc = {}
for c in sorted(q38):
    lvc[c] = 1 + (1 if c in q28 else 0) + (1 if c in q24 else 0)

grouped = {3: [], 2: [], 1: []}
for c, v in lvc.items():
    grouped[v].append(c)

# 每层的"每期平均码数"（用于解释覆盖率）
avg_cnt = {k: round(acc[k][0] / n, 2) for k in (3, 2, 1)}

out = dict(
    p=p,
    lv={str(c): v for c, v in lvc.items()},
    grouped={str(k): v for k, v in grouped.items()},
    stat=fmt(acc),
    recent30=fmt(acc30),
    avg_cnt={str(k): v for k, v in avg_cnt.items()},
    n=n,
    note='三池共识=同时在 38/28/24 池；两池=38+28 不含 24；仅38=只在 38 池',
)
json.dump(out, open('cons.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('期', p, '分层：3 级', len(grouped[3]), '个 / 2 级', len(grouped[2]), '个 / 1 级', len(grouped[1]), '个')
for k in (3, 2, 1):
    a = acc[k]
    b = acc30[k]
    print('  层%d  全史 %5d/%5d = %5.2f%%   近30期 %3d/%3d = %5.2f%%   均 %s 个/期'
          % (k, a[1], a[0], a[1] * 100.0 / a[0], b[1], b[0], (b[1] * 100.0 / b[0]) if b[0] else 0,
             avg_cnt[k]))
print('  ★三池共识:', ' '.join('%02d' % c for c in grouped[3]))
print('  ○两池    :', ' '.join('%02d' % c for c in grouped[2]))
print('  ·仅38池  :', ' '.join('%02d' % c for c in grouped[1]))
