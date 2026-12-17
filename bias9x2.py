# -*- coding: utf-8 -*-
"""9 肖 v17（修正版）：肖级偏差校正。
诊断：每个肖「被排除（不在 9 肖）但实际开出」的比例 → 模型是否系统性低估某肖。
实验：滚动 200 期估该比例，作为偏置项加到分数，扫描强度 λ。
"""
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
SY = [zod(sp[i], int(dates[i][:4])) for i in range(len(ao))]
dump = json.load(open('/tmp/dump38.json', encoding='utf-8'))
by = {}
for x in dump:
    by.setdefault(x['d'], []).append(x)
preds = dict(np.load('preds9x_100.npz'))
ao_idx = {dt: i for i, dt in enumerate(dates)}
periods = [p for p in sorted(by) if p in preds and p in ao_idx and p >= '2021-11-08']
KEYS = sorted({Z[(((x['c'] - 1) % 12) + offset(int(periods[0][:4]))) % 12] for x in by[periods[0]]})
KIDX = {s: k for k, s in enumerate(KEYS)}


def zn(v):
    m, sd = v.mean(), v.std()
    return (v - m) / sd if sd > 1e-9 else np.zeros_like(v)


SC = []
ACT = []
for dt in periods:
    i = ao_idx[dt]
    off = offset(int(dt[:4]))
    bag, act = {}, None
    for k, x in enumerate(by[dt]):
        s = Z[(((x['c'] - 1) % 12) + off) % 12]
        bag.setdefault(s, []).append(float(preds[dt][k]))
        if x['hit']:
            act = s
    mx = zn(np.array([max(bag[s]) for s in KEYS]))
    su = zn(np.array([sum(bag[s]) for s in KEYS]))
    om = []
    for s in KEYS:
        k2, j = 0, i - 1
        while j >= 0 and SY[j] != s:
            k2 += 1
            j -= 1
        om.append(k2)
    SC.append(0.20 * mx + 0.48 * su + 0.05 * zn(np.array(om, float)))
    ACT.append(KIDX[act])
SC = np.array(SC)
ACT = np.array(ACT)
N = len(SC)
print('期数 %d  生肖列 %s' % (N, KEYS))

# ---------- 诊断 ----------
top9 = np.argsort(-SC, axis=1)[:, :9]
inA = np.zeros((N, 12), bool)
for j in range(N):
    inA[j, top9[j]] = True
ee = (~inA).sum(axis=0)
eh = ((np.arange(12)[None, :] == ACT[:, None]) & (~inA)).sum(axis=0)
print('\n每个肖「被排除后仍开出」的比例：')
for k, s in enumerate(KEYS):
    print('  %s  排除 %4d 次  仍开 %3d 次 = %5.2f%%' % (s, ee[k], eh[k], eh[k] * 100.0 / ee[k] if ee[k] else 0))

# ---------- 滚动偏置 ----------
WIN = 200
cum_e = np.cumsum(~inA, axis=0)
cum_h = np.cumsum((np.arange(12)[None, :] == ACT[:, None]) & (~inA), axis=0)


def run(lam, win=WIN):
    h = 0
    per = {}
    for t in range(N):
        st = max(0, t - win)
        if t < win:
            b = np.zeros(12)
        else:
            de = cum_e[t - 1] - cum_e[st - 1]
            dh = cum_h[t - 1] - cum_h[st - 1]
            r = np.where(de > 0, dh / np.maximum(de, 1), 0.5)
            b = (r - r.mean()) / (r.std() + 1e-9)
        sc = SC[t] + lam * b
        ok = ACT[t] in np.argsort(-sc)[:9]
        h += ok
        q = per.setdefault(int(periods[t][:4]), [0, 0])
        q[0] += ok
        q[1] += 1
    return h, per


h0, per0 = run(0.0)
print('\nλ=0（基线，滚动口径）%d/%d = %.2f%%' % (h0, N, h0 * 100.0 / N))
for lam in (-0.5, -0.2, 0.2, 0.5, 1.0, 1.5, 2.0):
    h, per = run(lam)
    ys = ' '.join('%d:%.1f' % (y, per[y][0] * 100.0 / per[y][1]) for y in sorted(per))
    print('λ=%+.1f  %d/%d = %.2f%%   [%s]' % (lam, h, N, h * 100.0 / N, ys))
