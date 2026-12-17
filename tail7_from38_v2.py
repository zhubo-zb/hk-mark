"""38 码池尾密度做 7 尾：分布体检 + 并列规则 + 分年，确认不是前视或错配。"""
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

A = {}
for k, rows in per.items():
    M = np.zeros((10, 3))
    for r in rows:
        t = int(r['c']) % 10
        if r['pool']:
            M[t, 0] += 1
            M[t, 1] = max(M[t, 1], r['sc'])
        M[t, 2] += r['sc']
    A[k] = M

# 1) 每期池内尾数（有多少尾至少一个码在池里）
nz = [int((A[key[i]][:, 0] > 0).sum()) for i in range(BURN, N) if key[i] in A]
print('每期池覆盖尾数：min %d max %d 均值 %.2f' % (min(nz), max(nz), sum(nz) / len(nz)))

# 2) 特码所在尾在“池密度”排名中的位置分布（1=最高）
rank_hist = np.zeros(11)
for i in range(BURN, N):
    M = A.get(key[i])
    if M is None:
        continue
    order = np.argsort(-(M[:, 0] * 100 + M[:, 1]))   # 先按池内码数，再按最高 sc
    r = int(np.where(order == tails[i])[0][0]) + 1
    rank_hist[r] += 1
cnt = rank_hist.sum()
print('\n特尾在按池密度排序中的位次（1 最好）：')
cum = 0
for r in range(1, 11):
    cum += rank_hist[r]
    print('  第 %2d 位：%4d 期 %5.2f%%  前 %d 位累计 %.2f%%' % (r, rank_hist[r], rank_hist[r] / cnt * 100, r, cum / cnt * 100))

# 3) 并列规则对比：纯密度 / 密度+最高sc / 密度×sc均值
variants = {
    '纯池密度': lambda M: M[:, 0] * 1000,
    '密度+最高sc': lambda M: M[:, 0] * 1000 + M[:, 1] * 100,
    '密度*sc均值': lambda M: M[:, 0] * (M[:, 2] / np.maximum(M[:, 0], 1)),
    '密度+sc总和': lambda M: M[:, 0] * 1000 + M[:, 2],
}
for name, fn in variants.items():
    hit = tot = 0
    yr = {}
    for i in range(BURN, N):
        M = A.get(key[i])
        if M is None:
            continue
        pick = set(np.argsort(-fn(M))[:7].tolist())
        ok = tails[i] in pick
        hit += ok
        tot += 1
        yr.setdefault(dates[i][:4], [0, 0])
        yr[dates[i][:4]][1] += 1
        yr[dates[i][:4]][0] += ok
    print('\n[%s] %d/%d = %.2f%%' % (name, hit, tot, hit * 100.0 / tot))
    for y in sorted(yr):
        h, t = yr[y]
        print('   %s %d/%d = %.2f%%' % (y, h, t, h * 100.0 / t))
