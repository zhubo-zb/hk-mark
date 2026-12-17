# -*- coding: utf-8 -*-
import json
from collections import defaultdict

D = json.load(open("ao_all.json"))[::-1]
N = len(D)
ts = [int(r["numberList"][6]["number"]) for r in D]
ps = [[int(x["number"]) for x in r["numberList"][:6]] for r in D]
per = [int(r["period"]) for r in D]
wd = [r["weekday"] for r in D]

START = 201
W = list(range(START, N))
CUT = 1200


def gap(t, tail):
    g = 0
    for i in range(t - 1, -1, -1):
        if ts[i] % 10 == tail:
            return g
        g += 1
    return g


def cnt(t, tail, w):
    return sum(1 for i in range(t - w, t) if ts[i] % 10 == tail)


def span(t):
    a = ps[t] + [ts[t]]
    return max(a) - min(a)


def feats(t):
    f = {}
    for k in (6, 9):
        f["缺%d期" % k] = min(gap(t, k), 12)
        for w in (5, 10, 20, 30):
            f["近%d期出%d次数" % (w, k)] = cnt(t, k, w)
        f["上期是%d尾" % k] = 1 if ts[t - 1] % 10 == k else 0
        f["上上期是%d尾" % k] = 1 if ts[t - 2] % 10 == k else 0
    f["上期特码尾"] = ts[t - 1] % 10
    f["上期特码大小"] = 1 if ts[t - 1] >= 25 else 0
    f["上期特码单双"] = ts[t - 1] % 2
    f["期号尾"] = per[t] % 10
    f["和值尾"] = sum(ps[t - 1]) % 10
    f["跨度"] = span(t - 1)
    f["星期"] = wd[t]
    return f


# 目标
res = {}
for tail in (6, 9):
    y = [1 if ts[t] % 10 == tail else 0 for t in range(N)]
    base = sum(y[t] for t in W) / len(W)
    rows = {}
    for t in W:
        for name, v in feats(t).items():
            rows.setdefault(name, {}).setdefault(v, []).append(y[t])
    out = []
    for name, buckets in rows.items():
        for val, arr in buckets.items():
            n = len(arr)
            if n < 40:
                continue
            p = sum(arr) / n
            out.append(dict(feat=name, val=val, n=n, p=p))
    out.sort(key=lambda r: -r["p"])
    res["tail%d" % tail] = dict(base=base, rows=out)

json.dump(res, open("timing_raw.json", "w"), ensure_ascii=False)

for tail in (6, 9):
    r = res["tail%d" % tail]
    print("=== 尾 %d 基准出现率 %.2f%%（保本线 10.87%%）===" % (tail, r["base"] * 100))
    for row in r["rows"][:10]:
        lift = row["p"] / r["base"]
        print("  %-16s=%-3s n=%4d 条件%6.2f%% 提升%.2fx 每元%+7.2f%%" %
              (row["feat"], row["val"], row["n"], row["p"] * 100, lift, row["p"] * 46 / 5 - 1))
    print("  --- 最差 5 ---")
    for row in r["rows"][-5:]:
        print("  %-16s=%-3s n=%4d 条件%6.2f%% 每元%+7.2f%%" %
              (row["feat"], row["val"], row["n"], row["p"] * 100, row["p"] * 46 / 5 - 1))
    print()
