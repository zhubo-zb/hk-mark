# -*- coding: utf-8 -*-
"""惯性与因果的完整检验：ACF / Ljung-Box / FFT / 二阶马尔可夫 / 游程 / 间隔 / Hurst / 漂移"""
import json
import numpy as np
from scipy.stats import chi2 as chi2dist

ao = sorted(json.load(open("ao_all.json")), key=lambda r: (r["lotteryDate"], int(r["period"])))
te = np.array([int(r["ns"]) for r in ao], dtype=float)
N = len(te)
R = {}

# ---------- A. 自相关 + Ljung-Box ----------
def acf(x, h):
    x = np.asarray(x, dtype=float)
    x = x - x.mean()
    n = len(x)
    den = np.dot(x, x)
    return np.array([np.dot(x[:n - k], x[k:]) / den for k in range(1, h + 1)])


def ljung_box(x, h=20):
    x = np.asarray(x, dtype=float)
    x = x - x.mean()
    n = len(x)
    r = acf(x, h)
    q = n * (n + 2) * np.sum(r ** 2 / (n - np.arange(1, h + 1)))
    return float(q), float(1 - chi2dist.cdf(q, h))


series = {
    "特码数值": te,
    "特码尾": te % 10,
    "大小(0/1)": (te >= 25).astype(float),
    "单双(0/1)": (te % 2).astype(float),
    "段位0-4": np.digitize(te, [11, 21, 31, 41]).astype(float),
}
R["acf"] = {}
for k, v in series.items():
    r = acf(v, 30)
    q, p = ljung_box(v, 20)
    R["acf"][k] = dict(r=[round(float(x), 4) for x in r],
                       maxabs=round(float(np.max(np.abs(r))), 4),
                       lb_q=round(q, 2), lb_p=round(p, 4),
                       band=round(1.96 / np.sqrt(len(v)), 4))

# ---------- B. 49 个号 / 10 个尾 的 0-1 序列 Ljung-Box ----------
def indicator(vec, v):
    return (vec == v).astype(float)


ps_num, ps_tail = [], []
for v in range(1, 50):
    q, p = ljung_box(indicator(te, v), 20)
    ps_num.append(p)
for t in range(10):
    q, p = ljung_box(indicator(te % 10, t), 20)
    ps_tail.append(p)
R["ind_num"] = dict(pvals=[round(x, 4) for x in ps_num],
                    min_p=round(min(ps_num), 4),
                    n_below_05=sum(1 for x in ps_num if x < 0.05),
                    n_below_01=sum(1 for x in ps_num if x < 0.01),
                    expect_05=round(49 * 0.05, 1))
R["ind_tail"] = dict(min_p=round(min(ps_tail), 4),
                     n_below_05=sum(1 for x in ps_tail if x < 0.05),
                     expect_05=round(10 * 0.05, 1))

# ---------- C. FFT 谱 ----------
x = te - te.mean()
n = len(x)
sp = np.abs(np.fft.rfft(x)) ** 2
freqs = np.fft.rfftfreq(n)
sp[0] = 0
top_idx = np.argsort(sp)[-6:][::-1]
R["fft"] = dict(peaks=[dict(period=round(float(1 / freqs[i]), 2) if freqs[i] > 0 else 0,
                            power=round(float(sp[i]), 1),
                            frac=round(float(sp[i] / sp.sum() * 100), 2)) for i in top_idx],
                white_noise_mean=round(float(sp.mean()), 1))

# ---------- D. 二阶马尔可夫（尾） ----------
S = 10
M1 = np.zeros((S, S), dtype=int)
for i in range(1, N):
    M1[int(te[i - 1] % 10)][int(te[i] % 10)] += 1
M2 = np.zeros((S * S, S), dtype=int)
for i in range(2, N):
    M2[int(te[i - 2] % 10) * S + int(te[i - 1] % 10)][int(te[i] % 10)] += 1


def chi_test(M):
    M = M.astype(float)
    M = M[M.sum(1) > 0]
    rs = M.sum(1, keepdims=True)
    cs = M.sum(0, keepdims=True)
    e = rs @ cs / M.sum()
    q = float(((M - e) ** 2 / np.where(e == 0, 1, e)).sum())
    df = (M.shape[0] - 1) * (M.shape[1] - 1)
    return q, df, float(1 - chi2dist.cdf(q, df))


q1, d1, p1 = chi_test(M1)
q2, d2, p2 = chi_test(M2)
R["markov"] = dict(order1=[round(q1, 2), d1, round(p1, 4)],
                   order2=[round(q2, 2), d2, round(p2, 4)],
                   order2_rows=int((M2.sum(1) > 0).sum()))

# ---------- E. 游程检验 ----------
def runs_test(bits):
    bits = np.asarray(bits)
    n1 = int(bits.sum())
    n0 = len(bits) - n1
    runs = 1 + int(np.sum(bits[1:] != bits[:-1]))
    mu = 2 * n1 * n0 / (n1 + n0) + 1
    var = 2 * n1 * n0 * (2 * n1 * n0 - n1 - n0) / ((n1 + n0) ** 2 * (n1 + n0 - 1))
    z = (runs - mu) / np.sqrt(var)
    return dict(runs=runs, expect=round(mu, 1), z=round(float(z), 3), p=round(float(2 * (1 - 0.5 * (1 + np.math.erf(abs(z) / np.sqrt(2))))), 4))


R["runs"] = dict(big=runs_test(te >= 25), odd=runs_test(te % 2 == 1))

# ---------- F. 同号间隔 vs 几何分布 ----------
def gaps_of(v):
    idx = np.where(te == v)[0]
    if len(idx) < 5:
        return []
    return list(np.diff(idx))


allg = []
for v in range(1, 50):
    allg += gaps_of(v)
allg = np.array(allg)
p0 = 1 / 49
bins = [1, 2, 3, 4, 5, 7, 10, 15, 25, 50, 10000]
obs = [int(np.sum((allg >= bins[i]) & (allg < bins[i + 1]))) for i in range(len(bins) - 1)]
expc = []
for i in range(len(bins) - 1):
    a, b = bins[i], bins[i + 1]
    expc.append(len(allg) * ((1 - p0) ** (a - 1) - (1 - p0) ** (b - 1)))
oe = [(o - e) ** 2 / e for o, e in zip(obs, expc)]
qg = sum(oe)
dfg = len(obs) - 1
R["gaps"] = dict(bins=bins, obs=obs, exp=[round(e, 1) for e in expc],
                 chi2=round(qg, 2), df=dfg, p=round(float(1 - chi2dist.cdf(qg, dfg)), 4),
                 mean_gap=round(float(allg.mean()), 2), expect_mean=49.0)

# ---------- G. Hurst（R/S） ----------
def hurst(x):
    x = np.asarray(x, dtype=float)
    out = []
    for w in [16, 32, 64, 128, 256, 512]:
        segs = len(x) // w
        if segs < 4:
            continue
        rs = []
        for s in range(segs):
            seg = x[s * w:(s + 1) * w]
            seg = seg - seg.mean()
            c = np.cumsum(seg)
            Rr = c.max() - c.min()
            S = seg.std()
            if S > 0:
                rs.append(Rr / S)
        out.append((np.log(w), np.log(np.mean(rs))))
    a = np.polyfit([o[0] for o in out], [o[1] for o in out], 1)
    return round(float(a[0]), 4), [(int(np.exp(o[0])), round(o[1], 3)) for o in out]


H, pts = hurst(te)
R["hurst"] = dict(h=H, points=pts)

# ---------- H. 每号线性趋势（设备漂移） ----------
T = []
for v in range(1, 50):
    y = (te == v).astype(float)
    xs = np.arange(N)
    b = np.polyfit(xs, y, 1)[0]
    # 斜率显著性
    yh = np.polyval(np.polyfit(xs, y, 1), xs)
    resid = y - yh
    se = np.sqrt(np.sum(resid ** 2) / (N - 2) / np.sum((xs - xs.mean()) ** 2))
    tstat = b / se if se > 0 else 0
    T.append((v, b * N * 100, tstat))
T.sort(key=lambda x: -abs(x[2]))
R["trend"] = dict(top=[(v, round(b, 2), round(t, 2)) for v, b, t in T[:8]],
                  n_sig=sum(1 for _, _, t in T if abs(t) > 2.0),
                  expect_sig=round(49 * 0.0455, 1))

json.dump(R, open("habit.json", "w"), ensure_ascii=False, indent=1)
print("done")
