# -*- coding: utf-8 -*-
"""9 肖生产输出：用号码级概率缓存 + 聚合参数 (a=0.20, w=0.05) 生成逐期 9 肖与当期 9 肖。"""
import json

import numpy as np

Z = ['马', '蛇', '龙', '兔', '虎', '牛', '鼠', '猪', '狗', '鸡', '猴', '羊']
A, W = 0.20, 0.05

ao = sorted(json.load(open('ao_draws.json', encoding='utf-8')), key=lambda r: (r['date'], int(r['period'])))
dates = [str(r['date']) for r in ao]
sp = [int(r['sp']) for r in ao]
SY = [Z[(((x - 1) % 12) + ((2026 - int(dates[i][:4])) % 12 + 12) % 12) % 12] for i, x in enumerate(sp)]
dump = json.load(open('/tmp/dump38.json', encoding='utf-8'))
by = {}
for x in dump:
    by.setdefault(x['d'], []).append(x)
preds = dict(np.load('preds9x_100.npz'))
ao_idx = {dt: i for i, dt in enumerate(dates)}


def zn(v):
    m, sd = v.mean(), v.std()
    return (v - m) / sd if sd > 1e-9 else np.zeros_like(v)


def zodiac_nums(off):
    """当年 12 生肖 → 该生肖下的号码列表"""
    m = {s: [] for s in Z}
    for c in range(1, 50):
        m[Z[(((c - 1) % 12) + off) % 12]].append(c)
    return m


hist = []
hit = tot = 0
for dt in sorted(by):
    if dt not in preds or dt < '2021-11-08':
        continue
    rows = by[dt]
    year = int(dt[:4])
    off = ((2026 - year) % 12 + 12) % 12
    bag = {}
    act = None
    for k, x in enumerate(rows):
        s = Z[(((x['c'] - 1) % 12) + off) % 12]
        bag.setdefault(s, []).append(float(preds[dt][k]))
        if x['hit']:
            act = s
    i = ao_idx.get(dt)
    if i is None:
        om = {s: max((len(SY) - 1 - max([j for j in range(len(SY)) if SY[j] == s], default=-1)), 0)
              for s in Z}
        zf = {s: sum(1 for j in range(len(SY) - 10, len(SY)) if SY[j] == s) for s in Z}
        pno = int(rows[0]['p'])
    else:
        om = {}
        for s in Z:
            k2, j = 0, i - 1
            while j >= 0 and SY[j] != s:
                k2 += 1
                j -= 1
            om[s] = k2
        zf = {s: 0 for s in Z}
        for j in range(max(0, i - 10), i):
            zf[SY[j]] += 1
        pno = int(ao[i]['period'])
    mx = zn(np.array([max(bag.get(s, [0])) for s in Z]))
    su = zn(np.array([sum(bag.get(s, [])) for s in Z]))
    omv = zn(np.array([float(om[s]) for s in Z]))
    sc = A * mx + (1 - A) * su * 0.6 + W * omv
    order = [Z[k] for k in np.argsort(-sc)[:9]]
    if act is not None:
        ok = act in order
        hit += ok
        tot += 1
    hist.append([dt, pno, sp[i] if i is not None else 0, act or '', ' '.join(order), 1 if (act and act in order) else 0])

# 当期（待开）
pend = [h for h in hist if h[0] == '2026-12-16']
if pend:
    nextd = pend[0]
elif hist:
    # 用 preds 里最后一个日期
    last = sorted(preds)[-1]
    nextd = [h for h in hist if h[0] == last][0]
else:
    nextd = None

data = dict(meta=dict(n=tot, hit=hit, rate=round(hit * 100.0 / max(1, tot), 2),
                      a=A, w=W, asof='2026-12-16',
                      label='号码级模型→生肖聚合 top9'),
            next=dict(p=nextd[1] if nextd else None, date=nextd[0] if nextd else None,
                      list=nextd[4].split() if nextd else [], nums=[]),
            hist=hist)
if nextd:
    off = ((2026 - int(nextd[0][:4])) % 12 + 12) % 12
    m = zodiac_nums(off)
    nl = nextd[4].split()
    data['next']['nums'] = [c for s in nl for c in m[s]]
    data['next']['byz'] = {s: m[s] for s in nl}
json.dump(data, open('9x.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('9 肖回测：%d/%d = %.2f%%' % (hit, tot, hit * 100.0 / max(1, tot)))
print('当期 %s p%s → %s' % (data['next']['date'], data['next']['p'], '、'.join(data['next']['list'])))
print('覆盖号码 %d 个：%s' % (len(data['next']['nums']), ' '.join('%02d' % c for c in sorted(data['next']['nums']))))
