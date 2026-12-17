# -*- coding: utf-8 -*-
"""9 肖 v17：肖级偏差校正。逆推发现错误都发生在边界（第 10-12 名），
于是按「每个肖在历史上被排除后仍然开出的频率」给每个肖一个偏置项，
滚动估计（只用过去 200 期），扫描偏置强度 λ。"""
import json
from collections import defaultdict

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


def zn(v):
    m, sd = v.mean(), v.std()
    return (v - m) / sd if sd > 1e-9 else np.zeros_like(v)


scs, acts = [], []
for dt in periods:
    i = ao_idx[dt]
    off = offset(int(dt[:4]))
    bag, act = {}, None
    for k, x in enumerate(by[dt]):
        s = Z[(((x['c'] - 1) % 12) + off) % 12]
        bag.setdefault(s, []).append(float(preds[dt][k]))
        if x['hit']:
            act = s
    keys = sorted(bag)
    mx = zn(np.array([max(bag[s]) for s in keys]))
    su = zn(np.array([sum(bag[s]) for s in keys]))
    om = []
    for s in keys:
        k2, j = 0, i - 1
        while j >= 0 and SY[j] != s:
            k2 += 1
            j -= 1
        om.append(k2)
    scs.append(0.20 * mx + 0.48 * su + 0.05 * zn(np.array(om, float)))
    acts.append(Z.index(act))

scs = np.array(scs)
acts = np.array(acts)
keys = sorted(by[periods[0]][0]['c'] for _ in [0])  # 占位
KEYS = sorted({Z[(((x['c'] - 1) % 12) + offset(int(periods[0][:4]))) % 12] for x in by[periods[0]]})
print('生肖列顺序', KEYS)

WIN = 200


def bias_at(t, lam, win=WIN):
    """用前 win 期估每个肖：当它被排除（不在 top9）时，实际开出的比例"""
    st = max(0, t - win)
    top9 = np.argsort(-scs[st:t])[:, :9]
    sel = [0] * len(Z)
    hit_ex = [0] * len(Z)
    for j in range(st, t):
        o = np.argsort(-scs[j])[:9]
        selset = set(o)
        for si in range(12):
            pass
        for s in range(12):
            if s in selset:
                sel[s] += 1
            else:
                sel[s] += 1
                if acts[j] == s:
                    hit_ex[s] += 1
            if s == acts[j]:
                _ = 0
    # 排除后的开出率
    r = []
    for s in range(12):
        exc = excnt[s]
        r.append(hit_ex[s] / exc if exc else 0.5)
    return np.array(r)


# 重写：正确统计「被排除次数」
excnt_by_t = []
excnt = np.zeros(12)
# 先算累计：每期对每个肖是否被排除
top9_all = np.argsort(-scs, axis=1)[:, :9]
inc = np.zeros((len(scs), 12))
for j in range(len(scs)):
    inc[j][top9_all[j]] = 1
cum_exc = np.cumsum(1 - inc, axis=0)
cum_exc_hit = np.zeros((len(scs), 12))
for j in range(len(scs)):
    cum_exc_hit[j] = (acts[j] == np.arange(12)) & (inc[j] == 0)
cum_exc_hit = np.cumsum(cum_exc_hit, axis=0)

print('\n先看整体：每个肖「被排除但仍开出」的比例（全期）')
for s in range(12):
    exc = cum_exc[-1, s]
    hi = cum_exc_hit[-1, s]
    print('  %s 被排除 %4d 次，其中开出 %3d 次 = %.2f%%' % (Z[s], exc, hi, hi * 100.0 / exc if exc else 0))
