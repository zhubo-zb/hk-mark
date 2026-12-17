# -*- coding: utf-8 -*-
import json
import numpy as np
from collections import Counter, defaultdict

ao = sorted(json.load(open("ao_all.json")), key=lambda r: (r["lotteryDate"], int(r["period"])))
te = [int(r["ns"]) for r in ao]
per = [int(r["period"]) for r in ao]
N = len(te)
START = 201
ALL = list(range(1, 50))
R = {}


def chi2(obs):
    obs = np.asarray(obs, dtype=float)
    rs = obs.sum(1, keepdims=True)
    cs = obs.sum(0, keepdims=True)
    tot = obs.sum()
    exp = rs @ cs / tot
    safe = np.where(exp == 0, 1, exp)
    return float(((obs - exp) ** 2 / safe).sum()), (obs.shape[0] - 1) * (obs.shape[1] - 1), exp


def crit(df, a=0.05):
    # 卡方临界值近似（Wilson-Hilferty）
    z = 1.6449 if a == 0.05 else 2.3263
    return df * (1 - 2 / (9 * df) + z * (2 / (9 * df)) ** 0.5) ** 3


# ---------- 1. 尾转移矩阵 ----------
M = np.zeros((10, 10), dtype=int)
for i in range(START, N):
    M[te[i - 1] % 10][te[i] % 10] += 1
c2, df, exp = chi2(M)
res = (M - exp) / np.sqrt(np.where(exp == 0, 1, exp))
R["trans"] = dict(matrix=M.tolist(), chi2=round(c2, 2), df=df, crit=round(crit(df), 1),
                  res=[[round(float(x), 2) for x in row] for row in res])

# ---------- 2. Δ 分布 ----------
D = Counter((te[i] % 10 - te[i - 1] % 10) % 10 for i in range(START, N))
n = N - START
R["delta"] = {int(k): [int(D[k]), round(D[k] / n * 100, 2)] for k in range(10)}
R["same_tail"] = [int(D[0]), round(D[0] / n * 100, 2)]
R["near_tail"] = [int(D[1] + D[9]), round((D[1] + D[9]) / n * 100, 2)]

# ---------- 3. 期号尾 → 特码尾 ----------
M2 = np.zeros((10, 10), dtype=int)
for i in range(START, N):
    M2[per[i] % 10][te[i] % 10] += 1
c2b, df2, exp2 = chi2(M2)
res2 = (M2 - exp2) / np.sqrt(np.where(exp2 == 0, 1, exp2))
R["period_tail"] = dict(matrix=M2.tolist(), chi2=round(c2b, 2), df=df2, crit=round(crit(df2), 1),
                        res=[[round(float(x), 2) for x in row] for row in res2])

# ---------- 4. 期号尾 == 特码尾 的同尾率 ----------
same = sum(1 for i in range(START, N) if per[i] % 10 == te[i] % 10)
R["period_same_tail"] = [same, round(same / n * 100, 2)]
byr = {}
for i in range(START, N):
    r = per[i] % 10
    byr.setdefault(r, [0, 0])
    byr[r][1] += 1
    if r == te[i] % 10:
        byr[r][0] += 1
R["period_same_tail_by_r"] = {int(k): [v[0], v[1], round(v[0] / v[1] * 100, 2)] for k, v in sorted(byr.items())}

# ---------- 5. 期号 mod 49 出现的频率 ----------
hit = sum(1 for i in range(START, N) if te[i] == per[i] % 49 + 1)
R["period_num"] = [hit, round(hit / n * 100, 2)]

# ---------- 6. 策略回测 ----------
def run(fn):
    h = t = 0
    nc = 0
    for i in range(START, N):
        p = fn(i)
        if not p:
            continue
        t += 1
        nc += len(p)
        if te[i] in p:
            h += 1
    return h, t, round(h / t * 100, 2), round(nc / t, 1)


def pool_from_tails(tails, freq):
    cand = [v for v in ALL if v % 10 in tails]
    return sorted(cand, key=lambda v: (-freq[v], v))[:13]


cum = {v: 0 for v in ALL}
for x in te[:START]:
    cum[x] += 1
# 逐期累计频次（只用于排序，不构成前视）
pref = []
c = [0] * 50
for x in te:
    pref.append(c[:])
    c[x] += 1

S = []
# A 组：上期尾 + Δ
for d in range(10):
    S.append((f"上期尾+{d} 全套", lambda i, d=d: [v for v in ALL if (v % 10 - te[i - 1] % 10) % 10 == d]))
# B 组：重尾+邻尾
S.append(("上期尾、上期尾±1", lambda i: [v for v in ALL if (v % 10 - te[i - 1] % 10) % 10 in (0, 1, 9)]))
S.append(("上期尾±1（不含本身）", lambda i: [v for v in ALL if (v % 10 - te[i - 1] % 10) % 10 in (1, 9)]))
S.append(("上期尾+3..+7（五尾）", lambda i: [v for v in ALL if (v % 10 - te[i - 1] % 10) % 10 in (3, 4, 5, 6, 7)]))
# C 组：期号尾 → 该尾全套
for r in range(10):
    S.append((f"押期号尾{r}的尾", lambda i, r=r: [v for v in ALL if v % 10 == (per[i] % 10 if per[i] % 10 == r else -1)]))
# D 组：期号尾的三尾组合（历史最优，事后选，用于看上限）
best = {}
for r in range(10):
    cnt = Counter()
    for i in range(START, N):
        if per[i] % 10 == r:
            cnt[te[i] % 10] += 1
    tot = sum(cnt.values())
    best[r] = [t for t in sorted(cnt, key=lambda x: -cnt[x])][:3]
S.append(("期号尾→历史最优3尾（事后）", lambda i: [v for v in ALL if v % 10 in best[per[i] % 10]]))

res_list = []
for name, fn in S:
    h, t, r_, avg = run(fn)
    res_list.append(dict(name=name, hits=h, n=t, rate=r_, avg=avg, adj=round(r_ - avg / 46 * 100, 2)))
R["strats"] = res_list

# ---------- 7. 期号尾 → 最优 3 尾 的样本外 ----------
oos = {}
for r in range(10):
    first = Counter()
    second = Counter()
    for i in range(START, N):
        if per[i] % 10 == r:
            (first if i < 1200 else second)[te[i] % 10] += 1
    top = sorted(first, key=lambda x: -first[x])[:3]
    tot = sum(second.values())
    oos[r] = round(sum(v for k, v in second.items() if k in top) / tot * 100, 2) if tot else 0
h = t = 0
for i in range(1200, N):
    r = per[i] % 10
    top = sorted(first[r] if False else [], key=lambda x: -x)
R["oos_tail"] = oos

json.dump(R, open("tail_trans.json", "w"), ensure_ascii=False, indent=1)
print("done")
