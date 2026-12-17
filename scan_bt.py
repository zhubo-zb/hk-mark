# -*- coding: utf-8 -*-
"""对扫描中最好的几个做规则化回测：训练期建规则，测试期验证"""
import json, math
import numpy as np

ao = sorted(json.load(open("ao_all.json")), key=lambda r: (r["lotteryDate"], int(r["period"])))
te = [int(r["ns"]) for r in ao]
N = len(te)
START = 201
nums = [[int(o["number"]) for o in (r.get("numberList") or [])] for r in ao]
for i in range(N):
    if len(nums[i]) != 7:
        nums[i] = [int(ao[i]["n" + str(k)]) for k in range(1, 7)] + [te[i]]


def seg(v):
    return 0 if v <= 10 else (1 if v <= 20 else (2 if v <= 30 else (3 if v <= 40 else 4)))


def run_of(t, i):
    if i < 2:
        return 0
    s = 1 if t[i - 1] >= 25 else -1
    k = 1
    j = i - 2
    while j >= 0 and ((t[j] >= 25) == (s > 0)) and k < 6:
        k += 1
        j -= 1
    return s * k


F = {
    "连续大小长度": lambda i: run_of(te, i),
    "全局序号尾": lambda i: i % 10,
    "近5期尾种数": lambda i: len(set(x % 10 for x in te[max(0, i - 5):i])),
    "期号": lambda i: int(ao[i]["period"]),
    "期号mod7": lambda i: int(ao[i]["period"]) % 7,
    "近5期大号个数": lambda i: sum(1 for x in te[max(0, i - 5):i] if x >= 25),
    "近3期尾重复数": lambda i: len(te[max(0, i - 3):i]) - len(set(x % 10 for x in te[max(0, i - 3):i])),
    "近3期特码和": lambda i: sum(te[max(0, i - 3):i]),
    "星期": lambda i: int(ao[i].get("weekday") or 0),
    "上期特码尾": lambda i: te[i - 1] % 10 if i >= 1 else 0,
    "上期特码波色": lambda i: next((int(o["color"]) for o in ao[i - 1]["numberList"] if int(o["number"]) == te[i - 1]), 0) if i >= 1 else 0,
}

BINS = {"期号": [90, 180, 270], "近3期特码和": [55, 85, 115], "近5期大号个数": [], "近3期尾重复数": []}


def key(i, fn):
    v = fn(i)
    if fn == F["近5期大号个数"]:
        return int(v)
    if fn == F["近3期尾重复数"]:
        return int(v)
    if fn == F["期号"]:
        return int(np.digitize(v, [90, 180, 270]))
    if fn == F["近3期特码和"]:
        return int(np.digitize(v, [55, 85, 115]))
    if fn == F["连续大小长度"]:
        return int(v) + 6
    return int(v)


CUT = 1200


def backtest(fname, target="tail"):
    """用 [START,CUT) 建规则，测 [CUT,N)"""
    fn = F[fname]
    tr = {}
    for i in range(START, CUT):
        k = key(i, fn)
        if target == "tail":
            y = te[i] % 10
        else:
            y = seg(te[i])
        tr.setdefault(k, [0] * (10 if target == "tail" else 5))
        tr[k][y] += 1
    # 训练期最优
    best = {k: int(np.argmax(v)) for k, v in tr.items() if sum(v) > 20}
    h = t = 0
    nc = 0
    for i in range(CUT, N):
        k = key(i, fn)
        if k not in best:
            continue
        b = best[k]
        if target == "tail":
            pool = [v for v in range(1, 50) if v % 10 == b]
        else:
            pool = [v for v in range(1, 50) if seg(v) == b]
        t += 1
        nc += len(pool)
        if te[i] in pool:
            h += 1
    # 全样本（事后）
    tr2 = {}
    for i in range(START, N):
        k = key(i, fn)
        y = te[i] % 10 if target == "tail" else seg(te[i])
        tr2.setdefault(k, [0] * (10 if target == "tail" else 5))
        tr2[k][y] += 1
    best2 = {k: int(np.argmax(v)) for k, v in tr2.items() if sum(v) > 20}
    h2 = t2 = 0
    nc2 = 0
    for i in range(START, N):
        k = key(i, fn)
        if k not in best2:
            continue
        b = best2[k]
        pool = [v for v in range(1, 50) if (v % 10 == b if target == "tail" else seg(v) == b)]
        t2 += 1
        nc2 += len(pool)
        if te[i] in pool:
            h2 += 1
    return dict(f=fname, target=target,
                ins=[round(h2 / t2 * 100, 2), round(nc2 / t2, 1), round(h2 / t2 * 100 - nc2 / t2 / 46 * 100, 2)],
                oos=[round(h / t * 100, 2) if t else 0, round(nc / t, 1) if t else 0,
                     round(h / t * 100 - nc / t / 46 * 100, 2) if t else 0], n=t)


out = []
for f in ["连续大小长度", "全局序号尾", "近5期尾种数", "期号", "期号mod7", "近5期大号个数",
          "近3期尾重复数", "近3期特码和", "星期", "上期特码尾", "上期特码波色"]:
    for tg in ["tail", "seg"]:
        out.append(backtest(f, tg))

json.dump(out, open("scan_bt.json", "w"), ensure_ascii=False, indent=1)
print(f"{'特征':<12}{'目标':<6}{'全样本':>8}{'每元':>8}{'样本外':>8}{'每元':>8}")
print("-" * 58)
for o in out:
    print(f"{o['f']:<12}{'尾' if o['target']=='tail' else '段':<6}"
          f"{o['ins'][0]:>7.2f}%{o['ins'][2]:>+7.2f}%{o['oos'][0]:>7.2f}%{o['oos'][2]:>+7.2f}%")
