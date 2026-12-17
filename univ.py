# -*- coding: utf-8 -*-
"""全部方法族的正/反配对实验：同一口径 2247 期 walk-forward"""
import json, statistics
import numpy as np

ao = sorted(json.load(open("ao_all.json")), key=lambda r: (r["lotteryDate"], int(r["period"])))
te = [int(r["ns"]) for r in ao]
N = len(te)
V = 49
START = 201

# ---------- 预计算 ----------
occ = np.zeros((N, V + 1), dtype=np.int32)
for i in range(N):
    occ[i, te[i]] = 1
P = np.vstack([np.zeros(V + 1, dtype=np.int32), np.cumsum(occ, axis=0)])  # P[i] = 前 i 期频次

lastpos = np.zeros((N + 1, V + 1), dtype=np.int32)
for i in range(N):
    lastpos[i + 1] = lastpos[i]
    lastpos[i + 1, te[i]] = i + 1

COLOR = [0] * (V + 1)
for r in ao:
    nl = r.get("numberList") or []
    for o in nl:
        v = int(o["number"])
        COLOR[v] = int(o.get("color") or 0)

Z26 = ['马', '蛇', '龙', '兔', '虎', '牛', '鼠', '猪', '狗', '鸡', '猴', '羊']
CNY = {2020: '2020-01-25', 2021: '2021-02-12', 2022: '2022-02-01', 2023: '2023-01-22',
       2024: '2024-02-10', 2025: '2025-01-29', 2026: '2026-02-17', 2027: '2027-02-06'}



def cny_year(d):
    y = int(d[:4])
    return y if d >= CNY[y] else y - 1


def zodiac_row(d):
    """返回 dict 号->生肖 的映射，按该期日期所属农历年"""
    cy = cny_year(d)
    shift = (2026 - cy) % 12
    m = {}
    for n in range(1, V + 1):
        m[n] = Z26[((n - 1) % 12 + shift) % 12]
    return m


ZMAP = [zodiac_row(ao[i]["lotteryDate"]) for i in range(N)]

ALL = list(range(1, V + 1))


def cum(i):
    return P[i]


def win(i, w):
    a = max(0, i - w)
    return P[i] - P[a]


def tails_of(freq):
    d = {}
    for v in range(1, V + 1):
        d[v % 10] = d.get(v % 10, 0) + int(freq[v])
    return d


def pick(cand, score, k, rev=False):
    """按 score 排序取前 k；rev=True 取最冷（分数最低）"""
    cand = [v for v in cand if 1 <= v <= V]
    s = sorted(cand, key=lambda v: (score(v), v), reverse=not rev)
    return s[:k]


def by_score(freq_arr, rev=False):
    return lambda v: int(freq_arr[v])


# ---------- 族构造 ----------
def tail_pool(i, w, hot, k=13):
    f = win(i, w) if w else cum(i)
    tf = tails_of(f)
    order = sorted(tf.keys(), key=lambda t: (tf[t], t), reverse=hot)
    picktails = order[:3]
    cand = [v for v in ALL if v % 10 in picktails]
    return pick(cand, by_score(f, rev=not hot), k, rev=not hot)


def notail_pool(i, w, hot, k=13):
    """热尾的补：排除最热 3 尾，在剩下号里取热"""
    f = win(i, w) if w else cum(i)
    tf = tails_of(f)
    order = sorted(tf.keys(), key=lambda t: (tf[t], t), reverse=hot)
    ex = set(order[:3])
    cand = [v for v in ALL if v % 10 not in ex]
    return pick(cand, by_score(f), k)


def num_pool(i, w, hot, k=13):
    f = win(i, w) if w else cum(i)
    return pick(ALL, by_score(f, rev=not hot), k, rev=not hot)


def miss_pool(i, longest=True, k=13):
    mp = lastpos[i]
    def score(v):
        return (i - mp[v]) if longest else -((i - mp[v]) if mp[v] else 10 ** 6)
    return pick(ALL, score, k, rev=False)


def zpool(i, hot, k=13, nsx=3):
    """生肖：统计各肖累计出现，取最热/最冷 nsx 个肖，里面取热号"""
    f = cum(i)
    zc = {}
    zm = ZMAP[i]
    for v in ALL:
        z = zm[v]
        zc[z] = zc.get(z, 0) + int(f[v])
    order = sorted(zc.keys(), key=lambda z: (zc[z], z), reverse=hot)
    sel = set(order[:nsx])
    cand = [v for v in ALL if zm[v] in sel]
    return pick(cand, lambda v: int(f[v]), k, rev=False)


def six_pool(i, hot, k=25):
    f = cum(i)
    zc = {}
    zm = ZMAP[i]
    for v in ALL:
        z = zm[v]
        zc[z] = zc.get(z, 0) + int(f[v])
    order = sorted(zc.keys(), key=lambda z: (zc[z], z), reverse=hot)
    sel = set(order[:6])
    return [v for v in ALL if zm[v] in sel]


def color_pool(i, same=True, k=13):
    pc = COLOR[te[i - 1]]
    cand = [v for v in ALL if (COLOR[v] == pc) == same]
    return pick(cand, by_score(cum(i)), k)


def size_pool(i, small=True, k=13):
    cand = [v for v in ALL if (v <= 24) == small]
    return pick(cand, by_score(win(i, 120)), k)


def road_pool(i, same=True, k=13):
    pr = te[i - 1] % 3
    cand = [v for v in ALL if (v % 3 == pr) == same]
    return pick(cand, by_score(cum(i)), k)


def span_pool(i, near=True, k=13, d=15):
    p = te[i - 1]
    cand = [v for v in ALL if (abs(v - p) <= d) == near]
    return pick(cand, by_score(cum(i)), k)


def follow_tail_pool(i, follow=True, k=13):
    """上期 7 个号涉及的尾"""
    tails = set()
    for o in ao[i - 1].get("numberList") or []:
        tails.add(int(o["number"]) % 10)
    cand = [v for v in ALL if (v % 10 in tails) == follow]
    return pick(cand, by_score(cum(i)), k)


def delta_pool(i, exclude=False, k=13):
    """Delta 系统：上期特码 ±1..±5"""
    p = te[i - 1]
    ds = set()
    for d in range(1, 6):
        for n in (p - d, p + d):
            if 1 <= n <= V:
                ds.add(n)
    if exclude:
        cand = [v for v in ALL if v not in ds]
    else:
        cand = [v for v in ds]
    return pick(cand, by_score(cum(i)), k)


# ---------- 跑 ----------
STRATS = [
    ("T1 尾 cum 热3尾", "尾数", lambda i: tail_pool(i, 0, True)),
    ("T2 尾 cum 冷3尾（反）", "尾数", lambda i: tail_pool(i, 0, False)),
    ("T3 尾 w120 热3尾", "尾数", lambda i: tail_pool(i, 120, True)),
    ("T4 尾 w120 冷3尾（反）", "尾数", lambda i: tail_pool(i, 120, False)),
    ("T5 排除热3尾取热（反）", "尾数", lambda i: notail_pool(i, 120, True)),
    ("N1 号 cum 最热13", "号码", lambda i: num_pool(i, 0, True)),
    ("N2 号 cum 最冷13（反）", "号码", lambda i: num_pool(i, 0, False)),
    ("N3 号 w60 最热13", "号码", lambda i: num_pool(i, 60, True)),
    ("N4 号 w60 最冷13（反）", "号码", lambda i: num_pool(i, 60, False)),
    ("N5 遗漏最久13", "号码", lambda i: miss_pool(i, True)),
    ("N6 遗漏最短13（反）", "号码", lambda i: miss_pool(i, False)),
    ("Z1 冷3肖取热13", "生肖", lambda i: zpool(i, False)),
    ("Z2 热3肖取热13（反）", "生肖", lambda i: zpool(i, True)),
    ("Z3 冷6肖25码", "生肖", lambda i: six_pool(i, False)),
    ("Z4 热6肖25码（反）", "生肖", lambda i: six_pool(i, True)),
    ("C1 上期同波色取热13", "波色", lambda i: color_pool(i, True)),
    ("C2 上期异波色取热13（反）", "波色", lambda i: color_pool(i, False)),
    ("S1 小号区取热13", "大小", lambda i: size_pool(i, True)),
    ("S2 大号区取热13（反）", "大小", lambda i: size_pool(i, False)),
    ("L1 与上期同路13", "路", lambda i: road_pool(i, True)),
    ("L2 与上期异路13（反）", "路", lambda i: road_pool(i, False)),
    ("D1 距上期近13", "跨度", lambda i: span_pool(i, True)),
    ("D2 距上期远13（反）", "跨度", lambda i: span_pool(i, False)),
    ("F1 跟上期尾取热13", "跟尾", lambda i: follow_tail_pool(i, True)),
    ("F2 躲上期尾取热13（反）", "跟尾", lambda i: follow_tail_pool(i, False)),
    ("M1 Delta 邻域取热13", "组合", lambda i: delta_pool(i, False)),
    ("M2 排除 Delta 邻域（反）", "组合", lambda i: delta_pool(i, True)),
]

out = []
for name, fam, fn in STRATS:
    hits = 0
    tot = 0
    ncode = 0
    R = []
    cur = 0
    for i in range(START, N):
        pool = fn(i)
        ncode += len(pool)
        tot += 1
        if te[i] in pool:
            hits += 1
            if cur:
                R.append(cur)
                cur = 0
        else:
            cur += 1
    if cur:
        R.append(cur)
    avg = ncode / tot
    rate = hits / tot * 100
    out.append(dict(name=name, fam=fam, hits=hits, n=tot, rate=round(rate, 2),
                    avg=round(avg, 1), adj=round(rate - avg / 46 * 100, 2),
                    longest=max(R) if R else 0,
                    meanr=round(statistics.mean(R), 2) if R else 0))

json.dump(out, open("univ.json", "w"), ensure_ascii=False, indent=1)
out.sort(key=lambda r: -r["adj"])
print(f"{'策略':<26}{'码':>5}{'命中':>8}{'每元':>8}{'最长连错':>7}")
print("-" * 60)
for r in out:
    print(f"{r['name']:<26}{r['avg']:>5.1f}{r['rate']:>7.2f}%{r['adj']:>+7.2f}%{r['longest']:>7}")
print()
print("=== 每元过 0 的 ===")
for r in out:
    if r["adj"] > 0:
        print(f"  {r['name']:<26}{r['avg']:>5.1f}码 {r['rate']:.2f}% 每元{r['adj']:+.2f}%")
