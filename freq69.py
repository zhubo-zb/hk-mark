# -*- coding: utf-8 -*-
import json
import random
from itertools import combinations

D = json.load(open("ao_all.json"))[::-1]
N = len(D)
ts = [int(r["numberList"][6]["number"]) for r in D]
per = [int(r["period"]) for r in D]

TAILS = {
    0: [10, 20, 30, 40], 1: [1, 11, 21, 31, 41], 2: [2, 12, 22, 32, 42],
    3: [3, 13, 23, 33, 43], 4: [4, 14, 24, 34, 44], 5: [5, 15, 25, 35, 45],
    6: [6, 16, 26, 36, 46], 7: [7, 17, 27, 37, 47], 8: [8, 18, 28, 38, 48],
    9: [9, 19, 29, 39, 49],
}
START = 201
W = list(range(START, N))


def size_of(ss):
    s = set()
    for k in ss:
        s |= set(TAILS[k])
    return len(s)


def run(name, fn):
    hit = 0
    sizes = 0
    seq = []
    prev = None
    sw = 0
    for t in W:
        ss = fn(t)
        sz = size_of(ss)
        sizes += sz
        good = (ts[t] % 10) in ss
        seq.append(1 if good else 0)
        hit += 1 if good else 0
        if prev is not None and ss != prev:
            sw += 1
        prev = ss
    tot = len(W)
    rate = hit / tot
    size = sizes / tot
    h = tot // 3
    a = sum(seq[:h]) / h
    b = sum(seq[h * 2:]) / (tot - h * 2)
    return dict(name=name, size=size, rate=rate, all=rate * 46 / size - 1,
                a=a * 46 / size - 1, b=b * 46 / size - 1, sw=sw / (tot - 1), n=tot)


def third_last(t, ss):
    k = ts[t - 1] % 10
    if k not in (6, 9):
        ss.add(k)


R = {}

# 6 和 9 各自按周期缺席，缺席时不补位，组合自然缩到 2 尾
for d in (1, 20, 10, 5, 3, 2, 3):
    if d == 1:
        lab = "6/9 每期都在"
    else:
        lab = "6/9 出场 %d%%" % round((1 - 1 / d) * 100)
    if lab in R:
        continue
    R[lab] = run(lab, lambda t, d=d: (lambda ss: (ss.add(6) if (d == 1 or t % d) else None,
                                                 ss.add(9) if (d == 1 or (t + 1) % d) else None,
                                                 third_last(t, ss), ss)[-1])(set()))

# 完全轮换 120 组三尾（最极端的“每期都不同”）
C3 = sorted(combinations(range(10), 3))
R["每期换一组（120组轮回）"] = run("每期换一组（120组轮回）", lambda t: set(C3[(t - START) % 120]))

# 随机 3 尾，2000 次平均
random.seed(7)
acc = []
for _ in range(400):
    rr = []
    for t in W:
        ss = set(random.sample(range(10), 3))
        rr.append(1 if (ts[t] % 10) in ss else 0)
    acc.append(sum(rr) / len(rr))
mrate = sum(acc) / len(acc)
R["随机3尾（400次平均）"] = dict(name="随机3尾（400次平均）", size=14.7, rate=mrate,
                            all=mrate * 46 / 14.7 - 1, a=0, b=0, sw=1.0, n=len(W))

json.dump(R, open("freq69.json", "w"), ensure_ascii=False, indent=1)
for k, v in R.items():
    print("%-24s %5.2f码 命中%6.2f%% 每元%+7.2f%% 首%+7.2f 尾%+7.2f 换尾%5.1f%%" %
          (v["name"], v["size"], v["rate"] * 100, v["all"] * 100, v["a"] * 100, v["b"] * 100, v["sw"] * 100))
