# -*- coding: utf-8 -*-
"""升级版模型：24 项特征 + LightGBM，走查式样本外，看九肖能到多少"""
import json, math, collections
import numpy as np
import lightgbm as lgb
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
N = len(rows); CMc = [codes_map(l) for l in lys]
ORDER = ['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
Z = np.array([ORDER.index(z) for z in zods]); NUM = np.array(nums)
RED = {1,2,7,8,12,13,18,19,23,24,29,30,34,35,40,45,46}
BLUE = {3,4,9,10,14,15,20,25,26,31,36,37,41,42,47,48}
def colv(n): return 0 if n in RED else (1 if n in BLUE else 2)
def segv(n): return (n - 1) // 7
def sumv(n): return sum(int(c) for c in str(n))

# ---- 累计计数 ----
Zc = np.zeros((N + 1, 12))
for t in range(N):
    Zc[t + 1] = Zc[t]
    Zc[t + 1, Z[t]] += 1
# 转移累计
PR = np.zeros(N)          # 上一期肖（t 用 t-1 的肖）
PR[1:] = Z[:-1].astype(float)
TRC = np.zeros((N + 1, 12, 12))
for t in range(1, N):
    TRC[t + 1] = TRC[t]
    TRC[t + 1, int(PR[t]), Z[t]] += 1

FEAT = np.zeros((N, 12, 24))
WS = [5, 10, 20, 30, 50, 80, 100]
dec = np.zeros(12); last = np.full(12, -1); 
for t in range(N):
    F = FEAT[t]
    for j, w in enumerate(WS):
        F[:, j] = Zc[t] - Zc[max(0, t - w)]
    F[:, 7] = np.minimum(t - 1 - last, 100) if t else 100
    F[:, 8] = dec
    F[:, 9] = Zc[t] - Zc[max(0, t - 5)]
    # 距离上期特肖的圈距
    if t:
        F[:, 10] = (np.arange(12) - Z[t - 1]) % 12
        # 近窗转移
        pz = int(Z[t - 1])
        F[:, 11] = (TRC[t, pz] - TRC[max(0, t - 200), pz])
        F[:, 12] = (TRC[t, pz] - TRC[max(0, t - 600), pz])
        ln = NUM[t - 1]; ln2 = NUM[t - 2] if t > 1 else NUM[t - 1]
        h10 = NUM[max(0, t - 10):t]; h20 = NUM[max(0, t - 20):t]
        tc10 = collections.Counter(int(x) % 10 for x in h10)
        tc20 = collections.Counter(int(x) % 10 for x in h20)
        cc = collections.Counter(colv(int(x)) for x in h10)
        sc = collections.Counter(segv(int(x)) for x in NUM[max(0, t - 14):t])
        mc = collections.Counter(sumv(int(x)) % 10 for x in h10)
        hot1 = set([k for k, _ in tc10.most_common(3)])
        hot2 = set([k for k, _ in tc20.most_common(3)])
        hcol = set([k for k, _ in cc.most_common(2)])
        hseg = set([k for k, _ in sc.most_common(2)])
        hsum = set([k for k, _ in mc.most_common(3)])
        for i, z in enumerate(ORDER):
            c = CMc[t][z]
            F[i, 13] = 1.0 / (1.0 + min(abs(int(ln) - x) for x in c))
            F[i, 14] = 1.0 / (1.0 + min(abs(int(ln2) - x) for x in c))
            F[i, 15] = sum(1 for x in c if x % 10 in hot1) / len(c)
            F[i, 16] = sum(1 for x in c if x % 10 in hot2) / len(c)
            F[i, 17] = sum(1 for x in c if colv(x) in hcol) / len(c)
            F[i, 18] = sum(1 for x in c if segv(x) in hseg) / len(c)
            F[i, 19] = sum(1 for x in c if sumv(x) % 10 in hsum) / len(c)
            F[i, 20] = len(c) / 5.0
            F[i, 21] = sum(1 for x in c if (x % 2) == (int(ln) % 2)) / len(c)
            F[i, 22] = sum(1 for x in c if (x > 24) == (int(ln) > 24)) / len(c)
            F[i, 23] = sum(1 for x in c if (x % 3) == (int(ln) % 3)) / len(c)
    for i in range(12):  # 更新状态
        pass
    z = Z[t]
    dec = dec * math.exp(-1 / 12.0)
    if z < 12:
        dec[z] += 1
    last[z] = t

# ---- 走查训练/预测 ----
import os
FEAT.npy if False else None
np.save('FEAT24.npy', FEAT)
Xs, ys, Ts = [], [], []
for t in range(60, N):
    truth = Z[t]
    for i in range(12):
        Xs.append(FEAT[t, i]); ys.append(1 if i == truth else 0); Ts.append(t)
X = np.array(Xs); Y = np.array(ys); T = np.array(Ts)
print('样本', X.shape)

P9 = np.zeros((N, 12)); OK = np.zeros(N, bool)
anchor = 300
while anchor < N:
    hi = min(anchor + 40, N)
    tr = T < anchor
    te = (T >= anchor) & (T < hi)
    if tr.sum() >= 2000 and te.sum() > 0:
        m = lgb.LGBMClassifier(n_estimators=220, learning_rate=0.06, num_leaves=15,
                               min_child_samples=60, subsample=0.9, colsample_bytree=0.85,
                               reg_lambda=1.0, verbose=-1)
        m.fit(X[tr], Y[tr])
        pr = m.predict_proba(X[te])[:, 1]
        for t in sorted(set(T[te].tolist())):
            P9[t] = pr[np.where(T[te] == t)[0]]
        OK[sorted(set(T[te].tolist()))] = True
    anchor += 40
print('覆盖期数', OK.sum())

def hot(w, t):
    s = np.zeros(12)
    for z in Z[max(0, t - w):t]: s[z] += 1
    return s
def ev(sel, tag):
    hits = 0; n = 0; nc = 0; ret = 0.0; mx = 0; cur = 0
    for t in range(100, N):
        if not OK[t]: continue
        z = sel(t); codes = sorted(sum([CMc[t][ORDER[i]] for i in z], []))
        h = NUM[t] in set(codes); nc += len(codes); n += 1
        if h: hits += 1; ret += 46.0 / len(codes) - 1.0; cur = 0
        else: ret -= 1.0; cur += 1; mx = max(mx, cur)
    print('%-26s 中%5.2f%% 均%4.1f码 每元%+6.2f%% 最长连错%d' % (tag, 100 * hits / n, nc / n, 100 * ret / n, mx))
    return dict(rate=hits / n, nc=nc / n, ret=ret / n, mx=mx, n=n)

def LR9(t): return list(np.argsort(-P9[t])[:9])
def BL(t, w=50):
    r1 = np.argsort(hot(w, t)); r2 = np.argsort(-P9[t])
    k1 = {int(z): i for i, z in enumerate(r1)}; k2 = {int(z): i for i, z in enumerate(r2)}
    return sorted(range(12), key=lambda z: k1[z] + k2[z])[:9]

r1 = ev(LR9, 'GBDT 九肖')
r2 = ev(lambda t: BL(t, 50), 'GBDT+冷50 九肖')
r3 = ev(lambda t: BL(t, 30), 'GBDT+冷30 九肖')
json.dump(dict(gbm=r1, gbm_cold50=r2, gbm_cold30=r3,
               next_prob=[(ORDER[i], float(P9[-1][i])) for i in range(12)] if OK[-1] else None),
          open('exp_gbm.json', 'w'), ensure_ascii=False)
np.save('P9.npy', P9); np.save('OK9.npy', OK)
print('写 exp_gbm.json / P9.npy')
