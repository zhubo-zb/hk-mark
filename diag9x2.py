# -*- coding: utf-8 -*-
"""9 肖 v8 诊断：直接「杀 3 肖」——各规则单独杀 1/2/3 肖的命中率，
以及它们与号码级模型 bottom 名的交叉关系（看能否把模型 10-12 名的错误救回来）。"""
import json

import numpy as np

Z = ['马', '蛇', '龙', '兔', '虎', '牛', '鼠', '猪', '狗', '鸡', '猴', '羊']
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


def kill_scores(i):
    """各规则下 12 生肖的「该杀」分（越大越该杀）"""
    s = {}
    om = {}
    for q in Z:
        k2, j = 0, i - 1
        while j >= 0 and SY[j] != q:
            k2 += 1
            j -= 1
        om[q] = k2
    c5, c3, c10, c30 = ({q: 0 for q in Z} for _ in range(4))
    for j in range(max(0, i - 5), i):
        c5[SY[j]] += 1
    for j in range(max(0, i - 3), i):
        c3[SY[j]] += 1
    for j in range(max(0, i - 10), i):
        c10[SY[j]] += 1
    for j in range(max(0, i - 30), i):
        c30[SY[j]] += 1
    pm20 = {q: 0 for q in Z}
    for j in range(max(0, i - 20), i):
        for q in PMZ[j]:
            pm20[q] += 1
    yr = {q: 0 for q in Z}
    for j in range(i):
        if dates[j][:4] == dates[i][:4]:
            yr[SY[j]] += 1
    s['f5'] = np.array([c5[q] for q in Z], float)
    s['f3'] = np.array([c3[q] for q in Z], float)
    s['omlow'] = -np.array([om[q] for q in Z], float)     # 遗漏短→该杀
    s['omhigh'] = np.array([om[q] for q in Z], float)
    s['pm20'] = np.array([pm20[q] for q in Z], float)
    s['year'] = np.array([yr[q] for q in Z], float)
    s['prev'] = np.array([1.0 if q == SY[i - 1] else 0.0 for q in Z])
    s['f5+om'] = zn(np.array([c5[q] for q in Z], float)) + 0.5 * zn(-np.array([om[q] for q in Z], float))
    s['f10+om'] = zn(np.array([c10[q] for q in Z], float)) + 0.5 * zn(-np.array([om[q] for q in Z], float))
    return s


# 1) 各规则单独杀 1/2/3 肖
res = {}
for dt in periods:
    i = ao_idx[dt]
    act = SY[i]
    for k, v in kill_scores(i).items():
        r = res.setdefault(k, [0, 0, 0, 0])
        for m in (1, 2, 3):
            killed = [Z[j] for j in np.argsort(-v)[:m]]
            if act not in killed:
                r[m] += 1
        r[0] += 1

print('规则        杀1     杀2     杀3   (9/10/9 肖命中)')
for k, (n, a1, a2, a3) in sorted(res.items(), key=lambda x: -x[1][3]):
    print('%-8s %6.2f%% %6.2f%% %6.2f%%   n=%d' % (k, a1 * 100.0 / n, a2 * 100.0 / n, a3 * 100.0 / n, n))
