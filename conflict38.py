# -*- coding: utf-8 -*-
"""38 池「冲突裁决」实验。

事实基线（2164 期，dump38 逐期核对）：
  sc 排名前 38 → 88.49%
  生产池（含段配额/段投票）→ 89.83%
  其中 87 期是配额把 sc 前 38 内的真码挤出（A），116 期是配额把 sc 外的真码救回来（B）
  → 若冲突裁决全对，上限 92.85%

做法：每期把「生产池」与「sc 前 38」的差异码组成冲突集，用第二因子把
配额剔掉的码换回池里（k 个），观察全局命中率。只动边界，不动池的主体。
因子方向统一为「小者优先」（与 sc 一致）。
"""
import json
import itertools

H = json.load(open('m38_auto.json', encoding='utf-8'))['hist']
D = json.load(open('/tmp/dump38.json', encoding='utf-8'))
n = len(H)

# 每期：49 码的 sc 与各因子
FEAT = ['tq', 'zq', 'qv', 'd0', 'dh', 'pn', 'hkn', 'last', 'zod']
rows = []
for i in range(n):
    blk = {x['c']: x for x in D[i * 49:(i + 1) * 49]}
    rows.append(dict(
        sp=int(H[i][2]),
        pool=set(int(v) for v in H[i][3].split()),
        r=blk,
        top38=set(sorted(blk, key=lambda c: blk[c]['sc'])[:38]),
    ))

def key_score(row, f, dirn=1):
    """返回 {code: 值}，值越小越优先"""
    d = {}
    for c, x in row['r'].items():
        v = x[f]
        d[c] = v * dirn
    return d

def evaluate(swap_k, factor, dirn=1):
    hits = 0
    changed = 0
    for row in rows:
        pool = set(row['pool'])
        top = row['top38']
        only_sc = top - pool      # 被配额剔掉的码（sc 说可能要开）
        only_pool = pool - top    # 配额加进来但 sc 不看好的码
        sel = set(pool)
        if only_sc and only_pool:
            f = key_score(row, factor, dirn)
            add = sorted(only_sc, key=lambda c: (f[c]))[:swap_k]
            drop = sorted(only_pool, key=lambda c: (-f[c]))[:swap_k]
            m = min(len(add), len(drop))
            if m:
                sel = (sel - set(drop[:m])) | set(add[:m])
                changed += 1
        if row['sp'] in sel:
            hits += 1
    return hits * 100.0 / n, changed

print('基线（生产池） %.2f%%' % (sum(1 for r in rows if r['sp'] in r['pool']) * 100.0 / n))
print('sc 前 38     %.2f%%' % (sum(1 for r in rows if r['sp'] in r['top38']) * 100.0 / n))

best = []
for factor in FEAT:
    for dirn in (1, -1):
        for k in (1, 2, 3):
            rt, ch = evaluate(k, factor, dirn)
            best.append((rt, factor, dirn, k, ch))
best.sort(reverse=True)
print('\n因子 × 方向 × 交换数 前 12：')
for rt, f, dirn, k, ch in best[:12]:
    print('  %-5s dir=%+d k=%d  %.2f%%  触期%d' % (f, dirn, k, rt, ch))
