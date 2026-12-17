# -*- coding: utf-8 -*-
import json

D = json.load(open("ao_all.json"))[::-1]
N = len(D)
ts = [int(r["numberList"][6]["number"]) for r in D]

START, CUT = 201, 1200
W = list(range(START, N))
FA = [t for t in W if t < CUT]
FB = [t for t in W if t >= CUT]


def gap(t, tail):
    g = 0
    for i in range(t - 1, -1, -1):
        if ts[i] % 10 == tail:
            return g
        g += 1
    return g


out = {}
for tail in (6, 9):
    tab = {}
    for t in W:
        g = min(gap(t, tail), 15)
        hit = 1 if ts[t] % 10 == tail else 0
        r = tab.setdefault(g, dict(n=0, h=0, na=0, ha=0, nb=0, hb=0))
        r["n"] += 1
        r["h"] += hit
        if t < CUT:
            r["na"] += 1
            r["ha"] += hit
        else:
            r["nb"] += 1
            r["hb"] += hit
    rows = []
    for g in sorted(tab):
        r = tab[g]
        if r["n"] < 25:
            continue
        rows.append(dict(gap=g, n=r["n"], p=r["h"] / r["n"],
                         na=r["na"], pa=r["ha"] / r["na"] if r["na"] else 0,
                         nb=r["nb"], pb=r["hb"] / r["nb"] if r["nb"] else 0))
    base = sum(1 for t in W if ts[t] % 10 == tail) / len(W)
    out["tail%d" % tail] = dict(base=base, rows=rows)

    # 策略：只押遗漏值落在 S 的期
    print("=== 尾 %d 基准 %.2f%% ===" % (tail, base * 100))
    print(" 遗漏  样本n   全样本   前半(n)    后半(n)   后半判定")
    for r in rows:
        mark = ""
        if r["pb"] > base * 1.15 and r["nb"] >= 40:
            mark = "↑强"
        elif r["pb"] > base:
            mark = "↑"
        print(" %3d  %5d  %6.2f%%  %5.2f%%(%3d)  %5.2f%%(%3d) %s" %
              (r["gap"], r["n"], r["p"] * 100, r["pa"] * 100, r["na"], r["pb"] * 100, r["nb"], mark))
    print()

json.dump(out, open("timing_valid.json", "w"), ensure_ascii=False, indent=1)
