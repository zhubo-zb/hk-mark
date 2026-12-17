# -*- coding: utf-8 -*-
"""在生肖层复刻「38 码池」的做法：三法投票 + 护头（最近开出的不剔），扫参数选出稳定的一组"""
import json, math
import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])

N = len(rows)
ORDER = ['鼠', '牛', '虎', '兔', '龙', '蛇', '马', '羊', '猴', '鸡', '狗', '猪']
IX = {z: i for i, z in enumerate(ORDER)}
CMc = [codes_map(l) for l in lys]

heat = []
trans = np.zeros((12, 12))
for t in range(N):
    rec = {'h5': np.array([pref[i][t] - pref[i][max(0, t - 5)] for i in range(12)], float),
           'h10': np.array([pref[i][t] - pref[i][max(0, t - 10)] for i in range(12)], float),
           'h30': np.array([pref[i][t] - pref[i][max(0, t - 30)] for i in range(12)], float),
           'h80': np.array([pref[i][t] - pref[i][max(0, t - 80)] for i in range(12)], float),
           'tr': trans[IX[zods[t - 1]] if t >= 1 else 0].copy()}
    heat.append(rec)
    if t >= 1:
        trans[IX[zods[t - 1]]][IX[zods[t]]] += 1


def rk(a):
    return np.argsort(np.argsort(-a, kind='stable'))


def build(methods, protect=0):
    """methods: [(特征, 权重)]；protect: 最近 protect 期开出的肖不剔（护头）"""
    out = []
    for t in range(30, N):
        s = np.zeros(12)
        for f, w in methods:
            s += w * rk(heat[t][f])
        if protect:
            hot3 = set(IX[z] for z in zods[max(0, t - protect):t])
            for j in hot3:
                s[j] += 100
        ex = np.argsort(s)[:6].tolist()
        keep = [i for i in range(12) if i not in set(ex)]
        codes = sorted(sum([CMc[t][ORDER[i]] for i in keep], []))
        out.append(dict(t=t, codes=codes, sp=nums[t], hit=nums[t] in set(codes),
                        six=[ORDER[i] for i in keep], out=[ORDER[i] for i in ex]))
    return out


def met(rec):
    n = len(rec)
    h = sum(1 for r in rec if r['hit'])
    rate = h / n
    cov = sum(len(r['codes']) for r in rec) / (49 * n)
    z = (rate - cov) * math.sqrt(n / (cov * (1 - cov)))
    ret = sum(46.0 / len(r['codes']) - 1.0 if r['hit'] else -1.0 for r in rec) / n
    return dict(n=n, rate=rate, cov=cov, z=z, ret=ret,
                nc=sum(len(r['codes']) for r in rec) / n)

THREE = [('h10', 1.0), ('h30', 1.0), ('tr', 1.0)]
FOUR = [('h5', 1.0), ('h10', 1.0), ('dec', 1.0), ('tr', 1.0)] if False else [('h5', 1.0), ('h10', 1.0), ('h30', 1.0), ('tr', 1.0)]
SPLIT = 1500
print('%-28s %-30s %-30s' % ('三法投票 + 护头', '选段 30-1499', '留出 1500-2460'))
res = {}
for name, M in [('三法', THREE), ('四法', FOUR)]:
    for p in (0, 2, 3, 5):
        rec = build(M, p)
        A = met([r for r in rec if r['t'] < SPLIT])
        B = met([r for r in rec if r['t'] >= SPLIT])
        res[(name, p)] = (A, B, rec)
        print('%-28s 中%5.2f%% 覆%5.2f%% 超%+5.2f z%+5.2f 每元%+6.2f%%  中%5.2f%% 覆%5.2f%% 超%+5.2f z%+5.2f 每元%+6.2f%%'
              % ('%s 护头%d期' % (name, p), 100 * A['rate'], 100 * A['cov'], 100 * (A['rate'] - A['cov']),
                 A['z'], 100 * A['ret'], 100 * B['rate'], 100 * B['cov'], 100 * (B['rate'] - B['cov']),
                 B['z'], 100 * B['ret']))

# 按选段超额选一个（不看留出段）
key = max(res.keys(), key=lambda k: res[k][0]['rate'] - res[k][0]['cov'])
A, B, rec = res[key]
print()
print('按选段超额选中：%s 护头%d期（选段超额 %+.2f，留出段超额 %+.2f）'
      % (key[0], key[1], 100 * (A['rate'] - A['cov']), 100 * (B['rate'] - B['cov'])))
print('全段：', ' '.join('%s=%.2f%%' % k for k in []))
ALL = met(rec)
print('全段 n=%d 中%.2f%% 覆盖%.2f%% 超额%+.2f z%+.2f 均%.1f码 每元%+.2f%%'
      % (ALL['n'], 100 * ALL['rate'], 100 * ALL['cov'], 100 * (ALL['rate'] - ALL['cov']),
         ALL['z'], ALL['nc'], 100 * ALL['ret']))
segs = [(30, 600), (600, 1100), (1100, 1500), (1500, 1900), (1900, 2200), (2200, N)]
for a, b in segs:
    m = met([r for r in rec if a <= r['t'] < b])
    print('  %d-%d: 中%.2f%% 覆盖%.2f%% 超额%+.2f 每元%+.2f%%'
          % (a, b - 1, 100 * m['rate'], 100 * m['cov'], 100 * (m['rate'] - m['cov']), 100 * m['ret']))
YRS = {}
for yy in range(2020, 2027):
    m = met([r for r in rec if int(dates[r['t']][:4]) == yy])
    YRS[yy] = m
    print('  %d: 中%.2f%% 覆盖%.2f%% 超额%+.2f 每元%+.2f%%'
          % (yy, 100 * m['rate'], 100 * m['cov'], 100 * (m['rate'] - m['cov']), 100 * m['ret']))

# 347 期
s = np.zeros(12)
for f, w in (THREE if key[0] == '三法' else FOUR):
    pass
json.dump({'sel': A, 'hold': B, 'all': ALL, 'year': YRS, 'rows': rec,
           'key': [key[0], key[1]]}, open('zod_pool_sel.json', 'w'), ensure_ascii=False)
print('写 zod_pool_sel.json')
