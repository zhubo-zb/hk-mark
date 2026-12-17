"""7 尾 v4b：listwise softmax（10 个候选共享权重）+ 26 特征；滚动无前视。"""
import json, datetime, bisect
import numpy as np

ROOT = '/home/user/Doubao/chats/38439444654576130/'
dr = json.load(open(ROOT + 'ao_draws.json', encoding='utf-8'))
hk = json.load(open(ROOT + 'hk_draws.json', encoding='utf-8'))
dr.sort(key=lambda r: (r['date'], r['period']))
hk.sort(key=lambda r: r['date'])
BURN, N = 300, len(dr)
tails = np.array([int(r['sp']) % 10 for r in dr])
nums = [[int(n) for n in r['nums']] for r in dr]
pms = [[n % 10 for n in row] for row in nums]
anchors = np.array([(nums[i][0] + nums[i][1]) % 10 for i in range(N)])
dates = [r['date'] for r in dr]
month = [datetime.date.fromisoformat(d).month for d in dates]
wd = [datetime.date.fromisoformat(d).weekday() for d in dates]
hk_dates = [r['date'] for r in hk]
hk_tails = np.array([int(r['sp']) % 10 for r in hk])
hk_pos = [bisect.bisect_right(hk_dates, d) - 1 for d in dates]
NF = 26
FEAT = {}


def feats(i):
    if i in FEAT:
        return FEAT[i]
    F = np.zeros((10, NF))
    lt = tails[i - 1] if i > 0 else 0
    lt2 = tails[i - 2] if i > 1 else 0
    lt3 = tails[i - 3] if i > 2 else 0
    hist = tails[max(0, i - 100):i]
    pm_last = pms[i - 1] if i else [0]
    pm_min, pm_max = min(pm_last), max(pm_last)
    pm_sum = sum(pm_last) % 10
    pm_range = (max(pm_last) - min(pm_last)) % 10
    hp = hk_pos[i]
    hk_last = int(hk_tails[hp]) if hp >= 0 else 0
    hk20 = hk_tails[max(0, hp - 19):hp + 1] if hp >= 0 else np.array([0])
    all_cnt = np.bincount(tails[:i], minlength=10) / max(1, i) * 10
    for t in range(10):
        c20 = float(np.sum(tails[max(0, i - 20):i] == t)) / 20
        c50 = float(np.sum(tails[max(0, i - 50):i] == t)) / 50
        c100 = float(np.sum(hist == t)) / 100
        gap = 0
        for k in range(i - 1, max(-1, i - 60), -1):
            if tails[k] == t:
                break
            gap += 1
        p20 = sum(row.count(t) for row in pms[max(0, i - 20):i]) / 120
        p50 = sum(row.count(t) for row in pms[max(0, i - 50):i]) / 300
        fl = sum(1 for k in range(max(1, i - 200), i) if tails[k - 1] == lt and tails[k] == t)
        bs = sum(1 for k in range(max(1, i - 200), i) if tails[k - 1] == lt)
        F[t] = [c20, c50, c100, min(gap, 40) / 40.0, p20, p50,
                (fl + 2) / (bs + 20.0) * 10,
                1.0 if t == lt else 0.0,
                1.0 if t == lt2 else 0.0,
                1.0 if t == lt3 else 0.0,
                1.0 if t == (lt + lt2) % 10 else 0.0,
                1.0 if t == abs(lt - lt2) else 0.0,
                1.0 if min(abs(t - lt), 10 - abs(t - lt)) == 1 else 0.0,
                1.0 if t == hk_last else 0.0,
                1.0 if t == (hk_last + lt) % 10 else 0.0,
                float(np.sum(hk20 == t)) / max(1, len(hk20)),
                1.0 if t == pm_min else 0.0,
                1.0 if t == pm_max else 0.0,
                1.0 if t == pm_sum else 0.0,
                1.0 if t == pm_range else 0.0,
                1.0 if t == anchors[i] else 0.0,
                1.0 if abs(t - anchors[i]) <= 3 else 0.0,
                float(all_cnt[t]),
                1.0 if (wd[i] in (5, 6) and t >= 5) else 0.0,
                1.0 if wd[i] == 6 else 0.0,
                float(month[i]) / 12.0]
    FEAT[i] = F
    return F


def fit_range(a, b, l2=0.02, iters=600, lr=0.5):
    Xs = np.concatenate([feats(k) for k in range(a, b)])         # (m*10, NF)
    Ys = np.zeros((b - a, 10))
    Ys[np.arange(b - a), tails[a:b]] = 1
    w = np.zeros(NF)
    m = b - a
    for _ in range(iters):
        Z = (Xs @ w).reshape(m, 10)
        Z -= Z.max(axis=1, keepdims=True)
        E = np.exp(Z)
        P = E / E.sum(axis=1, keepdims=True)
        d = (P - Ys).ravel() / m
        w -= lr * (Xs.T @ d + l2 * w)
    return w


def rolling(a, b, Wn, R, l2, lam_anchor=0.0):
    w, last, hit, tot = None, -10 ** 9, 0, 0
    for i in range(a, b):
        if w is None or i - last >= R:
            w = fit_range(max(0, i - Wn), i, l2=l2)
            last = i
        z = feats(i) @ w
        if lam_anchor:
            z = z + lam_anchor * np.array([1.0 if abs(t - anchors[i]) <= 3 else 0.0 for t in range(10)])
        hit += 1 if tails[i] in set(np.argsort(-z)[:7].tolist()) else 0
        tot += 1
    return hit, tot


if __name__ == '__main__':
    print('特征数', NF, '样本', N, flush=True)
    VAL = (1400, 1814)
    best = None
    for Wn in (300, 400, 600, 1000, 2164):
        for R in (50, 100):
            for l2 in (0.01, 0.03, 0.06):
                h, t = rolling(VAL[0], VAL[1], Wn, R, l2)
                r = h / t
                print('  W=%-4d R=%-3d l2=%-4s 验证 %.2f%%' % (Wn, R, l2, r * 100), flush=True)
                if best is None or r > best[0]:
                    best = (r, Wn, R, l2)
    print('\n验证最优 %.2f%% W=%d R=%d l2=%s' % (best[0] * 100, best[1], best[2], best[3],), flush=True)
    h, t = rolling(1814, N, best[1], best[2], best[3])
    print('留出段 %d/%d = %.2f%%' % (h, t, h * 100.0 / t), flush=True)
    h, t = rolling(BURN, N, best[1], best[2], best[3])
    print('全窗口 %d/%d = %.2f%%' % (h, t, h * 100.0 / t), flush=True)
