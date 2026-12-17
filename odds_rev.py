# -*- coding: utf-8 -*-
import json, numpy as np

kmap = json.load(open('kmap.json'))['mo_hist.json']
c3 = json.load(open('coldev3.json'))['tab']
c4 = json.load(open('coldev4.json'))

ODDS = [40, 42, 43, 45, 46, 47]

def be(k, r): return k / r

rows_full = []
for k in (8, 12, 16, 20, 24, 28, 32, 36):
    r = kmap[str(k)]['rate']; kk = k
    rows_full.append(dict(k=kk, rate=round(r, 4), be=round(kk / r, 2),
                          ret={o: round(r * o / kk - 1, 4) for o in ODDS}))

rows_pool = []
for k in (8, 12, 16, 20, 24, 28, 32, 36, 38):
    t = c3[str(k)]
    rows_pool.append(dict(k=k, codes=round(t['avg_codes'], 2), rate=round(t['rate'], 4),
                          be=round(t['avg_codes'] / t['rate'], 2),
                          ret={o: round(t['rate'] * o / t['avg_codes'] - 1, 4) for o in ODDS}))

# 阈值：让某档恰好保本所需倍数（含两口径）
thr = {o: [] for o in ODDS}
out = dict(odds=ODDS, full=rows_full, pool=rows_pool,
           next_n9=json.load(open('final9.json'))['next9'],
           next20=c4['next']['codes20'], next8=c4['next']['codes8'],
           next16=c4['next']['codes16'])
json.dump(out, open('odds_rev.json', 'w'), ensure_ascii=False, indent=1)

print('全49口径（从 49 个号里选 k 个）')
for r in rows_full:
    print(' k=%2d 中%5.1f%% 保本需 %5.2f 倍  40:%+6.1f%% 43:%+6.1f%% 45:%+6.1f%% 46:%+6.1f%% 47:%+6.1f%%' % (
        r['k'], r['rate'] * 100, r['be'],
        r['ret'][40] * 100, r['ret'][43] * 100, r['ret'][45] * 100, r['ret'][46] * 100, r['ret'][47] * 100))
print('38 码池内（池已筛过一遍）')
for r in rows_pool:
    print(' k=%2d 均%5.2f码 中%5.1f%% 保本需 %5.2f 倍  40:%+6.1f%% 43:%+6.1f%% 45:%+6.1f%% 46:%+6.1f%% 47:%+6.1f%%' % (
        r['k'], r['codes'], r['rate'] * 100, r['be'],
        r['ret'][40] * 100, r['ret'][43] * 100, r['ret'][45] * 100, r['ret'][46] * 100, r['ret'][47] * 100))
