"""7 尾模型回测：用 genN 同口径（BURN=300 之后滚动、无前视）比锚尾±3 与模型评分。"""
import json, sys
import numpy as np

ROOT = '/home/user/Doubao/chats/38439444654576130/'
dr = json.load(open(ROOT + 'ao_draws.json', encoding='utf-8'))
dr.sort(key=lambda r: (r['date'], r['period']))
BURN = 300

tails = [int(str(r['sp'])) % 10 for r in dr]
pms = [[int(n) % 10 for n in r['nums']] for r in dr]
anchors = [((int(r['nums'][0]) + int(r['nums'][1])) % 10) for r in dr]

N = len(dr)


def build(i):
    """第 i 期（0 基）的 10 尾特征，只用 0..i-1 的历史。"""
    F = np.zeros((10, 9))
    last_tail = tails[i - 1] if i > 0 else 0
    for t in range(10):
        c20 = sum(1 for k in range(max(0, i - 20), i) if tails[k] == t)
        c50 = sum(1 for k in range(max(0, i - 50), i) if tails[k] == t)
        c100 = sum(1 for k in range(max(0, i - 100), i) if tails[k] == t)
        gap = 0
        for k in range(i - 1, max(-1, i - 60), -1):
            if tails[k] == t:
                break
            gap += 1
        p20 = sum(pms[k].count(t) for k in range(max(0, i - 20), i))
        p50 = sum(pms[k].count(t) for k in range(max(0, i - 50), i))
        fromlast = sum(1 for k in range(1, i) if tails[k - 1] == last_tail and tails[k] == t)
        base = sum(1 for k in range(1, i) if tails[k - 1] == last_tail)
        F[t] = [c20 / 20.0, c50 / 50.0, c100 / 100.0, min(gap, 40) / 40.0,
                p20 / 120.0, p50 / 300.0, (fromlast + 2) / (base + 20.0) * 10.0,
                1.0 if t == anchors[i] else 0.0, 1.0 if abs(t - anchors[i]) <= 3 else 0.0]
    return F


def fit_logit(X, y, w0=None, iters=300, lr=0.5, l2=0.01):
    w = np.zeros(X.shape[1]) if w0 is None else w0.copy()
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ w))
        g = X.T @ (p - y) / len(X) + l2 * w
        w -= lr * g
    return w


def score_weights(i):
    """用 0..i-1 的样本拟合（时间序列前推），至少 BURN 条。"""
    lo = max(0, i - 400)
    X, y = [], []
    for k in range(lo, i):
        F = build(k)
        for t in range(10):
            X.append(F[t])
            y.append(1.0 if tails[k] == t else 0.0)
    X = np.array(X)
    y = np.array(y)
    return fit_logit(X, y)


def run(mode):
    hits = 0
    total = 0
    w = None
    waged = 0
    for i in range(BURN, N):
        if mode == 'anchor':
            pick = {(anchors[i] + d + 10) % 10 for d in range(-3, 4)}
        else:
            if w is None or i - waged >= 100:
                w = score_weights(i)
                waged = i
            F = build(i)
            p = 1 / (1 + np.exp(-F @ w))
            pick = set(np.argsort(-p)[:7].tolist())
        hits += 1 if tails[i] in pick else 0
        total += 1
    return hits, total


for mode in ('anchor', 'model'):
    h, t = run(mode)
    print('%s: %d/%d = %.2f%%' % (mode, h, t, h * 100.0 / t))
