# -*- coding: utf-8 -*-
"""24 码池的结构止损实验（后处理，不改 24 引擎本身）：
基线 = m24_auto.json 的 24 码；候补分数用 38 池引擎的 sc（dump38）。
变体：
  SEG K   每段至少 K 个码（从多码段挪出 sc 最差码，补入该段 sc 最好码）
  TAIL K  至少覆盖 K 个尾
  ZOD     强制包含与「最近一期港彩特码同生肖」的码（先补后踢）
打分：命中率（2164 期口径，与生产同）
"""
import json
import collections
import os
import sys

M24 = json.load(open('m24_auto.json', encoding='utf-8'))['hist']
D = json.load(open('/tmp/dump38.json', encoding='utf-8'))
T = len(D) // 49
BLK = [D[i * 49:(i + 1) * 49] for i in range(T)]
REC = json.load(open('recs28_state.json', encoding='utf-8'))
HS = {(r['d'], r['p']): r['hs'] for r in REC}

n = min(len(M24), T)
# 校验对齐
bad = sum(1 for i in range(n) if int(BLK[i][0]['p']) != int(M24[i][1]))
print('期号对齐不一致', bad, '/', n)

SC = [{x['c']: x['sc'] for x in BLK[i]} for i in range(T)]
SEG = {x['c']: x['seg'] for x in BLK[0]}
ZOD = [{x['c']: x['zod'] for x in BLK[i]} for i in range(T)]

def segof(c):
    return 4 if c >= 40 else (c - 1) // 10

def segsel(c):
    return 4 if c >= 40 else (c - 1) // 10

def sel_base(i):
    return [int(v) for v in M24[i][3].split()]

def balance_seg(sel, sc, K):
    s = list(sel)
    for _ in range(12):
        cnt = collections.Counter(segof(c) for c in s)
        short = [g for g in range(5) if cnt.get(g, 0) < K]
        if not short:
            break
        g = short[0]
        # 补：该段 sc 最好的码
        cand = sorted([c for c in range(1, 50) if segof(c) == g and c not in s], key=lambda c: -sc[c])
        if not cand:
            break
        add = cand[0]
        # 踢：码数最多的段里 sc 最差的码
        over = max(range(5), key=lambda x: cnt.get(x, 0))
        pool_over = [c for c in s if segof(c) == over]
        if not pool_over:
            break
        drop = min(pool_over, key=lambda c: sc[c])
        s.remove(drop)
        s.append(add)
    return s

def balance_tail(sel, sc, K):
    s = list(sel)
    for _ in range(6):
        tails = set(c % 10 for c in s)
        if len(tails) >= K:
            break
        miss = [t for t in range(10) if t not in tails]
        t0 = miss[0]
        cand = sorted([c for c in range(1, 50) if c % 10 == t0 and c not in s], key=lambda c: -sc[c])
        if not cand:
            break
        drop = min(s, key=lambda c: sc[c])
        s.remove(drop)
        s.append(cand[0])
    return s

def with_zod(sel, sc, zod, hs):
    if not hs:
        return sel
    z = None
    s = list(sel)
    # 用号码生肖映射反查：与 hs 同生肖的码（zod 数值相等即同生肖）
    zt = zod.get(hs)
    want = [c for c in range(1, 50) if zod.get(c) == zt and c not in s]
    if not want:
        return s
    # 最多补 2 个
    for c in sorted(want, key=lambda c: -sc[c])[:2]:
        drop = min(s, key=lambda x: sc[x])
        s.remove(drop)
        s.append(c)
    return s

def rate(fn, K=None):
    h = 0
    tot = 0
    for i in range(n):
        sel = fn(i)
        if int(M24[i][2]) in set(sel):
            h += 1
        tot += 1
    return h * 100.0 / tot

print('基线 %.2f%%' % rate(lambda i: sel_base(i)))
for K in (2, 3, 4):
    print('SEG>=%d %.2f%%' % (K, rate(lambda i, K=K: balance_seg(sel_base(i), SC[i], K))))
for K in (9, 10):
    print('TAIL>=%d %.2f%%' % (K, rate(lambda i, K=K: balance_tail(sel_base(i), SC[i], K))))
print('ZOD    %.2f%%' % rate(lambda i: with_zod(sel_base(i), SC[i], ZOD[i], HS.get((M24[i][0], int(M24[i][1]))))))
print('SEG3+ZOD %.2f%%' % rate(lambda i: with_zod(balance_seg(sel_base(i), SC[i], 3), SC[i], ZOD[i], HS.get((M24[i][0], int(M24[i][1]))))))
