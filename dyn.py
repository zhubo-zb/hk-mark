# -*- coding: utf-8 -*-
import json
import numpy as np

ao = sorted(json.load(open("ao_all.json")), key=lambda r: (r["lotteryDate"], int(r["period"])))
te = [int(r["ns"]) for r in ao]
yr = [int(r["year"]) for r in ao]
N = len(te)
ST = 201
SPLIT = 1200
R = {}

def pool_of(ts):
    return set(v for v in range(1, 50) if v % 10 in ts)


def run(fn, name):
    hit = 0
    tot = 0
    sizes = []
    pick_log = []
    for t in range(ST, N):
        ts = fn(t)
        if not ts:
            continue
        p = pool_of(ts)
        tot += 1
        hit += te[t] in p
        sizes.append(len(p))
        pick_log.append("".join(str(x) for x in sorted(ts)))
    if tot == 0:
        return dict(name=name, n=0)
    avg = float(np.mean(sizes))
    rate = hit / tot
    segs = []
    for lo, hi in ((ST, SPLIT), (SPLIT, N), (ST, N)):
        h = n = 0
        for t in range(lo, hi):
            ts = fn(t)
            if not ts:
                continue
            n += 1
            h += te[t] in pool_of(ts)
        segs.append(round((h / n * 46.0 / avg - 1) * 100, 2) if n else 0)
    # 八段
    ed = np.linspace(ST, N, 9).astype(int)
    e8 = []
    for i in range(8):
        h = n = 0
        for t in range(ed[i], ed[i + 1]):
            ts = fn(t)
            if not ts:
                continue
            n += 1
            h += te[t] in pool_of(ts)
        e8.append(round((h / n * 46.0 / avg - 1) * 100, 1) if n else 0)
    # 换尾频率
    chg = sum(1 for i in range(1, len(pick_log)) if pick_log[i] != pick_log[i - 1])
    return dict(name=name, n=tot, hit=hit, rate=round(rate * 100, 2),
                size=round(avg, 1), all=segs[2], a=segs[0], b=segs[1],
                min3=min(segs), e8=e8, switch=round(chg / max(1, len(pick_log) - 1) * 100, 1),
                last=pick_log[-1])


def freq(t, w):
    c = [0] * 10
    for i in range(max(0, t - w), t):
        c[te[i] % 10] += 1
    return c


def gap(t):
    g = [999] * 10
    for tl in range(10):
        for i in range(t - 1, max(-1, t - 400), -1):
            if te[i] % 10 == tl:
                g[tl] = t - 1 - i
                break
    return g


def topk(arr, k, big=True):
    idx = sorted(range(10), key=lambda i: (-arr[i] if big else arr[i]))
    return set(idx[:k])


# 纯动态
for w in (20, 50, 100):
    R["h%d" % w] = run(lambda t, w=w: topk(freq(t, w), 3, True), "近%d期热3尾" % w)
    R["c%d" % w] = run(lambda t, w=w: topk(freq(t, w), 3, False), "近%d期冷3尾" % w)
R["gmax"] = run(lambda t: topk(gap(t), 3, True), "遗漏最大3尾")
R["gmin"] = run(lambda t: topk(gap(t), 3, False), "遗漏最小3尾")
R["p3"] = run(lambda t: {(te[t - 1] % 10), (te[t - 1] % 10 + 3) % 10, (te[t - 1] % 10 + 6) % 10}, "上期尾+3+6")
R["pq"] = run(lambda t: {(te[t - 1] % 10), (te[t - 1] % 10 + 5) % 10, (te[t - 1] % 10 + 1) % 10}, "上期尾+5+1")
R["p012"] = run(lambda t: ({0, 3, 6, 9} if te[t - 1] % 10 in (0, 3, 6, 9) else
                           ({1, 4, 7} if te[t - 1] % 10 in (1, 4, 7) else {2, 5, 8})), "上期尾同路整组")
R["p012r"] = run(lambda t: ({0, 3, 6, 9} if te[t - 1] % 10 in (1, 4, 7) else
                            ({1, 4, 7} if te[t - 1] % 10 in (2, 5, 8) else {2, 5, 8})), "上期尾异路整组")

# 69 固定 + 第三尾动态
BASE = {6, 9}
R["b_h20"] = run(lambda t: BASE | {sorted(range(10), key=lambda i: -freq(t, 20)[i] if i not in BASE else 99)[0]}, "69+热20第三尾")
R["b_c20"] = run(lambda t: BASE | {sorted(range(10), key=lambda i: freq(t, 20)[i] if i not in BASE else 999)[0]}, "69+冷20第三尾")
R["b_gmax"] = run(lambda t: BASE | {max((i for i in range(10) if i not in BASE), key=lambda i: gap(t)[i])}, "69+遗漏最大第三尾")
R["b_p3"] = run(lambda t: BASE | {((te[t - 1] % 10) + 3) % 10 if ((te[t - 1] % 10) + 3) % 10 not in BASE else ((te[t - 1] % 10) + 1) % 10}, "69+上期尾+3")
R["b_last"] = run(lambda t: BASE | {te[t - 1] % 10}, "69+上期尾")

# 四尾内部轮换（0/3/6/9 里取 3）
R["rot4"] = run(lambda t: list({0, 3, 6, 9} - {(0, 3, 6, 9)[((t - ST) // 7) % 4]}), "0369四尾轮换取三")
R["rot4b"] = run(lambda t: list({0, 3, 6, 9} - {(0, 3, 6, 9)[((t - ST) // 20) % 4]}), "0369四尾轮换(20期)")

# 固定参照
R["fix069"] = run(lambda t: {0, 6, 9}, "固定 069")
R["fix69"] = run(lambda t: {6, 9}, "固定 69")
R["fix369"] = run(lambda t: {3, 6, 9}, "固定 369")
R["fix0369"] = run(lambda t: {0, 3, 6, 9}, "固定 0369")

# 当前各信号给出的下一期
cur = dict(
    h20=sorted(topk(freq(N, 20), 3, True)),
    c20=sorted(topk(freq(N, 20), 3, False)),
    gmax=sorted(topk(gap(N), 3, True)),
    p3=sorted({(te[-1] % 10), (te[-1] % 10 + 3) % 10, (te[-1] % 10 + 6) % 10}),
    p012=sorted({0, 3, 6, 9} if te[-1] % 10 in (0, 3, 6, 9) else ({1, 4, 7} if te[-1] % 10 in (1, 4, 7) else {2, 5, 8})),
    last=te[-1] % 10,
    f20=freq(N, 20),
    gap=gap(N),
)
R["current"] = cur

json.dump(R, open("dyn.json", "w"), ensure_ascii=False)
