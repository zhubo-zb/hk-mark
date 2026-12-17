# -*- coding: utf-8 -*-
"""更贴近 38 码的做法：三法投票是「码级」的，投票票数不只用来看谁被剔，
还把票数原样汇总到各肖头上，按票数剔 6 肖（不是按剩几个码）"""
import json, math
import numpy as np
from collections import Counter
exec(open('pool1.py').read().split('# ---- 统计 ----')[0])

NEW = [('2026-11-30', 334, 24), ('2026-12-01', 335, 22), ('2026-12-02', 336, 2),
       ('2026-12-03', 337, 2), ('2026-12-04', 338, 42), ('2026-12-05', 339, 14),
       ('2026-12-06', 340, 27), ('2026-12-07', 341, 4), ('2026-12-08', 342, 12),
       ('2026-12-09', 343, 1), ('2026-12-10', 344, 13), ('2026-12-11', 345, 46),
       ('2026-12-12', 346, 18)]
for d, p, nn in NEW:
    if (d, p) > (recs[-1]['d'], recs[-1]['p']):
        recs.append(dict(d=d, y=int(d[:4]), p=p, sp=nn, sn=[], sz=zod(nn, int(d[:4]))))

ORDER = ['鼠', '牛', '虎', '兔', '龙', '蛇', '马', '羊', '猴', '鸡', '狗', '猪']
N = len(recs)

def votes(t):
    """返回 49 码的投票票数（票高=越该剔）"""
    hist = recs[:t]
    ct = Counter(tailv(r['sp']) for r in hist[-10:])
    hot_tails = [x for x, _ in sorted(ct.items(), key=lambda kv: (-kv[1], kv[0]))[:3]]
    cc = Counter(color(r['sp']) for r in hist[-10:])
    hot_color = max(['红', '蓝', '绿'], key=lambda c: (cc[c], c))
    cs = Counter(seg(r['sp']) for r in hist[-10:])
    hot_seg = [x for x, _ in sorted(cs.items(), key=lambda kv: (-kv[1], kv[0]))[:2]]
    v = Counter()
    for n in range(1, 50):
        if tailv(n) in hot_tails: v[n] += 1
        if color(n) == hot_color: v[n] += 1
        if seg(n) in hot_seg: v[n] += 1
    return v

def run(gamma=1.0, tie_by_count=True, protect=0):
    out = []
    for t in range(30, N):
        y = recs[t]['y']
        v = votes(t)
        zcode = {z: [n for n in range(1, 50) if zod(n, y) == z] for z in ORDER}
        exscore = {z: sum(v[n] for n in zcode[z]) for z in ORDER}
        cnt = {z: sum(1 for n in zcode[z] if v[n] < 1) for z in ORDER}   # 0 票 = 池内
        sc = {z: gamma * exscore[z] + (0.001 * (-cnt[z]) if tie_by_count else 0) for z in ORDER}
        if protect:
            for z in {recs[k]['sz'] for k in range(max(0, t - protect), t)}:
                sc[z] -= 100
        ex = sorted(ORDER, key=lambda z: -sc[z])[:6]
        keep = [z for z in ORDER if z not in set(ex)]
        codes = sorted(sum([zcode[z] for z in keep], []))
        out.append(dict(t=t, p=recs[t]['p'], d=recs[t]['d'], six=keep, out=ex, codes=codes,
                        sn=recs[t]['sp'], sz=recs[t]['sz'], hit=recs[t]['sp'] in set(codes)))
    return out

def met(rec):
    n = len(rec)
    h = sum(1 for r in rec if r['hit'])
    rate = h / n
    cov = sum(len(r['codes']) for r in rec) / (49 * n)
    z = (rate - cov) * math.sqrt(n / (cov * (1 - cov)))
    ret = sum(46.0 / len(r['codes']) - 1.0 if r['hit'] else -1.0 for r in rec) / n
    return dict(n=n, h=h, rate=rate, cov=cov, z=z, ret=ret,
                nc=sum(len(r['codes']) for r in rec) / n)

print('%-26s %-30s %-30s' % ('票数剔6肖', '选段 30-1499', '留出 1500-2460'))
best = None
store = {}
for gam, tbc, pr in [(1.0, True, 0), (1.0, False, 0), (0.3, True, 0), (1.0, True, 2)]:
    rec = run(gam, tbc, pr)
    A = met([r for r in rec if r['t'] < 1500])
    B = met([r for r in rec if r['t'] >= 1500])
    tag = '票数(γ=%.1f,%s%s)' % (gam, '按池' if tbc else '纯票', ',护头%d' % pr if pr else '')
    store[tag] = rec
    print('%-26s 中%5.2f%% 覆%5.2f%% 超%+5.2f z%+5.2f 每元%+6.2f%%  中%5.2f%% 覆%5.2f%% 超%+5.2f z%+5.2f 每元%+6.2f%%'
          % (tag, 100 * A['rate'], 100 * A['cov'], 100 * (A['rate'] - A['cov']), A['z'], 100 * A['ret'],
             100 * B['rate'], 100 * B['cov'], 100 * (B['rate'] - B['cov']), B['z'], 100 * B['ret']))
    if best is None or (A['rate'] - A['cov']) > best[1]:
        best = (tag, A['rate'] - A['cov'], rec)

tag, _, rec = best
ALL = met(rec)
print('\n按选段超额选中：%s' % tag)
print('全段 n=%d 中%.2f%% 覆盖%.2f%% 超额%+.2f z%+.2f 均%.1f码 每元%+.2f%%'
      % (ALL['n'], 100 * ALL['rate'], 100 * ALL['cov'], 100 * (ALL['rate'] - ALL['cov']),
         ALL['z'], ALL['nc'], 100 * ALL['ret']))
for a, b in [(30, 600), (600, 1100), (1100, 1500), (1500, 1900), (1900, 2200), (2200, N)]:
    m = met([r for r in rec if a <= r['t'] < b])
    print('  %d-%d: 中%.2f%% 覆盖%.2f%% 超额%+.2f 每元%+.2f%%'
          % (a, b - 1, 100 * m['rate'], 100 * m['cov'], 100 * (m['rate'] - m['cov']), 100 * m['ret']))
year = {}
for yy in range(2020, 2027):
    m = met([r for r in rec if int(r['d'][:4]) == yy])
    year[yy] = m
    print('  %d: 中%.2f%% 覆盖%.2f%% 超额%+.2f 每元%+.2f%%'
          % (yy, 100 * m['rate'], 100 * m['cov'], 100 * (m['rate'] - m['cov']), 100 * m['ret']))
json.dump({'tag': tag, 'all': ALL, 'year': year, 'rows': rec}, open('zod_vote_best.json', 'w'), ensure_ascii=False)
print('写 zod_vote_best.json')
