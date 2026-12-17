# -*- coding: utf-8 -*-
import json
from collections import Counter

D = json.load(open("ao_all.json"))
D.sort(key=lambda r: (r["lotteryDate"], int(r["period"])))

CNY = {2019: '2019-02-05', 2020: '2020-01-25', 2021: '2021-02-12', 2022: '2022-02-01',
       2023: '2023-01-22', 2024: '2024-02-10', 2025: '2025-01-29', 2026: '2026-02-17'}


def zy(d):
    y = int(d[:4])
    c = CNY.get(y)
    return y - 1 if (c and d < c) else y


print("数据里的 year 字段 vs 按春节换算的农历年：")
bad = 0
for r in D:
    a = int(r["year"])
    b = zy(r["lotteryDate"])
    if a != b:
        bad += 1
        if bad <= 8:
            print("  差异 %s %s year字段=%s 农历=%s" % (r["lotteryDate"], r["period"], a, b))
print("  总差异", bad, "/", len(D))

print()
print("各农历年的期数与开奖号→生肖映射抽样：")
by = {}
for r in D:
    by.setdefault(zy(r["lotteryDate"]), []).append(r)
for y in sorted(by):
    rs = by[y]
    # 取该年第 1 条，看号码1对应什么肖
    s1 = None
    for x in rs[0]["numberList"]:
        if int(x["number"]) == 1:
            s1 = x["shengXiao"]
            break
    # 统计该年 1 号码的生肖（可能跨年，用出现最多的）
    c = Counter()
    for r in rs:
        for x in r["numberList"]:
            if int(x["number"]) == 1:
                c[x["shengXiao"]] += 1
    print("  %d 年 %3d 期  号码1 生肖：%s" % (y, len(rs), c.most_common(3)))
