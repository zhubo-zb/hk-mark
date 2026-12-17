# -*- coding: utf-8 -*-
"""三肖只对「特肖」口径：命中 = 当期特码生肖属于三肖之一。
另附：近 20 期对照、三肖构造扫描（训练/测试分段）。"""
import io
import json
from itertools import combinations

CACHE = r"C:\Users\Administrator\Doubao\chats\2026-11-15\new-chat\ao_cache.json"
ZODIAC_2026 = ['马', '蛇', '龙', '兔', '虎', '牛', '鼠', '猪', '狗', '鸡', '猴', '羊']
S_ORDER = ['鼠', '牛', '虎', '兔', '龙', '蛇', '马', '羊', '猴', '鸡', '狗', '猪']
CNY = {2018: '2018-02-16', 2019: '2019-02-05', 2020: '2020-01-25', 2021: '2021-02-12',
       2022: '2022-02-01', 2023: '2023-01-22', 2024: '2024-02-10', 2025: '2025-01-29',
       2026: '2026-02-17', 2027: '2027-02-06'}


def zodiac_year(d):
    y = int(d[:4])
    c = CNY.get(y)
    return y - 1 if (c and d < c) else y


def off_of(y):
    return ((2026 - y) % 12 + 12) % 12


def animal_of(n, y):
    n = ((n - 1) % 49 + 49) % 49 + 1
    return ZODIAC_2026[((n - 1) % 12 + off_of(y)) % 12]


def zod_of_val(v, y):
    return ZODIAC_2026[((v - 1) % 12 + off_of(y)) % 12]


rows = json.load(io.open(CACHE, encoding="utf-8"))
rows = [r for r in rows if int(r.get("lotteryType") or 0) == 2]
seen = {}
for r in rows:
    seen[(r["lotteryDate"], str(r["period"]))] = r
recs = sorted(seen.values(), key=lambda r: (r["lotteryDate"], int(r["period"])))

data = []
for i in range(len(recs) - 1):
    r, nxt = recs[i], recs[i + 1]
    ny = zodiac_year(nxt["lotteryDate"])
    data.append(dict(year=r["lotteryDate"][:4], n1=int(r["n1"]), sp=int(r["ns"]),
                     nextp=nxt["period"], nextd=nxt["lotteryDate"],
                     ns=nxt["ns"], nsp=animal_of(int(nxt["ns"]), ny), ny=ny))


def rate(seq):
    n = len(seq)
    h = sum(seq)
    mm = c = 0
    for ok in seq:
        c = 0 if ok else c + 1
        mm = max(mm, c)
    run = 0
    for ok in reversed(seq):
        if ok:
            run += 1
        else:
            break
    return h, n, h / n * 100, mm, run


print("=== 一、首码+3/+6/+9 三肖 → 只比特肖 ===")
seq = []
for d in data:
    zs = {zod_of_val(d['n1'] + k, d['ny']) for k in (3, 6, 9)}
    seq.append(d['nsp'] in zs)
h, n, p, mm, run = rate(seq)
print("全样本 %d/%d = %.2f%%  最长连错 %d  当前连对 %d" % (h, n, p, mm, run))
s26 = [x for x, d in zip(seq, data) if d['year'] == '2026']
print("2026 年 %d/%d = %.2f%%" % (sum(s26), len(s26), sum(s26) / len(s26) * 100))
for w in (20, 50, 100):
    print("  近%d期 %.2f%%" % (w, sum(seq[-w:]) / w * 100))

print("\n=== 二、最近 20 期（只看特肖）===")
print("期号 | 日期 | 取数首码 | 三肖 | 特码 | 特肖 | 结果")
okN = totN = 0
for i in range(max(1, len(recs) - 20), len(recs)):
    prev, cur = recs[i - 1], recs[i]
    ny = zodiac_year(cur["lotteryDate"])
    zs = sorted({zod_of_val(int(prev["n1"]) + k, ny) for k in (3, 6, 9)})
    sp = int(cur["ns"])
    spz = animal_of(sp, ny)
    hit = spz in zs
    okN += hit
    totN += 1
    print("%s | %s | %02d | %s | %02d | %s | %s"
          % (cur["period"], cur["lotteryDate"][5:], int(prev["n1"]), "/".join(zs),
             sp, spz, "中" if hit else "未中"))
print("近 %d 期 %d/%d = %.2f%%" % (totN, okN, totN, okN / totN * 100))

print("\n=== 三、三肖构造扫描（特肖口径，训练 2020-2024 / 测试 2025-2026）===")
res = []
for ks in combinations(range(12), 3):
    s = []
    for d in data:
        zs = {zod_of_val(d['n1'] + k, d['ny']) for k in ks}
        s.append(d['nsp'] in zs)
    res.append((sum(s) / len(s), ks, s))
res.sort(key=lambda x: -x[0])
print("排名  偏移组合        全样本    训练段    测试段")
for i, (p_, ks, s) in enumerate(res[:6], 1):
    tr = [x for x, d in zip(s, data) if d['year'] < '2025']
    te = [x for x, d in zip(s, data) if d['year'] >= '2025']
    print("%2d   +%s      %.2f%%     %.2f%%     %.2f%%"
          % (i, "/+".join(str(k) for k in ks), p_ * 100,
             sum(tr) / len(tr) * 100, sum(te) / len(te) * 100))
print("\n随机基准：3 肖 ≈ 12 个号码 / 49 = 24.5%（12 肖均分 25.0%）")

print("\n=== 四、下期 330 ===")
last = recs[-1]
ly = zodiac_year(last["lotteryDate"])
z3 = sorted({zod_of_val(int(last["n1"]) + k, ly) for k in (3, 6, 9)})
print("取数期 %s 首码 %02d 特 %02d" % (last["period"], int(last["n1"]), int(last["ns"])))
print("三肖 %s（仅押特肖口径）" % "/".join(z3))
