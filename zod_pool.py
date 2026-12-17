# -*- coding: utf-8 -*-
"""把 38 码池的逻辑搬到生肖层：不做号码交集，而是同样「多套热度定义 → 投票 → 反向剔掉固定数量」。
12 肖每期剔 6 肖，剩下的 6 肖就是六肖池。"""
import json, math
import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])

N = len(rows)
ORDER = ['鼠', '牛', '虎', '兔', '龙', '蛇', '马', '羊', '猴', '鸡', '狗', '猪']
IX = {z: i for i, z in enumerate(ORDER)}
CM = [codes_map(l) for l in lys]

heat = []
dec = np.zeros(12)
trans = np.zeros((12, 12))
last = [-1] * 12
for t in range(N):
    rec = {}
    rec['h5'] = np.array([pref[i][t] - pref[i][max(0, t - 5)] for i in range(12)], float)
    rec['h10'] = np.array([pref[i][t] - pref[i][max(0, t - 10)] for i in range(12)], float)
    rec['h30'] = np.array([pref[i][t] - pref[i][max(0, t - 30)] for i in range(12)], float)
    rec['h80'] = np.array([pref[i][t] - pref[i][max(0, t - 80)] for i in range(12)], float)
    rec['dec'] = dec.copy()
    rec['gap'] = np.array([min(t - 1 - last[i], 80) if last[i] >= 0 else 80 for i in range(12)], float)
    pz = IX[zods[t - 1]] if t >= 1 else 0
    rec['tr'] = trans[pz].copy()
    heat.append(rec)
    z = IX[zods[t]]
    if t >= 1:
        trans[IX[zods[t - 1]]][z] += 1
    dec = dec * math.exp(-1 / 12.0)
    dec[z] += 1
    last[z] = t


def rk(a):
    return np.argsort(np.argsort(-a, kind='stable'))


def pick_excl(t, methods):
    s = np.zeros(12)
    for f, w in methods:
        s += w * rk(heat[t][f])
    return np.argsort(s)[:6].tolist()


VAR = {
    '热10剔6': [('h10', 1.0)],
    '热30剔6': [('h30', 1.0)],
    '衰减热度剔6': [('dec', 1.0)],
    '三法(热10+热30+转移)': [('h10', 1.0), ('h30', 1.0), ('tr', 1.0)],
    '三法(热10+衰减+转移)': [('h10', 1.0), ('dec', 1.0), ('tr', 1.0)],
    '四法(热5+热10+衰减+转移)': [('h5', 1.0), ('h10', 1.0), ('dec', 1.0), ('tr', 1.0)],
    '反向对照-冷10剔6': [('h10', -1.0)],
    '对照-最久未出剔6': [('gap', -1.0)],
}


def run(methods):
    rec = []
    for t in range(30, N):
        ex = pick_excl(t, methods)
        keep = [i for i in range(12) if i not in set(ex)]
        codes = sorted(sum([CM[t][ORDER[i]] for i in keep], []))
        rec.append((t, codes, nums[t], len(codes), keep))
    return rec


def metrics(rec):
    n = len(rec)
    h = sum(1 for r in rec if r[2] in set(r[1]))
    rate = h / n
    cov = sum(r[3] for r in rec) / (49 * n)
    z = (rate - cov) * math.sqrt(n / (cov * (1 - cov)))
    ret = sum(46.0 / r[3] - 1.0 if r[2] in set(r[1]) else -1.0 for r in rec) / n
    return dict(n=n, h=h, rate=rate, cov=cov, z=z, ret=ret, nc=sum(r[3] for r in rec) / n)


SPLIT = 1500
print('=== 12 肖：多法投票剔 6 肖（六肖池）===')
print('%-26s %s' % ('取法', '选段 30-1499                         留出段 1500-2460'))
out = {}
for name, m in VAR.items():
    rec = run(m)
    A = metrics([r for r in rec if r[0] < SPLIT])
    B = metrics([r for r in rec if r[0] >= SPLIT])
    out[name] = dict(sel=A, hold=B)
    print('%-26s 中%5.2f%% 覆%5.2f%% 超%+5.2f z%+5.2f 每元%+6.2f%%  中%5.2f%% 覆%5.2f%% 超%+5.2f z%+5.2f 每元%+6.2f%%'
          % (name, 100 * A['rate'], 100 * A['cov'], 100 * (A['rate'] - A['cov']), A['z'], 100 * A['ret'],
             100 * B['rate'], 100 * B['cov'], 100 * (B['rate'] - B['cov']), B['z'], 100 * B['ret']))
json.dump(out, open('zod_pool.json', 'w'), ensure_ascii=False)
print('写 zod_pool.json')
