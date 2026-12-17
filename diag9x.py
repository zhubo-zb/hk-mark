# -*- coding: utf-8 -*-
"""9 肖模型 —— 第一步：单因子诊断。
每期对 12 生肖打分，取前 9，看各因子单独用时的命中率（基准 9/12=75%）。
"""
import json
from collections import Counter, defaultdict

Z = ['马', '蛇', '龙', '兔', '虎', '牛', '鼠', '猪', '狗', '鸡', '猴', '羊']


def offset(y):
    return ((2026 - y) % 12 + 12) % 12


def zod(n, y):
    return Z[((n - 1) % 12 + offset(y)) % 12]


ao = json.load(open('ao_draws.json', encoding='utf-8'))
ao = sorted(ao, key=lambda r: (r['date'], int(r['period'])))
N = len(ao)
Y = [int(str(r['date'])[:4]) for r in ao]
SP = [int(r['sp']) for r in ao]
NUMS = [list(r['nums']) for r in ao]
SY = [zod(SP[i], Y[i]) for i in range(N)]           # 当期特肖
PMZ = [[zod(n, Y[i]) for n in NUMS[i]] for i in range(N)]  # 当期平码生肖

START = 400  # 预热


def zscore(v):
    m = sum(v) / 12.0
    d = (sum((x - m) ** 2 for x in v) / 12.0) ** 0.5
    return [(x - m) / d if d > 1e-12 else 0.0 for x in v]


def feats(i):
    """只用 i 期之前的信息给 12 生肖打分"""
    f = {}
    # 1 遗漏：各生肖距上次作为特肖的期数
    om = {}
    for s in Z:
        k = 0
        j = i - 1
        while j >= 0 and SY[j] != s:
            k += 1
            j -= 1
        om[s] = k
    f['om'] = zscore([om[s] for s in Z])
    # 2 近 30 / 3 近 60 / 4 近 120 特肖频率
    for w in (30, 60, 120):
        c = Counter(SY[max(0, i - w):i])
        f['sy%d' % w] = zscore([c.get(s, 0) for s in Z])
    # 5 近 20 期平码生肖频率（每期 6 个平码）
    c = Counter()
    for j in range(max(0, i - 20), i):
        c.update(PMZ[j])
    f['pm20'] = zscore([c.get(s, 0) for s in Z])
    # 6 全历史特肖频率
    c = Counter(SY[:i])
    f['all'] = zscore([c.get(s, 0) for s in Z])
    # 7 与上期特肖的 12 进制距离（正/负）
    d = ((Z.index(SY[i - 1]) - 1) % 12) if i else 0
    f['dist'] = zscore([((Z.index(s) - Z.index(SY[i - 1])) % 12) for s in Z])
    # 8 期号模 12 对位
    ph = int(ao[i]['period']) % 12
    f['ph'] = zscore([1.0 if (Z.index(s) - ph) % 12 == 0 else 0.0 for s in Z])
    # 9 近 10 期是否刚出（热手）
    c = Counter(SY[max(0, i - 10):i])
    f['hot10'] = zscore([c.get(s, 0) for s in Z])
    return f


cache = {}
hits = defaultdict(int)
tot = 0
for i in range(N):
    if i < START:
        continue
    f = feats(i)
    act = SY[i]
    tot += 1
    for k, v in f.items():
        order = sorted(range(12), key=lambda x: (-v[x], x))
        top9 = [Z[x] for x in order[:9]]
        if act in top9:
            hits[k] += 1
        else:
            hits[k + '_rev'] += 1 if act in [Z[x] for x in order[-9:]] else 0

print('测试期数', tot)
rows = sorted([(k, v) for k, v in hits.items() if not k.endswith('_rev')], key=lambda x: -x[1])
for k, v in rows:
    print('%-8s top9 %.2f%%   (反向 %.2f%%)' % (k, v * 100.0 / tot, hits.get(k + '_rev', 0) * 100.0 / tot))
