"""用 38 码模型的每码评分聚合出 7 尾，回测与锚尾/纯尾模型对比。"""
import json
import numpy as np

ROOT = '/home/user/Doubao/chats/38439444654576130/'
dr = json.load(open(ROOT + 'ao_draws.json', encoding='utf-8'))
dr.sort(key=lambda r: (r['date'], r['period']))
BURN, N = 300, len(dr)
key = [(r['date'], int(r['period'])) for r in dr]
tails = np.array([int(r['sp']) % 10 for r in dr])
nums = [[int(n) for n in r['nums']] for r in dr]
anchors = np.array([(nums[i][0] + nums[i][1]) % 10 for i in range(N)])
dates = [r['date'] for r in dr]

dump = json.load(open('/tmp/sc38.json', encoding='utf-8'))
per = {}
for row in dump:
    per.setdefault((row['d'], int(row['p'])), []).append(row)
print('dump 期数', len(per), '目标期数', N, '| 覆盖', sum(1 for k in key if k in per))

aggs = {}


def agg_of(rows):
    """每尾 4 个聚合值：max sc、sum sc、池内码数、池内最高 sc。"""
    A = np.zeros((10, 4))
    for r in rows:
        t = int(r['c']) % 10
        A[t, 0] = max(A[t, 0], r['sc'])
        A[t, 1] += r['sc']
        if r['pool']:
            A[t, 2] += 1
            A[t, 3] = max(A[t, 3], r['sc'])
    return A


for k in key:
    if k in per:
        aggs[k] = agg_of(per[k])

for col, name in ((0, 'max sc'), (1, 'sum sc'), (3, '池内最高 sc'), (2, '池内码数')):
    hit = tot = 0
    for i in range(BURN, N):
        A = aggs.get(key[i])
        if A is None:
            continue
        pick = set(np.argsort(-A[:, col])[:7].tolist())
        hit += 1 if tails[i] in pick else 0
        tot += 1
    print('索引 %-12s 7 尾命中 %d/%d = %.2f%%' % (name, hit, tot, hit * 100.0 / tot))

# 组合：sum sc 与 max sc 归一后相加
hit = tot = 0
for i in range(BURN, N):
    A = aggs.get(key[i])
    if A is None:
        continue
    s = A[:, 1] / (A[:, 1].max() or 1) + A[:, 0] / (A[:, 0].max() or 1)
    hit += 1 if tails[i] in set(np.argsort(-s)[:7].tolist()) else 0
    tot += 1
print('索引 sum+max 合成分 7 尾 %d/%d = %.2f%%' % (hit, tot, hit * 100.0 / tot))
