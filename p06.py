# -*- coding: utf-8 -*-
import json

D = json.load(open("ao_all.json"))
D.sort(key=lambda r: (r["lotteryDate"], int(r["period"])))
seen = set()
C = []
for r in D:
    k = (r["lotteryDate"], int(r["period"]))
    if k in seen:
        continue
    seen.add(k)
    C.append(r)
D = C
N = len(D)
ts = [int(r["numberList"][6]["number"]) for r in D]
dt = [r["lotteryDate"] for r in D]
per = [int(r["period"]) for r in D]

P06 = [6, 10, 16, 20, 26, 30, 36, 40, 46]
P369 = [3, 6, 9, 13, 16, 19, 23, 26, 29, 33, 36, 39, 43, 46, 49]
START = 201
cut = min(t for t in range(N) if dt[t] >= "2025-01-01")


def cnt(t, k, pool):
    c = {n: 0 for n in range(1, 50)}
    for i in range(max(0, t - k), t):
        if ps[i] is not None:
            pass
    return c


ps = [[int(x["number"]) for x in r["numberList"][:6]] for r in D]


def recent(t, k):
    c = dict.fromkeys(range(1, 50), 0)
    for i in range(max(0, t - k), t):
        c[ts[i]] += 1
    return c


# 06 池：全期逐期 + 连错统计
hits = []
for t in range(START, N):
    hits.append(1 if ts[t] in P06 else 0)
run = 0
mx = 0
runs = []
for h in hits:
    if h:
        if run:
            runs.append(run)
        run = 0
    else:
        run += 1
        mx = max(mx, run)
if run:
    runs.append(run)
print("06 九码  全期 %d 期中 %d 次  命中率 %.2f%%  每元 %+.2f%%" %
      (len(hits), sum(hits), sum(hits) / len(hits) * 100, sum(hits) / len(hits) * 46 / 9 * 100 - 100))
print("  最长连错 %d 期  平均连错 %.2f 期  当前连错 %d 期" % (mx, sum(runs) / len(runs), run))

# 最近段
r2 = [1 if ts[t] in P06 else 0 for t in range(cut, N)]
print("  最近段 %d 期 中 %d 次  %.2f%%  每元 %+.2f%%  最长连错 %d" %
      (len(r2), sum(r2), sum(r2) / len(r2) * 100, sum(r2) / len(r2) * 46 / 9 * 100 - 100,
       max((len(x) for x in "".join(map(str, r2)).split("1")), default=0)))

# 06 杀1热号 → 8码
print()
for k in (5, 10, 20):
    ok = nr = 0
    okr = 0
    for t in range(START, N):
        c = recent(t, k)
        s = sorted(P06, key=lambda n: (-c[n], n))
        sel = set(P06) - set(s[:1])
        h = 1 if ts[t] in sel else 0
        ok += h
        if t >= cut:
            okr += h
    n = N - START
    nrn = N - cut
    print("06 池 杀近%d期最热1码→8码  全期 %.2f%% / %+.2f%%   最近 %.2f%% / %+.2f%%" %
          (k, ok / n * 100, ok / n * 46 / 8 * 100 - 100, okr / nrn * 100, okr / nrn * 46 / 8 * 100 - 100))

# 369 池杀2热号
print()
for k in (10,):
    ok = okr = 0
    for t in range(START, N):
        c = recent(t, k)
        s = sorted(P369, key=lambda n: (-c[n], n))
        sel = set(P369) - set(s[:2])
        h = 1 if ts[t] in sel else 0
        ok += h
        if t >= cut:
            okr += h
    n = N - START
    nrn = N - cut
    print("369 池 杀近%d期最热2码→13码  全期 %.2f%% / %+.2f%%   最近 %.2f%% / %+.2f%%" %
          (k, ok / n * 100, ok / n * 46 / 13 * 100 - 100, okr / nrn * 100, okr / nrn * 46 / 13 * 100 - 100))

# 06 逐期最近30
print()
print("06 九码 最近 20 期逐期：")
for t in range(N - 20, N):
    print("  %s 第%s期 特%2d(尾%d)  %s" % (dt[t], per[t], ts[t], ts[t] % 10,
                                     "中" if ts[t] in P06 else "未中"))
json.dump(dict(p06=P06, p369=P369, mx=mx, cur=run, avg=sum(runs) / len(runs)),
          open("p06.json", "w"), ensure_ascii=False)
