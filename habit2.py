# -*- coding: utf-8 -*-
import json
import numpy as np
from scipy.stats import chi2 as chi2dist

ao = sorted(json.load(open("ao_all.json")), key=lambda r: (r["lotteryDate"], int(r["period"])))
te = np.array([int(r["ns"]) for r in ao], dtype=float)
dates = [r["lotteryDate"] for r in ao]
N = len(te)
R = {}


def hurst(x):
    x = np.asarray(x, dtype=float)
    xs, ys = [], []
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
        xs.append(np.log(w))
        ys.append(np.log(np.mean(rs)))
    return float(np.polyfit(xs, ys, 1)[0])


H0 = hurst(te)
rng = np.random.default_rng(2026)
sim = [hurst(rng.permutation(te)) for _ in range(200)]
sim = np.array(sim)
R["hurst_null"] = dict(obs=round(H0, 4), null_mean=round(float(sim.mean()), 4),
                       null_sd=round(float(sim.std()), 4),
                       p=round(float((np.sum(sim >= H0) + 1) / (len(sim) + 1)), 3),
                       q95=round(float(np.percentile(sim, 95)), 4))

# FFT 峰零分布
x = te - te.mean()
sp = np.abs(np.fft.rfft(x)) ** 2
sp[0] = 0
obs_ratio = float(sp.max() / sp[1:].mean())
sim_ratio = []
for _ in range(200):
    y = rng.permutation(te) - te.mean()
    s2 = np.abs(np.fft.rfft(y)) ** 2
    s2[0] = 0
    sim_ratio.append(float(s2.max() / s2[1:].mean()))
sim_ratio = np.array(sim_ratio)
R["fft_null"] = dict(obs=round(obs_ratio, 2), null_mean=round(float(sim_ratio.mean()), 2),
                     null_sd=round(float(sim_ratio.std()), 2),
                     p=round(float((np.sum(sim_ratio >= obs_ratio) + 1) / 201), 3))

# 开奖间隔天数 → 特码
from datetime import date
ds = [date(int(d[:4]), int(d[5:7]), int(d[8:10])) for d in dates]
gap = [(ds[i] - ds[i - 1]).days for i in range(1, N)]
gp = {}
for i in range(1, N):
    gp.setdefault(gap[i - 1], [0] * 5)
    v = te[i]
    g = 0 if v <= 10 else (1 if v <= 20 else (2 if v <= 30 else (3 if v <= 40 else 4)))
    gp[gap[i - 1]][g] += 1
R["gap_days"] = {int(k): dict(n=sum(v), seg=v,
                              rate=[round(x / sum(v) * 100, 2) for x in v]) for k, v in sorted(gp.items())}
# 卡方
keys = [k for k in sorted(gp) if sum(gp[k]) > 50]
M = np.array([gp[k] for k in keys], dtype=float)
rs = M.sum(1, keepdims=True); cs = M.sum(0, keepdims=True); e = rs @ cs / M.sum()
q = float(((M - e) ** 2 / np.where(e == 0, 1, e)).sum())
df = (M.shape[0] - 1) * (M.shape[1] - 1)
R["gap_days"]["chi2"] = round(q, 2)
R["gap_days"]["df"] = df
R["gap_days"]["p"] = round(float(1 - chi2dist.cdf(q, df)), 4)
R["gap_days"]["rows"] = keys

# 尾序列 Ljung-Box 补充
def acf(x, h):
    x = np.asarray(x, dtype=float); x = x - x.mean(); n = len(x)
    den = np.dot(x, x)
    return np.array([np.dot(x[:n - k], x[k:]) / den for k in range(1, h + 1)])


def lb(x, h=20):
    x = np.asarray(x, dtype=float); x = x - x.mean(); n = len(x)
    r = acf(x, h)
    q = n * (n + 2) * np.sum(r ** 2 / (n - np.arange(1, h + 1)))
    return float(q), float(1 - chi2dist.cdf(q, h))


R["lb_tail"] = lb(te % 10)
R["lb_seg"] = lb(np.digitize(te, [11, 21, 31, 41]).astype(float))

json.dump(R, open("habit2.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(R, ensure_ascii=False, indent=1)[:2500])
