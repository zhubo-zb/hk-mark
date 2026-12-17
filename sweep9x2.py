# -*- coding: utf-8 -*-
"""9 肖 v6：在号码级概率（STEP=100 缓存）上做聚合权重与生肖先验扫描。"""
import json

import numpy as np

Z = ['马', '蛇', '龙', '兔', '虎', '牛', '鼠', '猪', '狗', '鸡', '猴', '羊']
ao = sorted(json.load(open('ao_draws.json', encoding='utf-8')), key=lambda r: (r['date'], int(r['period'])))
dates = [str(r['date']) for r in ao]
sp = [int(r['sp']) for r in ao]
d = json.load(open('/tmp/dump38.json', encoding='utf-8'))
by = {}
for x in d:
    by.setdefault(x['d'], []).append(x)
preds = dict(np.load('preds9x_100.npz'))
periods = [p for p in sorted(by) if p in preds and p in set(dates) and p >= '2021-11-08']

# 预构建每期：12 生肖的 [max, sum, om, zf10, 上期同肖?]
ao_idx = {dt: i for i, dt in enumerate(dates)}
ao_idx0 = ao_idx
SY = [Z[(((x - 1) % 12) + ((2026 - int(dates[i][:4])) % 12 + 12) % 12) % 12] for i, x in enumerate(sp)]
rows_all = []
for dt in periods:
    year = int(dt[:4])
    off = ((2026 - year) % 12 + 12) % 12
    bag = {}
    act = None
    for k, x in enumerate(by[dt]):
        s = Z[(((x['c'] - 1) % 12) + off) % 12]
        bag.setdefault(s, []).append(float(preds[dt][k]))
        if x['hit']:
            act = s
    i = ao_idx[dt]
    om = {}
    for s in Z:
        k2 = 0
        j = i - 1
        while j >= 0 and SY[j] != s:
            k2 += 1
            j -= 1
        om[s] = k2
    zf = {s: 0 for s in Z}
    for j in range(max(0, i - 10), i):
        zf[SY[j]] += 1
    mx = np.array([max(bag.get(s, [0])) for s in Z])
    su = np.array([sum(bag.get(s, [])) for s in Z])
    omv = np.array([om[s] for s in Z], dtype=float)
    zfv = np.array([zf[s] for s in Z], dtype=float)

    def zn(v):
        m, sd = v.mean(), v.std()
        return (v - m) / sd if sd > 1e-9 else np.zeros_like(v)
    rows_all.append((zn(mx), zn(su), zn(omv), zn(zfv), act))
print('期数', len(rows_all))

# 分年 + 前后半拆分稳健性
per_year_data = []
for idx_, (mx, su, omv, zfv, act) in enumerate(rows_all):
    per_year_data.append((int(periods[idx_][:4]), mx, su, omv, zfv, act))

def run(par, sel):
    a, w = par
    hit = tot = 0
    py = {}
    for y, mx, su, omv, zfv, act in sel:
        sc = a * mx + (1 - a) * su * 0.6 + w * omv
        order = np.argsort(-sc)[:9]
        ok = act in [Z[k] for k in order]
        hit += ok
        tot += 1
        t = py.setdefault(y, [0, 0]); t[0] += ok; t[1] += 1
    return hit * 100.0 / tot, py

early = [r for r in per_year_data if r[0] <= 2024]
late = [r for r in per_year_data if r[0] >= 2025]
best = (-1, None)
for a in (0.0, 0.2, 0.4, 0.6, 0.8, 0.95, 1.0):
    for w in (0.0, 0.05, 0.1, 0.15, 0.2, 0.3):
        r, _ = run((a, w), early)
        if r > best[0]:
            best = (r, (a, w))
print('前半(<=2024)最佳 %.2f%% 参数 %s' % (best[0], best[1]))
r_late, py = run(best[1], late)
print('后半(2025-2026)验证 %.2f%%' % r_late)
print('--- 候选参数分年明细 ---')
for par in [(0.2, 0.05), (0.8, 0.1), (0.95, 0.15), (1.0, 0.0)]:
    r_all, py = run(par, per_year_data)
    s = ' '.join('%d:%.2f(%d/%d)' % (y, py[y][0] * 100.0 / py[y][1], py[y][0], py[y][1]) for y in sorted(py))
    print('a=%.2f w=%.2f 全 %.2f%% | %s' % (par[0], par[1], r_all, s))
