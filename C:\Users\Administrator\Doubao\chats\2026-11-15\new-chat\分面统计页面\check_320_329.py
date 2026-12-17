# -*- coding: utf-8 -*-
"""320~329 逐期：本期池 / 上期池 对本期特码的判定。"""
import io
import json

JS = r"C:\Users\Administrator\Doubao\chats\2026-11-15\new-chat\分面推荐号.json"
d = json.load(io.open(JS, encoding="utf-8"))
ps = d["periods"]
idx = {r["p"]: k for k, r in enumerate(ps)}


def hit(pool, sp):
    return sp in set(pool)


print("期 | 日期 | 特码 | 本期池 → 本期特 (中/未中) | 上期池 → 本期特 (中/未中)")
ours = prevh = 0
for p in range(318, 330):
    k = idx[p]
    r = ps[k]
    pk = idx[p - 1]
    a = hit(r["pool"], r["sp"])
    b = hit(ps[pk]["pool"], r["sp"])
    ours += a
    prevh += b
    print("%s | %s | %02d | %s | %s" % (p, r["d"], r["sp"], "中" if a else "未中",
                                       "中" if b else "未中"))
print("\n318~329：本期池 %d/12，上期池 %d/12" % (ours, prevh))

print("\n单期追溯：若某期用的是「上一期」的池，哪几期会掉")
for p in range(320, 330):
    k = idx[p]
    if not hit(ps[k - 1]["pool"], ps[k]["sp"]):
        miss = set(ps[k - 1]["pool"]) ^ set(ps[k]["pool"])
        print("  %s 期 特%02d 不在上期池（上期池与本期的差 %d 码）"
              % (p, ps[k]["sp"], len(miss)))

# 本期池中该特码的位置（是否在池的前 30 码内，用于判断是否砍码导致）
print("\n320~329 特码在池中的排位（1=最前）：")
for p in range(320, 330):
    r = ps[idx[p]]
    pos = sorted(r["pool"]).index(r["sp"]) + 1 if r["sp"] in r["pool"] else -1
    print("  %s 期 特%02d 池内第 %s 位（共 %d 码）" % (p, r["sp"], pos, len(r["pool"])))
