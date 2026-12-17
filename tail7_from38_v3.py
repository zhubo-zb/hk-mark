"""池密度 7 尾：泄漏体检（池命中率是否=89.09%）+ 并列规则/λ 融合 + 6/7/8 尾覆盖。"""
import json
import numpy as np

ROOT = '/home/user/Doubao/chats/38439444654576130/'
dr = json.load(open(ROOT + 'ao_draws.json', encoding='utf-8'))
dr.sort(key=lambda r: (r['date'], r['period']))
BURN, N = 300, len(dr)
key = [(r['date'], int(r['period'])) for r in dr]
tails = np.array([int(r['sp']) % 10 for r in dr])
dates = [r['date'] for r in dr]

per = {}
for row in json.load(open('/tmp/sc38.json', encoding='utf-8')):
    per.setdefault((row['d'], int(row['p'])), []).append(row)

pool_hit = pool_n = 0
M38 = {}
for k, rows in per.items():
    cnt = np.zeros(10)
    mx = np.zeros(10)
    hit_cur = None
    for r in rows:
        t = int(r['c']) % 10
        if r['pool']:
            cnt[t] += 1
            mx[t] = max(mx[t], r['sc'])
        if r['hit']:
            hit_cur = r['c']
    M38[k] = (cnt, mx)

for i in range(BURN, N):
    k = key[i]
    if k not in per:
        continue
    rows = per[k]
    pool_n += 1
    if any(r['pool'] and int(r['c']) == int(dr[i]['sp']) for r in rows):
        pool_hit += 1
print('池命中（特在 38 码池内）：%d/%d = %.2f%%  ← 应与 89.09%% 一致，否则说明 dump 有前视' % (
    pool_hit, pool_n, pool_hit * 100.0 / pool_n))

cnts = np.array([M38[key[i]][0] for i in range(BURN, N) if key[i] in M38])
print('每期各尾池内码数分布：均值 %.2f · 0 码尾数均值 %.2f · 5 码以上尾数均值 %.2f' % (
    cnts.sum(axis=1).mean() / 10.0, (cnts == 0).sum(axis=1).mean(), (cnts >= 5).sum(axis=1).mean()))

# 位次分布
rh = np.zeros(11)
for i in range(BURN, N):
    k = key[i]
    if k not in M38:
        continue
    cnt, mx = M38[k]
    order = np.argsort(-(cnt * 1000 + mx * 100))
    r = int(np.where(order == tails[i])[0][0]) + 1
    rh[r] += 1
c = rh.sum()
print('\n特尾按池内码数排序的位次：')
cum = 0
for r in range(1, 11):
    cum += rh[r]
    print('  第%2d位 %4.1f%% → 前%d位累计 %.2f%%' % (r, rh[r] / c * 100, r, cum / c * 100))

for n_pick in (6, 7, 8):
    hit = tot = 0
    for i in range(BURN, N):
        k = key[i]
        if k not in M38:
            continue
        cnt, mx = M38[k]
        pick = set(np.argsort(-(cnt * 1000 + mx * 100))[:n_pick].tolist())
        hit += 1 if tails[i] in pick else 0
        tot += 1
    print('%d 尾：%d/%d = %.2f%%' % (n_pick, hit, tot, hit * 100.0 / tot))

# 纯密度（忽略 sc 并列）
for n_pick in (7,):
    hit = tot = 0
    for i in range(BURN, N):
        k = key[i]
        if k not in M38:
            continue
        cnt, _ = M38[k]
        pick = set(np.argsort(-cnt)[:n_pick].tolist())
        hit += 1 if tails[i] in pick else 0
        tot += 1
    print('纯密度 %d 尾：%d/%d = %.2f%%' % (n_pick, hit, tot, hit * 100.0 / tot))
