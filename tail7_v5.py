"""7 尾 v5：v1 特征 + 多配置集成 + 逐尾校准 + 锚尾强制入选，验证段选法再留出检验。"""
import json
import numpy as np

ROOT = '/home/user/Doubao/chats/38439444654576130/'
dr = json.load(open(ROOT + 'ao_draws.json', encoding='utf-8'))
dr.sort(key=lambda r: (r['date'], r['period']))
BURN, N = 300, len(dr)
tails = np.array([int(r['sp']) % 10 for r in dr])
pms = [[int(n) % 10 for n in r['nums']] for r in dr]
anchors = np.array([((int(r['nums'][0])) + int(r['nums'][1])) % 10 for r in dr])
dates = [r['date'] for r in dr]
FEAT = {}


def feats(i):
    if i in FEAT:
        return FEAT[i]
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
    FEAT[i] = F
    return F


def fit(a, b, l2, iters=350, lr=0.4):
    X = np.concatenate([feats(k) for k in range(a, b)])
    Y = np.repeat([1.0 if tails[k] == t else 0.0 for k in range(a, b) for t in range(10)], 1)
    X = X.reshape(-1, 10)  # no-op 保证维度
    w = np.zeros(10)
    n = b - a
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ w))
        w -= lr * (X.T @ (p - Y) / len(X) + l2 * w)
    return w


CFGS = [(300, 0.03), (800, 0.01), (2164, 0.03), (500, 0.02)]
R_REFIT = 100


def scores(i, cache):
    """多配置平均概率 + 可选校准。"""
    if 'w' not in cache or i - cache['last'] >= R_REFIT:
        ws = []
        for Wn, l2 in CFGS:
            key = (Wn, l2, i // R_REFIT)
            if key not in cache:
                cache[key] = fit(max(0, i - Wn), i, l2)
            ws.append(cache[key])
        cache['w'] = ws
        cache['last'] = i
    F = feats(i)
    p = np.mean([1 / (1 + np.exp(-(F @ w))) for w in cache['w']], axis=0)
    return p


def run(a, b, calib=False, force_anchor=False, win_cal=200):
    cache = {}
    hit = tot = 0
    cp = np.zeros((win_cal, 10))  # 记录过去各尾预测概率
    ch = np.zeros((win_cal, 10))  # 实际命中
    ptr = 0
    for i in range(a, b):
        p = scores(i, cache)
        if calib and i > a + 20:
            exp_hit = cp.mean(axis=0) * win_cal + 5
            act = ch.sum(axis=0) + 5
            p = p * (act / exp_hit)
        # 用最近 win_cal 期的预测/命中修正
        pick = np.argsort(-p)[:7].tolist()
        if force_anchor and anchors[i] not in pick:
            pick = np.argsort(-p)[:6].tolist() + [int(anchors[i])]
        ok = tails[i] in set(pick)
        hit += ok
        tot += 1
        for t in range(10):
            cp[ptr, t] = p[t]
            ch[ptr, t] = 1.0 if tails[i] == t else 0.0
        ptr = (ptr + 1) % win_cal
    return hit, tot


if __name__ == '__main__':
    VAL = (1400, 1814)
    best = None
    for calib in (False, True):
        for fa in (False, True):
            h, t = run(VAL[0], VAL[1], calib, fa)
            r = h / t
            print('  calib=%-5s forceAnchor=%-5s 验证 %.2f%% (%d/%d)' % (calib, fa, r * 100, h, t), flush=True)
            if best is None or r > best[0]:
                best = (r, calib, fa)
    print('\n验证最优：%.2f%% calib=%s forceAnchor=%s' % (best[0] * 100, best[1], best[2]), flush=True)
    h, t = run(1814, N, best[1], best[2])
    print('留出段 %d/%d = %.2f%%' % (h, t, h * 100.0 / t), flush=True)
    h, t = run(BURN, N, best[1], best[2])
    print('全窗口 %d/%d = %.2f%%' % (h, t, h * 100.0 / t), flush=True)
