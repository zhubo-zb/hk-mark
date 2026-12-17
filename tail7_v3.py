"""7 尾模型 v3：v1 特征集 + 锚尾融合权重 λ 的滚动扫描；验证段选参、留出段与全窗口报告。"""
import json
import numpy as np

ROOT = '/home/user/Doubao/chats/38439444654576130/'
dr = json.load(open(ROOT + 'ao_draws.json', encoding='utf-8'))
dr.sort(key=lambda r: (r['date'], r['period']))
BURN = 300
N = len(dr)
tails = np.array([int(str(r['sp'])) % 10 for r in dr])
pms = [[int(n) % 10 for n in r['nums']] for r in dr]
anchors = np.array([((int(r['nums'][0])) + int(r['nums'][1])) % 10 for r in dr])
dates = [r['date'] for r in dr]

FEAT = {}


def build(i):
    if i in FEAT:
        return FEAT[i]
    F = np.zeros((10, 10))
    last_tail = tails[i - 1] if i > 0 else 0
    for t in range(10):
        c20 = int(np.sum(tails[max(0, i - 20):i] == t))
        c50 = int(np.sum(tails[max(0, i - 50):i] == t))
        c100 = int(np.sum(tails[max(0, i - 100):i] == t))
        gap = 0
        for k in range(i - 1, max(-1, i - 60), -1):
            if tails[k] == t:
                break
            gap += 1
        p20 = sum(pms[k].count(t) for k in range(max(0, i - 20), i))
        p50 = sum(pms[k].count(t) for k in range(max(0, i - 50), i))
        fromlast = sum(1 for k in range(1, i) if tails[k - 1] == last_tail and tails[k] == t)
        base = sum(1 for k in range(1, i) if tails[k - 1] == last_tail)
        nb = 1.0 if min(abs(t - last_tail), 10 - abs(t - last_tail)) == 1 else 0.0
        F[t] = [c20 / 20.0, c50 / 50.0, c100 / 100.0, min(gap, 40) / 40.0,
                p20 / 120.0, p50 / 300.0, (fromlast + 2) / (base + 20.0) * 10.0,
                nb, 1.0 if t == anchors[i] else 0.0, 1.0 if abs(t - anchors[i]) <= 3 else 0.0]
    FEAT[i] = F
    return F


def fit(X, y, iters=400, lr=0.4, l2=0.01):
    w = np.zeros(X.shape[1])
    for _ in range(iters):
        r = 1 / (1 + np.exp(-X @ w))
        w -= lr * (X.T @ (r - y) / len(X) + l2 * w)
    return w


def samples(a, b):
    X, y = [], []
    for k in range(a, b):
        F = build(k)
        for t in range(10):
            X.append(F[t])
            y.append(1.0 if tails[k] == t else 0.0)
    return np.array(X), np.array(y)


def run(a, b, W, L2, R, lam):
    w, last, hit, tot = None, -10 ** 9, 0, 0
    for i in range(a, b):
        if w is None or i - last >= R:
            X, y = samples(max(0, i - W), i)
            w = fit(X, y, l2=L2)
            last = i
        p = 1 / (1 + np.exp(-build(i) @ w))
        if lam:
            p = p + lam * np.array([1.0 if abs(t - anchors[i]) <= 3 else 0.0 for t in range(10)])
        pick = set(np.argsort(-p)[:7].tolist())
        hit += 1 if tails[i] in pick else 0
        tot += 1
    return hit, tot


VAL = (1400, 1814)
HOLD = (1814, N)

best = None
for W in (250, 300, 400, 600):
    for L2 in (0.02, 0.03, 0.05):
        for R in (50, 100, 200):
            for lam in (0.0, 0.10, 0.20):
                h, t = run(VAL[0], VAL[1], W, L2, R, lam)
                r = h / t
                if best is None or r > best[0]:
                    best = (r, W, L2, R, lam)
print('验证段最优：%.2f%%  W=%d l2=%s R=%d λ=%s' % (best[0] * 100, best[1], best[2], best[3], best[4]))

h, t = run(HOLD[0], HOLD[1], best[1], best[2], best[3], best[4])
print('留出段 %d~%d：%d/%d = %.2f%%' % (HOLD[0], HOLD[1], h, t, h * 100.0 / t))
h, t = run(BURN, N, best[1], best[2], best[3], best[4])
print('全窗口滚动：%d/%d = %.2f%%' % (h, t, h * 100.0 / t))

# 基线：锚尾±3
h = sum(1 for i in range(BURN, N) if tails[i] in {(anchors[i] + d + 10) % 10 for d in range(-3, 4)})
print('锚尾±3 全窗口：%d/%d = %.2f%%' % (h, N - BURN, h * 100.0 / (N - BURN)))

# 分年（最优配置）
yr = {}
w, last = None, -10 ** 9
for i in range(BURN, N):
    if w is None or i - last >= best[3]:
        X, y = samples(max(0, i - best[1]), i)
        w = fit(X, y, l2=best[2])
        last = i
    p = 1 / (1 + np.exp(-build(i) @ w))
    if best[4]:
        p = p + best[4] * np.array([1.0 if abs(t - anchors[i]) <= 3 else 0.0 for t in range(10)])
    ok = tails[i] in set(np.argsort(-p)[:7].tolist())
    yr.setdefault(dates[i][:4], [0, 0])
    yr[dates[i][:4]][1] += 1
    yr[dates[i][:4]][0] += ok
print('\n分年：')
for y in sorted(yr):
    h, t = yr[y]
    print('  %s: %d/%d = %.2f%%' % (y, h, t, h * 100.0 / t))
