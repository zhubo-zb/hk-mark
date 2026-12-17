# -*- coding: utf-8 -*-
"""9 肖 v14：错误期逆推。找出所有未中期与连错段，把「实际特肖 vs 模型第 9/10 名」
的特征逐项摆出来，找错误共性。"""
import json
from collections import Counter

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


WCOL = {}
for n in range(1, 50):
    if n % 3 == 0 or n % 3 == 1:
        pass
# 六合彩波色：红 1,2,7,8,12,13,18,19,23,24,29,30,34,35,40,45,46
RED = {1, 2, 7, 8, 12, 13, 18, 19, 23, 24, 29, 30, 34, 35, 40, 45, 46}
BLUE = {3, 4, 9, 10, 14, 15, 20, 25, 26, 31, 36, 37, 41, 42, 47, 48}
GREEN = set(range(1, 50)) - RED - BLUE

recs = []
for dt in periods:
    i = ao_idx[dt]
    off = offset(int(dt[:4]))
    bag, act, actnum = {}, None, None
    for k, x in enumerate(by[dt]):
        s = Z[(((x['c'] - 1) % 12) + off) % 12]
        bag.setdefault(s, []).append(float(preds[dt][k]))
        if x['hit']:
            act, actnum = s, int(x['c'])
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
    sc = A * mx + 0.8 * 0.6 * su + W * zn(np.array(om, float))
    order = [keys[j] for j in np.argsort(-sc)[:9]]
    rank = {s: j + 1 for j, s in enumerate([keys[j] for j in np.argsort(-sc)])}

    def feats(s):
        idx = Z.index(s)
        c5 = sum(1 for j in range(max(0, i - 5), i) if SY[j] == s)
        c10 = sum(1 for j in range(max(0, i - 10), i) if SY[j] == s)
        c30 = sum(1 for j in range(max(0, i - 30), i) if SY[j] == s)
        yr = sum(1 for j in range(i) if dates[j][:4] == dt[:4] and SY[j] == s)
        pm5 = sum(1 for j in range(max(0, i - 5), i) if s in PMZ[j])
        pm20 = sum(1 for j in range(max(0, i - 20), i) if s in PMZ[j])
        dprev = (idx - Z.index(SY[i - 1])) % 12 if i else 0
        gmax = max(bag[s])
        gsum = sum(bag[s])
        return dict(om=om[idx], c5=c5, c10=c10, c30=c30, yr=yr, pm5=pm5, pm20=pm20,
                    dprev=dprev, gmax=gmax, gsum=gsum, n9=int((Z.index(s) - off) % 12 == 0))
    rec = dict(p=dt, i=i, rank=rank[act], ok=act in order, act=act, actnum=actnum,
               af=feats(act), s9=order, n9=len(order))
    # 第 9 名与第 10 名
    orderall = [keys[j] for j in np.argsort(-sc)]
    rec['r9'], rec['r10'] = orderall[8], orderall[9]
    rec['f9'], rec['f10'] = feats(orderall[8]), feats(orderall[9])
    recs.append(rec)

n = len(recs)
bad = [r for r in recs if not r['ok']]
print('总期 %d，未中 %d（%.2f%%）' % (n, len(bad), len(bad) * 100.0 / n))

# 连错段
segs, cur = [], []
for r in recs:
    if not r['ok']:
        cur.append(r)
    else:
        if cur:
            segs.append(cur)
        cur = []
if cur:
    segs.append(cur)
cnt = Counter(len(s) for s in segs)
print('\n连错段长度分布：', dict(sorted(cnt.items())))
print('最长连错 %d 期' % max(len(s) for s in segs))
print('\n连错 ≥3 期的段：')
for s in segs:
    if len(s) >= 3:
        print('  %s ~ %s  %d 期  实际特肖: %s' % (s[0]['p'], s[-1]['p'], len(s),
              ' '.join('%s(%s%d)' % (r['act'], r['actnum'], r['rank']) for r in s)))

print('\n未中期实际特肖的模型排名：', dict(Counter(r['rank'] for r in bad)))
print('未中期实际特肖的遗漏分位：', dict(Counter(min(r['af']['om'] // 5, 12) * 5 for r in bad)))
print('未中期实际特肖的年内频：', dict(Counter(r['af']['yr'] for r in bad)))

# 对比：未中期「实际特肖 vs 被选中的第 9 名」
print('\n未中期：实际特肖 vs 模型第 9 名（取 9 肖里最靠后那个）的差值')
keys = ['om', 'c5', 'c10', 'c30', 'yr', 'pm5', 'pm20', 'dprev', 'gmax', 'gsum']
for k in keys:
    a = np.array([r['af'][k] for r in bad], float)
    b = np.array([r['f9'][k] for r in bad], float)
    print('  %-6s 实际 %8.2f   第9名 %8.2f   差 %+7.2f' % (k, a.mean(), b.mean(), (a - b).mean()))

print('\n未中期：实际特肖 vs 第 10 名（差一点被选上）的差值')
for k in keys:
    a = np.array([r['af'][k] for r in bad], float)
    b = np.array([r['f10'][k] for r in bad], float)
    print('  %-6s 实际 %8.2f   第10名 %8.2f   差 %+7.2f' % (k, a.mean(), b.mean(), (a - b).mean()))

# 错误期里实际特肖的「号码数」占比（4 码肖 vs 5 码肖）
print('\n未中期实际特肖是否当年 4 码肖：', dict(Counter('4码' if r['af']['n9'] else '5码' for r in bad)))

json.dump([{k: v for k, v in r.items()} for r in recs], open('/tmp/echo9x.json', 'w'), ensure_ascii=False, default=float)
print('\n明细已写 /tmp/echo9x.json')
