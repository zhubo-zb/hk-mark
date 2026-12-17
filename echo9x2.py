# -*- coding: utf-8 -*-
"""9 肖 v15：连错段专项。1) 连错段的实际特肖到底长什么样；2) 连错后切策略
（换模型/换权重/强制补高遗漏肖）在子集上是否真的更好。"""
import json
from collections import Counter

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

# 2026 年各肖码数
cnt26 = Counter(zod(n, 2026) for n in range(1, 50))
print('2026 各肖码数:', dict(cnt26))


def zn(v):
    m, sd = v.mean(), v.std()
    return (v - m) / sd if sd > 1e-9 else np.zeros_like(v)


tab = []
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
    oma = np.array(om, float)
    sc = 0.20 * mx + 0.48 * su + 0.05 * zn(oma)
    order = [keys[j] for j in np.argsort(-sc)]
    rank = {s: j + 1 for j, s in enumerate(order)}
    c5 = {s: sum(1 for j in range(max(0, i - 5), i) if SY[j] == s) for s in keys}
    yr = {s: sum(1 for j in range(i) if dates[j][:4] == dt[:4] and SY[j] == s) for s in keys}
    pm20 = {s: sum(1 for j in range(max(0, i - 20), i) if s in PMZ[j]) for s in keys}
    dp = {s: (Z.index(s) - Z.index(SY[i - 1])) % 12 if i else 0 for s in keys}
    ncode = {s: cnt26.get(s, 0) for s in keys}
    tab.append(dict(p=dt, i=i, act=act, rank=rank[act], ok=act in order[:9],
                    om={k: int(v) for k, v in zip(keys, oma)}, c5=c5, yr=yr, pm20=pm20,
                    dp=dp, ncode=ncode, order=order,
                    m9m10=float(sc[np.argsort(-sc)[8]] - sc[np.argsort(-sc)[9]])))

n = len(tab)
print('\n基线 %.2f%%' % (sum(t['ok'] for t in tab) * 100.0 / n))

# 连错段
segs, cur = [], []
for t in tab:
    if not t['ok']:
        cur.append(t)
    else:
        if cur:
            segs.append(cur)
        cur = []
if cur:
    segs.append(cur)

big = [t for s in segs if len(s) >= 2 for t in s]
print('连错 >=2 期的段共 %d 段，涉及 %d 期（%.1f%% 的期），其中命中率 0' %
      (sum(1 for s in segs if len(s) >= 2), len(big), len(big) * 100.0 / n))

print('\n连错段（>=2）实际特肖：')
print('  肖次:', dict(Counter(t['act'] for t in big).most_common()))
print('  排名:', dict(Counter(t['rank'] for t in big)))
print('  遗漏:', dict(Counter(t['om'][t['act']] for t in big).most_common()))
print('  码数:', dict(Counter(t['ncode'][t['act']] for t in big)))
print('  年内频:', sorted(t['yr'][t['act']] for t in big))
print('  与上期距离:', sorted(t['dp'][t['act']] for t in big))

# 对照全量
okall = [t for t in tab if t['ok']]
print('\n对照：命中期的实际特肖码数:', dict(Counter(t['ncode'][t['act']] for t in okall)))
print('对照：全年实际特肖码数:', dict(Counter(t['ncode'][t['act']] for t in tab)))

# 连错后的下一期：基线 vs 变体
def variant_pred(t, kind):
    o = t['order']
    if kind == 'base':
        return o[:9]
    if kind == 'omtop':
        # 从 o[:12] 里挑 om 最大的 9 个
        return sorted(o[:12], key=lambda s: -t['om'][s])[:9]
    if kind == 'omswap1':
        s9 = o[:9]
        worst = min(s9, key=lambda s: t['om'][s])       # 9 肖里遗漏最短的
        cand = max(o[9:12], key=lambda s: t['om'][s])   # 候选里遗漏最长的
        s9 = [cand if s == worst else s for s in s9]
        return s9
    if kind == 'c5low':
        s9 = o[:9]
        worst = max(s9, key=lambda s: t['c5'][s])
        cand = min(o[9:12], key=lambda s: t['c5'][s])
        return [cand if s == worst else s for s in s9]
    if kind == 'pm20low':
        s9 = o[:9]
        worst = max(s9, key=lambda s: t['pm20'][s])
        cand = min(o[9:12], key=lambda s: t['pm20'][s])
        return [cand if s == worst else s for s in s9]
    if kind == 'yrlow':
        s9 = o[:9]
        worst = max(s9, key=lambda s: t['yr'][s])
        cand = min(o[9:12], key=lambda s: t['yr'][s])
        return [cand if s == worst else s for s in s9]
    raise KeyError(kind)


AFTER2 = [j for j in range(2, n) if not tab[j - 1]['ok'] and not tab[j - 2]['ok']]
AFTER3 = [j for j in range(3, n) if not tab[j - 1]['ok'] and not tab[j - 2]['ok'] and not tab[j - 3]['ok']]
print('\n连错 2 期之后的期数: %d；连错 3 期之后: %d' % (len(AFTER2), len(AFTER3)))

for name, idxs in (('连错2后', AFTER2), ('连错3后', AFTER3)):
    print('\n[%s] n=%d' % (name, len(idxs)))
    for kind in ('base', 'omtop', 'omswap1', 'c5low', 'pm20low', 'yrlow'):
        h = sum(1 for j in idxs if tab[j]['act'] in variant_pred(tab[j], kind))
        print('   %-9s %3d/%3d = %.2f%%' % (kind, h, len(idxs), h * 100.0 / len(idxs)))
