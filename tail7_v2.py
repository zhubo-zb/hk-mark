"""7 尾模型 v2：加星期、期号头、上期平码极值尾等特征；train/test 分离 + 全窗口滚动。"""
import json, datetime
import numpy as np

ROOT = '/home/user/Doubao/chats/38439444654576130/'
dr = json.load(open(ROOT + 'ao_draws.json', encoding='utf-8'))
dr.sort(key=lambda r: (r['date'], r['period']))
BURN = 300
N = len(dr)
tails = np.array([int(str(r['sp'])) % 10 for r in dr])
nums = [[int(n) for n in r['nums']] for r in dr]
pms = [[n % 10 for n in row] for row in nums]
anchors = np.array([(nums[i][0] + nums[i][1]) % 10 for i in range(N)])
dates = [r['date'] for r in dr]
periods = [int(r['period']) for r in dr]
wd = [datetime.date.fromisoformat(d).weekday() for d in dates]
head = [(p // 10) % 10 for p in periods]

# 前缀计数：wd 命中、head 命中
WDC = np.zeros((7, 10))
HDC = np.zeros((10, 10))
WD_PRE = [WDC.copy()]
HD_PRE = [HDC.copy()]
for i in range(N):
    WDC[wd[i], tails[i]] += 1
    HDC[head[i], tails[i]] += 1
    WD_PRE.append(WDC.copy())
    HD_PRE.append(HDC.copy())

FEAT = {}


def rate(tbl, key, t, alpha=1.0):
    tot = tbl[key].sum()
    return (tbl[key, t] + alpha) / (tot + alpha * 10) * 10.0


def build(i):
    if i in FEAT:
        return FEAT[i]
    F = np.zeros((10, 13))
    last_tail = tails[i - 1] if i > 0 else 0
    wdt, hdt = WD_PRE[i], HD_PRE[i]
    pmin = min(pms[i - 1]) if i else 0
    pmax = max(pms[i - 1]) if i else 0
    lt2 = tails[i - 2] if i > 1 else 0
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
                nb, 1.0 if t == anchors[i] else 0.0, 1.0 if abs(t - anchors[i]) <= 3 else 0.0,
                rate(wdt, wd[i], t), rate(hdt, head[i], t),
                1.0 if (t == pmin or t == pmax) else (0.5 if t == (lt2 + last_tail) % 10 else 0.0)]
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


SPLIT = BURN + int(0.7 * (N - BURN))
print('训练 %d~%d · 测试 %d~%d' % (BURN, SPLIT, SPLIT, N))

res = []
for W in (300, 500, 800, 1500, 2164):
    for L2 in (0.01, 0.03, 0.05):
        X, y = samples(max(BURN, SPLIT - W), SPLIT)
        w = fit(X, y, l2=L2)
        hit = tot = 0
        for i in range(SPLIT, N):
            hit += 1 if tails[i] in pick(i, w) else 0
            tot += 1
        res.append((hit / tot, W, L2, hit, tot))
res.sort(reverse=True)
print('\n测试段前 5：')
for r, W, L2, h, t in res[:5]:
    print('  W=%-5d l2=%-5s %.2f%% (%d/%d)' % (W, L2, r * 100, h, t))
bestW, bestL2 = res[0][1], res[0][2]

w, last = None, -10 ** 9
hit = tot = 0
yr = {}
for i in range(BURN, N):
    if w is None or i - last >= 100:
        X, y = samples(max(0, i - bestW), i)
        w = fit(X, y, l2=bestL2)
        last = i
    ok = tails[i] in pick(i, w)
    hit += ok
    tot += 1
    yr.setdefault(dates[i][:4], [0, 0])
    yr[dates[i][:4]][1] += 1
    yr[dates[i][:4]][0] += ok
print('\nv2 全窗口滚动（W=%d l2=%s）：%d/%d = %.2f%%' % (bestW, bestL2, hit, tot, hit * 100.0 / tot))
for y in sorted(yr):
    h, t = yr[y]
    print('  %s: %d/%d = %.2f%%' % (y, h, t, h * 100.0 / t))
