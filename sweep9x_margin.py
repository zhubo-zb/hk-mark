# -*- coding: utf-8 -*-
"""9 肖 v9：条件出号。按模型边界置信度（第 9 名与第 10 名的分差）筛期，
看「只在高置信期推 9 肖」时命中率能否到 90%，以及需要牺牲多少覆盖。"""
import json

import numpy as np

Z = ['马', '蛇', '龙', '兔', '虎', '牛', '鼠', '猪', '狗', '鸡', '猴', '羊']
A, W = 0.20, 0.05
ao = sorted(json.load(open('ao_draws.json', encoding='utf-8')), key=lambda r: (r['date'], int(r['period'])))
dates = [str(r['date']) for r in ao]


def offset(y):
    return ((2026 - y) % 12 + 12) % 12


def zod(n, y):
    return Z[((n - 1) % 12 + offset(y)) % 12]


sp = [int(r['sp']) for r in ao]
SY = [zod(sp[i], int(dates[i][:4])) for i in range(len(ao))]
dump = json.load(open('/tmp/dump38.json', encoding='utf-8'))
by = {}
for x in dump:
    by.setdefault(x['d'], []).append(x)
preds = dict(np.load('preds9x_100.npz'))
ao_idx = {dt: i for i, dt in enumerate(dates)}
periods = [p for p in sorted(by) if p in preds and p in ao_idx and p >= '2021-11-08']


def zn(v):
    m, sd = v.mean(), v.std()
    return (v - m) / sd if sd > 1e-9 else np.zeros_like(v)


rows = []
for dt in periods:
    i = ao_idx[dt]
    year = int(dt[:4])
    off = offset(year)
    bag = {}
    act = None
    for k, x in enumerate(by[dt]):
        s = Z[(((x['c'] - 1) % 12) + off) % 12]
        bag.setdefault(s, []).append(float(preds[dt][k]))
        if x['hit']:
            act = s
    om = {}
    for s in Z:
        k2, j = 0, i - 1
        while j >= 0 and SY[j] != s:
            k2 += 1
            j -= 1
        om[s] = k2
    mx = zn(np.array([max(bag.get(s, [0])) for s in Z]))
    su = zn(np.array([sum(bag.get(s, [])) for s in Z]))
    omv = zn(np.array([float(om[s]) for s in Z]))
    sc = A * mx + (1 - A) * su * 0.6 + W * omv
    order = np.argsort(-sc)
    actidx = Z.index(act)
    ok = actidx in order[:9]
    margin = float(sc[order[8]] - sc[order[9]])          # 第 9 与第 10 的分差
    margin2 = float(sc[order[8]] - sc[order[11]])        # 与第 12 的分差
    rank = int(np.where(order == actidx)[0][0]) + 1      # 实际特肖排在模型第几
    rows.append((dt, ok, margin, margin2, rank))

n = len(rows)
base = sum(r[1] for r in rows) * 100.0 / n
print('全量：%.2f%%  n=%d' % (base, n))

print('\n按边界分差 margin 从高到低，取前 p% 期：')
for p in (100, 80, 70, 60, 50, 40, 30, 25, 20, 15, 10):
    k = max(1, int(n * p / 100))
    sub = sorted(rows, key=lambda r: -r[2])[:k]
    h = sum(r[1] for r in sub)
    print('  覆盖 %3d%%（%4d 期）命中 %5.2f%%' % (p, k, h * 100.0 / k))

print('\n按 margin2（前 9 与末位分差）排序：')
for p in (80, 60, 50, 40, 30, 20):
    k = max(1, int(n * p / 100))
    sub = sorted(rows, key=lambda r: -r[3])[:k]
    h = sum(r[1] for r in sub)
    print('  覆盖 %3d%%（%4d 期）命中 %5.2f%%' % (p, k, h * 100.0 / k))

dist = {}
for r in rows:
    dist[r[4]] = dist.get(r[4], 0) + 1
print('\n实际特肖在模型里的排名分布：')
for rk in sorted(dist):
    print('  第 %2d 名：%4d 期（%.2f%%）' % (rk, dist[rk], dist[rk] * 100.0 / n))
