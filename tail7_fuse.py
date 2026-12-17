"""生产 38 码池密度 + 尾模型概率融合，找 7 尾最优组合（滚动无前视，分年 + 留出段）。"""
import json
import numpy as np

ROOT = '/home/user/Doubao/chats/38439444654576130/'
dr = json.load(open(ROOT + 'ao_draws.json', encoding='utf-8'))
dr.sort(key=lambda r: (r['date'], r['period']))
m38 = json.load(open(ROOT + 'm38_auto.json', encoding='utf-8'))
hist = m38['hist']
aligned = dr[-len(hist):]
BURN = 300
N = len(aligned)
tails = np.array([int(x[2]) % 10 for x in hist])
pms = [[int(n) % 10 for n in r['nums']] for r in aligned]
anchors = np.array([((int(r['nums'][0])) + int(r['nums'][1])) % 10 for r in aligned])
dates = [r['date'] for r in aligned]


def pool_counts(s):
    c = np.zeros(10)
    for v in str(s).split():
        c[int(v) % 10] += 1
    return c


CNT = np.array([pool_counts(x[3]) for x in hist])


def feats(i):
    F = np.zeros((10, 10))
    lt = tails[i - 1] if i > 0 else 0
    for t in range(10):
        c20 = float(np.sum(tails[max(0, i - 20):i] == t)) / 20
        c50 = float(np.sum(tails[max(0, i - 50):i] == t)) / 50
        c100 = float(np.sum(tails[max(0, i - 100):i] == t)) / 100
        gap = 0
        for k in range(i - 1, max(-1, i - 60), -1):
            if tails[k] == t:
                break
            gap += 1
        p20 = sum(row.count(t) for row in pms[max(0, i - 20):i]) / 120
        p50 = sum(row.count(t) for row in pms[max(0, i - 50):i]) / 300
        fl = sum(1 for k in range(1, i) if tails[k - 1] == lt and tails[k] == t)
        bs = sum(1 for k in range(1, i) if tails[k - 1] == lt)
        F[t] = [c20, c50, c100, min(gap, 40) / 40.0, p20, p50,
                (fl + 2) / (bs + 20.0) * 10,
                1.0 if min(abs(t - lt), 10 - abs(t - lt)) == 1 else 0.0,
                1.0 if t == anchors[i] else 0.0,
                1.0 if abs(t - anchors[i]) <= 3 else 0.0]
    return F


def fit(a, b, l2=0.03, iters=350, lr=0.4):
    X = np.concatenate([feats(k) for k in range(a, b)])
    Y = np.array([1.0 if tails[k] == t else 0.0 for k in range(a, b) for t in range(10)])
    w = np.zeros(10)
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ w))
        w -= lr * (X.T @ (p - Y) / len(X) + l2 * w)
    return w


# 预计算滚动概率（每 100 期重训，300 期窗）
P = np.full((N, 10), 0.1)
w = None
for i in range(BURN, N):
    if w is None or (i - BURN) % 100 == 0:
        w = fit(max(0, i - 300), i)
    P[i] = 1 / (1 + np.exp(-feats(i) @ w))
print('尾模型概率就绪', flush=True)

rules = {
    '纯池密度': lambda i, lam: CNT[i] * 1.0,
    '密度+概率0.5': lambda i, lam: CNT[i] / CNT[i].max() + 0.5 * P[i],
    '密度+概率1.0': lambda i, lam: CNT[i] / CNT[i].max() + 1.0 * P[i],
    '密度+概率2.0': lambda i, lam: CNT[i] / CNT[i].max() + 2.0 * P[i],
    '概率+密度0.5': lambda i, lam: P[i] + 0.5 * CNT[i] / CNT[i].max(),
    '纯尾模型': lambda i, lam: P[i],
    '锚尾': lambda i, lam: np.array([1.0 if abs(t - anchors[i]) <= 3 else 0.0 for t in range(10)]),
}

for name, fn in rules.items():
    hit = tot = 0
    yr = {}
    hold_hit = hold_tot = 0
    for i in range(BURN, N):
        s = fn(i, 0)
        pick = set(np.argsort(-s)[:7].tolist())
        ok = tails[i] in pick
        hit += ok
        tot += 1
        yr.setdefault(dates[i][:4], [0, 0])
        yr[dates[i][:4]][1] += 1
        yr[dates[i][:4]][0] += ok
        if i >= 1814:
            hold_hit += ok
            hold_tot += 1
    print('\n[%s] 全窗口 %d/%d = %.2f%% | 留出 %d/%d = %.2f%%' % (
        name, hit, tot, hit * 100.0 / tot, hold_hit, hold_tot, hold_hit * 100.0 / hold_tot))
    print('   分年: ' + ' · '.join('%s %.2f%%' % (y, yr[y][0] * 100.0 / yr[y][1]) for y in sorted(yr)))
