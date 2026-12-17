# -*- coding: utf-8 -*-
"""算 347 期的 38 码池，并与 LR 六肖求交集"""
import json
exec(open('pool1.py').read().split('# ---- 统计 ----')[0])

NEW = [('2026-11-30', 334, 24), ('2026-12-01', 335, 22), ('2026-12-02', 336, 2),
       ('2026-12-03', 337, 2), ('2026-12-04', 338, 42), ('2026-12-05', 339, 14),
       ('2026-12-06', 340, 27), ('2026-12-07', 341, 4), ('2026-12-08', 342, 12),
       ('2026-12-09', 343, 1), ('2026-12-10', 344, 13), ('2026-12-11', 345, 46),
       ('2026-12-12', 346, 18)]

for d, p, nn in NEW:
    if (d, p) > (recs[-1]['d'], recs[-1]['p']):
        r = {}
        r['d'] = d
        r['y'] = int(d[:4])
        r['p'] = p
        r['sp'] = nn
        r['sn'] = []
        r['sz'] = zod(nn, int(d[:4]))
        recs.append(r)

print('末条', recs[-1]['p'], recs[-1]['d'], recs[-1]['sp'], recs[-1]['sz'], 'N=', len(recs))
pool, ex = build_pool(len(recs))
print('347 期 38 池 %d 码' % len(pool))
print('池:', ' '.join('%02d' % n for n in pool))
print('剔:', ' '.join('%02d' % n for n in sorted(ex)))

LR = json.load(open('six_num_lr.json'))
six = LR['order']
codes = LR['codes']
lr6 = sorted(n for z in six for n in codes[z])
ps = set(pool)
inter = sorted(set(lr6) & ps)
out = sorted(set(lr6) - ps)
print('LR 六肖 %d 码 -> 池筛后 %d 码' % (len(lr6), len(inter)))
print('交集:', ' '.join('%02d' % n for n in inter))
print('被池剔:', ' '.join('%02d' % n for n in out))
for z in six:
    c = [n for n in codes[z] if n in ps]
    print('  ', z, '%d/4' % len(c), ' '.join('%02d' % n for n in c))

json.dump({'pool': pool, 'ex': sorted(ex), 'inter': inter, 'out': out, 'six': six,
           'codes': codes,
           'cnt': {z: len([n for n in codes[z] if n in ps]) for z in six}},
          open('pool347.json', 'w'), ensure_ascii=False)
