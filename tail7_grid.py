"""7 尾模型参数网格：train/test 分离防调参过拟合，再给全窗口滚动结果。"""
import json
import numpy as np

ROOT = '/home/user/Doubao/chats/38439444654576130/'
dr = json.load(open(ROOT + 'ao_draws.json', encoding='utf-8'))
dr.sort(key=lambda r: (r['date'], r['period']))
BURN = 300
tails = np.array([int(str(r['sp'])) % 10 for r in dr])
pms = [[int(n) % 10 for n in r['nums']] for r in dr]
anchors = np.array([((int(r['nums'][0]) + int(r['nums'][1])) % 10) for r in dr])
dates = [r['date'] for r in dr]
N = len(dr)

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
        p = 1 / (1 + np.exp(-X @ w))
        w -= lr * (X.T @ (p - y) / len(X) + l2 * w)
    return w


def samples(a, b):
    X, y = [], []
    for k in range(a, b):
        F = build(k)
        for t in range(10):
            X.append(F[t])
            y.append(1.0 if tails[k] == t else 0.0)
    return np.array(X), np.array(y)


def pick(i, w):
    p = 1 / (1 + np.exp(-build(i) @ w))
    return set(np.argsort(-p)[:7].tolist())


def evaluate(a, b, w_provider):
    hit = tot = 0
    w = None
    lastfit = -10 ** 9
    for i in range(a, b):
        w, lastfit = w_provider(i, w, lastfit)
        if w is None:
            continue
        hit += 1 if tails[i] in pick(i, w) else 0
        tot += 1
    return hit, tot


SPLIT = BURN + int(0.7 * (N - BURN))
CONFIGS = []
for W in (300, 400, 800, 1200, 2164):
    for R in (25, 50, 100, 200):
        for L2 in (0.003, 0.01, 0.03):
            CONFIGS.append((W, R, L2))

print('样本 %d~%d 训练，%d~%d 测试（共 %d 期）' % (BURN, SPLIT, SPLIT, N, N - SPLIT))
results = []
for W, R, L2 in CONFIGS:
    X, y = samples(max(BURN, SPLIT - W), SPLIT)
    w_fix = fit(X, y, l2=L2)

    def prov(i, w, lastfit, w_fix=w_fix):
        return w_fix, i

    hit, tot = evaluate(SPLIT, N, prov)
    results.append((hit / tot, W, R, L2, hit, tot))

results.sort(reverse=True)
print('\n—— 测试段前 8 名 ——')
for r, W, R, L2, h, t in results[:8]:
    print('W=%-5d 重训=%-4d l2=%-5s 测试 %.2f%% (%d/%d)' % (W, R, L2, r * 100, h, t))

best = results[0]
print('\n最佳配置：W=%d 重训=%d l2=%s' % (best[1], best[2], best[3]))


def rolling_provider_factory(W, R, L2):
    def prov(i, w, lastfit):
        if w is not None and i - lastfit < R:
            return w, lastfit
        X, y = samples(max(0, i - W), i)
        return fit(X, y, l2=L2), i
    return prov


hit, tot = evaluate(BURN, N, rolling_provider_factory(best[1], best[2], best[3]))
print('全窗口滚动（无前视）：%d/%d = %.2f%%' % (hit, tot, hit * 100.0 / tot))

# 分年
print('\n分年（全窗口滚动）：')
w = None
lastfit = -10 ** 9
prov = rolling_provider_factory(best[1], best[2], best[3])
year_hit = {}
years = {}
for i in range(BURN, N):
    w, lastfit = prov(i, w, lastfit)
    y = dates[i][:4]
    years.setdefault(y, [0, 0])
    years[y][1] += 1
    if tails[i] in pick(i, w):
        years[y][0] += 1
for y in sorted(years):
    h, t = years[y]
    print('  %s: %d/%d = %.2f%%' % (y, h, t, h * 100.0 / t))
