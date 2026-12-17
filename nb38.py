# -*- coding: utf-8 -*-
"""骨架级改造二：把「加权求和打分」换成「条件概率乘积（朴素贝叶斯式）」。
现有引擎 sc(c) 是若干规则加权相加；这里改为把港彩结构、上期特码结构、期号结构
各自的「条件概率」相乘，得到每码的概率，再取 top38 / top28 / top24。
全部条件表只用当期之前的数据滚动更新，无前视。
"""
import json
import collections

RED = {1, 2, 7, 8, 12, 13, 18, 19, 23, 24, 29, 30, 34, 35, 40, 45, 46}
BLUE = {3, 4, 9, 10, 14, 15, 20, 25, 26, 31, 36, 37, 41, 42, 47, 48}
CODES = list(range(1, 50))

def col(c):
    return 0 if c in RED else (1 if c in BLUE else 2)

def zod(c, y):
    # 生肖（按年份），用 2020 起的固定映射近似：号码 → 生肖序号
    return (c - 1) % 12

REC = json.load(open('recs28_state.json', encoding='utf-8'))
REC = [r for r in REC if r['a']]
n = len(REC)
sp = [int(r['a']) for r in REC]
hs = [int(r['hs'] or 0) for r in REC]
pa = [int(r['pa'] or 0) for r in REC]
pe = [int(r['p']) for r in REC]
NSTATES = 10
# 条件表
T = dict(
    hkhead=collections.defaultdict(collections.Counter),   # 港特头 -> 澳特头
    hktail=collections.defaultdict(collections.Counter),   # 港特尾 -> 澳特尾
    hkcolor=collections.defaultdict(collections.Counter),  # 港特波色 -> 澳特波色
    pahead=collections.defaultdict(collections.Counter),   # 上期澳特头 -> 澳特头
    patail=collections.defaultdict(collections.Counter),
    pazod=collections.defaultdict(collections.Counter),
    ptail=collections.defaultdict(collections.Counter),    # 期号尾 -> 澳特尾
    ppar=collections.defaultdict(collections.Counter),     # 期号奇偶 -> 单双
    phead=collections.defaultdict(collections.Counter),    # 期号头 -> 澳特头
)
overall = collections.Counter()

def upd(i):
    r = REC[i]
    s = sp[i]
    if hs[i]:
        T['hkhead'][hs[i] // 10][s // 10] += 1
        T['hktail'][hs[i] % 10][s % 10] += 1
        T['hkcolor'][col(hs[i])][col(s)] += 1
    if pa[i]:
        T['pahead'][pa[i] // 10][s // 10] += 1
        T['patail'][pa[i] % 10][s % 10] += 1
        T['pazod'][zod(pa[i], 0)][zod(s, 0)] += 1
    T['ptail'][pe[i] % 10][s % 10] += 1
    T['ppar'][pe[i] % 2][s % 2] += 1
    T['phead'][pe[i] % 10][s // 10] += 1
    overall[s] += 1

def prob(tab, key, val, nvals, alpha=1.0):
    row = tab.get(key)
    if not row:
        return 1.0 / nvals
    tot = sum(row.values())
    return (row.get(val, 0) + alpha) / (tot + alpha * nvals)

def score_c(c, i):
    lp = 0.0
    x = 1
    if hs[i]:
        lp += 1.0 * __import__('math').log(prob(T['hkhead'], hs[i] // 10, c // 10, 5))
        lp += 1.0 * __import__('math').log(prob(T['hktail'], hs[i] % 10, c % 10, 10))
        lp += 1.0 * __import__('math').log(prob(T['hkcolor'], col(hs[i]), col(c), 3))
    if pa[i]:
        lp += 0.8 * __import__('math').log(prob(T['pahead'], pa[i] // 10, c // 10, 5))
        lp += 0.8 * __import__('math').log(prob(T['patail'], pa[i] % 10, c % 10, 10))
    lp += 0.6 * __import__('math').log(prob(T['ptail'], pe[i] % 10, c % 10, 10))
    lp += 0.4 * __import__('math').log(prob(T['ppar'], pe[i] % 2, c % 2, 2))
    lp += 0.4 * __import__('math').log(prob(T['phead'], pe[i] % 10, c // 10, 5))
    return lp

start = 400
hit = {24: 0, 28: 38}
tot = 0
for i in range(start, n):
    sc = [(score_c(c, i), c) for c in CODES]
    order = [c for _, c in sorted(sc, key=lambda x: (-x[0], x[1]))]
    for k in hit:
        if sp[i] in order[:k]:
            hit[k] += 1
    tot += 1
    upd(i)
print('朴素贝叶斯乘积排序 n=%d 起%d' % (tot, start))
for k in (24, 28, 38):
    print('  top%d %.2f%%' % (k, (hit.get(k, 0) * 100.0 / tot)))
