# -*- coding: utf-8 -*-
"""9 肖 v10：边界裁决。模型 top9 固定后，用杀肖信号把 top9 内「最该杀」的肖
踢出、让第 10/11 名补位，看能否比 83.20% 更高。"""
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
nums = [list(r['nums']) for r in ao]
SY = [zod(sp[i], int(dates[i][:4])) for i in range(len(ao))]
PMZ = [[zod(n, int(dates[i][:4])) for n in nums[i]] for i in range(len(ao))]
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


data = []
for dt in periods:
    i = ao_idx[dt]
    off = offset(int(dt[:4]))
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
    sc = A * mx + (1 - A) * su * 0.6 + W * zn(np.array([float(om[s]) for s in Z]))
    c5 = {s: 0 for s in Z}
    c10 = {s: 0 for s in Z}
    for j in range(max(0, i - 5), i):
        c5[SY[j]] += 1
    for j in range(max(0, i - 10), i):
        c10[SY[j]] += 1
    pm20 = {s: 0 for s in Z}
    for j in range(max(0, i - 20), i):
        for s in PMZ[j]:
            pm20[s] += 1
    kf5 = zn(np.array([c5[s] for s in Z]))
    kf10 = zn(np.array([c10[s] for s in Z])) + 0.5 * zn(np.array([-om[s] for s in Z], float))
    kpm = zn(np.array([pm20[s] for s in Z]))
    order = list(np.argsort(-sc))
    data.append((order, sc, kf5, kf10, kpm, Z.index(act)))

print('基线 top9：%.2f%%' % (sum(1 for d in data if d[5] in d[0][:9]) * 100.0 / len(data)))


def run(kill, k, mode):
    hit = 0
    for order, sc, kf, kf10, kpm, act in data:
        sig = {'f5': kf, 'f10': kf10, 'pm': kpm}[kill]
        top = order[:9]
        # 在 top9 里按 kill 分从高到低踢 k 个
        cand = sorted(top, key=lambda j: -sig[j])[:k]
        rest = [j for j in top if j not in cand]
        add = [j for j in order[9:] if j not in cand][:k]
        sel = rest + add
        hit += act in sel
    return hit * 100.0 / len(data)


print('\n踢出 top9 内最该杀的 k 个，用次位补：')
for kill in ('f5', 'f10', 'pm'):
    for k in (1, 2, 3):
        print('  %-4s k=%d -> %.2f%%' % (kill, k, run(kill, k, 0)))


def hybrid(tau, k):
    """只在杀肖分显著（>tau）时才踢，且只踢 top9 最后 4 名中的"""
    hit = 0
    for order, sc, kf, kf10, kpm, act in data:
        top = order[:9]
        tail4 = set(order[5:9])
        cand = [j for j in top if j in tail4 and kf[j] > tau]
        cand = sorted(cand, key=lambda j: -kf[j])[:k]
        rest = [j for j in top if j not in cand]
        add = [j for j in order[9:13] if j not in cand][:len(cand)]
        sel = rest + add
        hit += act in sel
    return hit * 100.0 / len(data)


print('\n保守裁决：只动第 6-9 名，且 f5 分 > tau：')
for tau in (0.0, 0.3, 0.5, 0.8, 1.0, 1.5):
    print('  tau=%.1f k=1 -> %.2f%%   k=2 -> %.2f%%' % (tau, hybrid(tau, 1), hybrid(tau, 2)))
