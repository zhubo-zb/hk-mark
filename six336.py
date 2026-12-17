# -*- coding: utf-8 -*-
import json

D = json.load(open("ao_all.json"))
D.sort(key=lambda r: (r["lotteryDate"], int(r["period"])))
N = len(D)

ZOD = ["鼠", "牛", "虎", "兔", "龙", "蛇", "马", "羊", "猴", "鸡", "狗", "猪"]
ORDER = {z: i for i, z in enumerate(ZOD)}

# 校验生肖映射：用数据里自带的 shengXiao
chk = {}
for r in D[-300:]:
    for x in r["numberList"]:
        chk[int(x["number"])] = x["shengXiao"]
print("校验号码→生肖（抽样）：", {k: chk[k] for k in sorted(chk)[:8]})
print("数据末期：", D[-1]["lotteryDate"], "第", D[-1]["period"], "期 特",
      D[-1]["numberList"][6]["number"], D[-1]["numberList"][6]["shengXiao"])

# 补两期（API 实开）
EXTRA = [
    ("2026-11-30", 334, 24),   # 六肖335.html 记录：334 开 特 24
    ("2026-12-01", 335, 22),   # API last_open_code 末位 22
]
tail = [(r["lotteryDate"], int(r["period"]), int(r["numberList"][6]["number"]),
         r["numberList"][6]["shengXiao"]) for r in D]
for d, p, n in EXTRA:
    z = chk.get(n) or {v: k for k, v in chk.items()}.get(n)
    tail.append((d, p, n, z))

print()
print("最近 12 期特码：")
for d, p, n, z in tail[-12:]:
    print("  %s 第%d期 特%2d %s" % (d, p, n, z))

LAST10 = tail[-10:]
cnt = {z: 0 for z in ZOD}
for d, p, n, z in LAST10:
    cnt[z] = cnt.get(z, 0) + 1

print()
print("近 10 期（%d–%d）特肖计数：" % (LAST10[0][1], LAST10[-1][1]))
print("  ", "  ".join("%s%d" % (z, cnt[z]) for z in ZOD))

rank = sorted(ZOD, key=lambda z: (cnt[z], ORDER[z]))
pick = rank[:6]
if "马" not in pick:
    pick = rank[:5] + ["马"]
print()
print("冷序前六：", rank[:8])
print("336 期六肖：", pick)

CODES = {"马": [1, 13, 25, 37, 49], "鼠": [7, 19, 31, 43], "牛": [6, 18, 30, 42],
         "虎": [5, 17, 29, 41], "兔": [4, 16, 28, 40], "龙": [3, 15, 27, 39],
         "蛇": [2, 14, 26, 38], "羊": [12, 24, 36, 48], "猴": [11, 23, 35, 47],
         "鸡": [10, 22, 34, 46], "狗": [9, 21, 33, 45], "猪": [8, 20, 32, 44]}
allnum = sorted(set(x for z in pick for x in CODES[z]))
print()
for z in pick:
    print("  %s: %s" % (z, " ".join("%02d" % x for x in CODES[z])))
print("  共 %d 码：%s" % (len(allnum), " ".join("%02d" % x for x in allnum)))

json.dump(dict(pick=pick, nums=allnum, cnt=cnt,
               last10=[(d, p, n, z) for d, p, n, z in LAST10]),
          open("six336.json", "w"), ensure_ascii=False)
