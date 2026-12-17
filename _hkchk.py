# -*- coding: utf-8 -*-
import json, numpy as np
from collections import Counter
from scipy import stats

A = json.load(open('hk_all.json', encoding='utf-8'))
A = [r for r in A if r.get('ns') and r.get('numberList')]
A.sort(key=lambda r: (r['lotteryDate'], r['period']))
print('样本', len(A), A[0]['lotteryDate'], A[-1]['lotteryDate'])

zs, ts, ns, kinds = [], [], [], []
for r in A:
    nl = r['numberList']
    sp = int(r['ns'])
    zs.append(next(x['shengXiao'] for x in nl if int(x['number']) == sp))
    ts.append(sp % 10); ns.append(sp); kinds.append(len({x['shengXiao'] for x in nl}))

Z = ['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
zc = Counter(zs); tc = Counter(ts); nc = Counter(ns); n = len(zs)
print('\n特肖分布 (期望 8.33%):')
for z in Z: print('  %s %5d  %6.2f%%' % (z, zc[z], zc[z]*100/n))
print('  卡方=%.2f df=11 p=%.4f' % stats.chisquare([zc[z] for z in Z]))
print('\n特尾分布 (期望 10%):')
for t in range(10): print('  %d %5d  %6.2f%%' % (t, tc[t], tc[t]*100/n))
print('  卡方=%.2f df=9 p=%.4f' % stats.chisquare([tc[t] for t in range(10)]))
print('\n特码 49 类: 卡方=%.2f df=48 p=%.4f' % stats.chisquare([nc[c] for c in range(1,50)]))
print('  最多 %d 次(%.2f%%) 最少 %d 次(%.2f%%)' % (max(nc.values()),max(nc.values())*100/n,min(nc.values()),min(nc.values())*100/n))
kc = Counter(kinds)
print('\n7 球生肖种类数:')
for k in sorted(kc): print('  %d 种 %5d  %6.2f%%' % (k, kc[k], kc[k]*100/n))
print('  平均 %.2f 种' % (sum(kinds)/n))
