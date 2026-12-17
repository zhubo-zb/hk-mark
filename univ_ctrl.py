# -*- coding: utf-8 -*-
"""决定性对照：D2 的红利到底来自"远离"还是"取热"或"分区" """
import json, statistics, random
import numpy as np

ao = sorted(json.load(open("ao_all.json")), key=lambda r: (r["lotteryDate"], int(r["period"])))
te = [int(r["ns"]) for r in ao]
N = len(te)
V = 49
START = 201
occ = np.zeros((N, V + 1), dtype=np.int32)
for i in range(N):
    occ[i, te[i]] = 1
P = np.vstack([np.zeros(V + 1, dtype=np.int32), np.cumsum(occ, axis=0)])
ALL = list(range(1, V + 1))
random.seed(11)

def pick_hot(cand, freq, k=13):
    return sorted(cand, key=lambda v: (-int(freq[v]), v))[:k]

def run(fn):
    h = t = 0
    R = []
    cur = 0
    for i in range(START, N):
        p = fn(i)
        if not p:
            continue
        t += 1
        if te[i] in p:
            h += 1
            if cur:
                R.append(cur); cur = 0
        else:
            cur += 1
    if cur: R.append(cur)
    return h, t, h / t * 100, (max(R) if R else 0)

print("=== A. 号码分区真实出号率（2248 期全量）===")
bins = [(1,10),(11,20),(21,30),(31,40),(41,49)]
for a,b in bins:
    c = sum(1 for x in te if a <= x <= b)
    exp = (b-a+1)/49
    print(f"  {a:>2}-{b:<2} 占号{exp*100:>5.2f}%  实际{c/N*100:>5.2f}%  偏差{(c/N-exp)*100:>+5.2f}")
print(f"  两端(1-10 + 41-49) 占号{19/49*100:.2f}% 实际{sum(1 for x in te if x<=10 or x>=41)/N*100:.2f}%")

print()
print("=== B. 决定性对照（d=15）===")
def far(i, anchor): return [v for v in ALL if abs(v-anchor) > 15]
def near(i, anchor): return [v for v in ALL if abs(v-anchor) <= 15]

tests = [
 ("锚=上期 远区 取热13", lambda i: pick_hot(far(i, te[i-1]), P[i])),
 ("锚=25   远区 取热13", lambda i: pick_hot(far(i, 25), P[i])),
 ("锚=上期 远区 随机13", lambda i: random.sample(far(i, te[i-1]), 13)),
 ("锚=25   远区 随机13", lambda i: random.sample(far(i, 25), 13)),
 ("锚=上期 近区 取热13", lambda i: pick_hot(near(i, te[i-1]), P[i])),
 ("锚=上期 近区 随机13", lambda i: random.sample(near(i, te[i-1]), 13)),
 ("全49 取热13 (N1)", lambda i: pick_hot(ALL, P[i])),
 ("全49 随机13 (基线)", lambda i: random.sample(ALL, 13)),
 ("两端固定20 取热13", lambda i: pick_hot([v for v in ALL if v<=10 or v>=41], P[i])),
 ("中间固定29 取热13", lambda i: pick_hot([v for v in ALL if 11<=v<=40], P[i])),
]
for name, fn in tests:
    h,t,r,L = run(fn)
    print(f"  {name:<22} {r:>6.2f}%   最长连错 {L}")

print()
print("=== C. 上期特码落在两端 vs 中间时，远区的表现 ===")
for tag, cond in [("上期<=10 或 >=41", lambda p: p<=10 or p>=41), ("上期 11-40", lambda p: 11<=p<=40)]:
    h=t=0
    for i in range(START,N):
        if not cond(te[i-1]): continue
        p = pick_hot(far(i, te[i-1]), P[i]); t+=1
        if te[i] in p: h+=1
    print(f"  {tag:<16} {h}/{t} = {h/t*100:.2f}%")

print()
print("=== D. 固定 13 个号的长期最优（事后挑，作上限参考）===")
allc = {v:0 for v in ALL}
for x in te: allc[x]+=1
top = sorted(allc, key=lambda v:-allc[v])[:13]
print("  全局最热13:", top, "实际命中", sum(1 for x in te if x in top)/N*100, "%")
h = sum(1 for i in range(START,N) if te[i] in set(top))
print(f"  用这 13 个固定号回测: {h}/{N-START} = {h/(N-START)*100:.2f}%")
