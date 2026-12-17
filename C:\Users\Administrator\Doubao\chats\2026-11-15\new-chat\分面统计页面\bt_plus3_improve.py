# -*- coding: utf-8 -*-
"""提高「首码+3 出肖」命中率：候选扫描 + 走查自适应 + 多肖组合。
口径统一：预测下一期 7 码（6平+特）中是否出现某肖。"""
import io
import json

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
    """把任意数值按模 12 映射成肖（允许 >49，不做 49 折返，作者口径）。"""
    return ZODIAC_2026[((v - 1) % 12 + off_of(y)) % 12]


rows = json.load(io.open(CACHE, encoding="utf-8"))
rows = [r for r in rows if int(r.get("lotteryType") or 0) == 2]
seen = {}
for r in rows:
    seen[(r["lotteryDate"], str(r["period"]))] = r
recs = sorted(seen.values(), key=lambda r: (r["lotteryDate"], int(r["period"])))

# 预计算逐期：取数期特征 + 下期出现的肖集合
data = []
for i in range(len(recs) - 1):
    r, nxt = recs[i], recs[i + 1]
    y = zodiac_year(r["lotteryDate"])
    pm = [int(r["n%d" % k]) for k in range(1, 7)]
    ny = zodiac_year(nxt["lotteryDate"])
    nz = {animal_of(int(nxt["n%d" % k]), ny) for k in range(1, 7)}
    nz.add(animal_of(int(nxt["ns"]), ny))
    data.append(dict(y=y, year=r["lotteryDate"][:4], n1=pm[0], n6=pm[5],
                     sp=int(r["ns"]), mn=min(pm), mx=max(pm), s6=sum(pm),
                     nz=nz, nexty=ny))


def rate(seq):
    n = len(seq)
    h = sum(seq)
    mm = c = 0
    for ok in seq:
        c = 0 if ok else c + 1
        mm = max(mm, c)
    return h, n, (h / n * 100 if n else 0), mm


BASES = {
    '首码': lambda d: d['n1'],
    '尾码': lambda d: d['n6'],
    '特码': lambda d: d['sp'],
    '最小平': lambda d: d['mn'],
    '最大平': lambda d: d['mx'],
    '首尾和': lambda d: d['n1'] + d['n6'],
    '六平和': lambda d: d['s6'],
    '平特和': lambda d: d['s6'] + d['sp'],
}

print("=== 一、候选扫描：基准 × 偏移 k（0~11），出肖口径 ===")
cands = {}
for bn, bf in BASES.items():
    for k in range(12):
        seq = [zod_of_val(bf(d) + k, d['y']) in d['nz'] for d in data]
        cands['%s+%d' % (bn, k)] = seq

ordered = sorted(cands.items(), key=lambda kv: -sum(kv[1]) / len(kv[1]))
print("排名  规则           全样本        训练段(2020-2024)  测试段(2025-2026)")
for i, (name, seq) in enumerate(ordered[:12], 1):
    h, n, p, mm = rate(seq)
    tr = [s for s, d in zip(seq, data) if d['year'] < '2025']
    te = [s for s, d in zip(seq, data) if d['year'] >= '2025']
    h1, n1, p1, _ = rate(tr)
    h2, n2, p2, _ = rate(te)
    print("%2d  %-12s %d/%d=%.2f%%   %.2f%%            %.2f%%"
          % (i, name, h, n, p, p1, p2))

print("\n随机基准（逐期实测平均覆盖面）：")
cov = sum(len(d['nz']) for d in data) / len(data)
print("  平均覆盖 %.2f 肖 → %.2f%%" % (cov, cov / 12 * 100))

print("\n=== 二、结构性优势：押「当年生肖」(5 码肖) ===")
seq_year = [ZODIAC_2026[0] in d['nz'] for d in data]   # 2026 表首位=当年肖，仅对 2026 成立
seq_year = []
for d in data:
    yz = ZODIAC_2026[off_of(d['nexty'])] if False else None
    seq_year.append(ZODIAC_2026[((0 - 1) % 12 + off_of(d['nexty'])) % 12] in d['nz'])
h, n, p, mm = rate(seq_year)
print("押下期当年肖：%d/%d=%.2f%%  最长连错%d" % (h, n, p, mm))
for y in sorted({d['year'] for d in data}):
    s = [x for x, d in zip(seq_year, data) if d['year'] == y]
    hh, nn, pp, _ = rate(s)
    print("   %s: %d/%d=%.2f%%" % (y, hh, nn, pp))

print("\n=== 三、走查自适应：每期选近 100 期最优候选（无未来信息）===")
names = list(cands.keys())
seqs = {n_: cands[n_] for n_ in names}
adaptive = []
for i in range(len(data)):
    if i < 100:
        adaptive.append(None)
        continue
    best, bp = None, -1
    for n_ in names:
        s = seqs[n_][i - 100:i]
        p_ = sum(s) / len(s)
        if p_ > bp:
            bp, best = p_, n_
    adaptive.append(seqs[best][i])
ad = [x for x in adaptive if x is not None]
h, n, p, mm = rate(ad)
print("自适应（近100期滚动选优）：%d/%d=%.2f%%  最长连错%d" % (h, n, p, mm))
s26 = [x for x, d in zip(adaptive, data) if x is not None and d['year'] == '2026']
h2, n2, p2, _ = rate(s26)
print("   2026 年 %.2f%%" % p2)
s50 = ad[-50:]
print("   近50期 %.2f%%" % (sum(s50) / len(s50) * 100))

print("\n=== 四、多肖组合（同一投注里押 n 个肖）===")
p3 = [zod_of_val(d['n1'] + 3, d['y']) for d in data]
combos = {
    '押 1 肖（首码+3）': lambda d, k: [zod_of_val(d['n1'] + 3, d['y'])],
    '押 2 肖（+3 与 +6 对冲肖）': lambda d, k: [zod_of_val(d['n1'] + 3, d['y']),
                                          S_ORDER[(S_ORDER.index(zod_of_val(d['n1'] + 3, d['y'])) + 6) % 12]],
    '押 2 肖（+3 与 +9）': lambda d, k: [zod_of_val(d['n1'] + 3, d['y']), zod_of_val(d['n1'] + 9, d['y'])],
    '押 2 肖（+3 与当年肖）': lambda d, k: [zod_of_val(d['n1'] + 3, d['y']),
                                       ZODIAC_2026[((0 - 1) % 12 + off_of(d['nexty'])) % 12]],
    '押 3 肖（+3/+6/+9）': lambda d, k: [zod_of_val(d['n1'] + 3, d['y']),
                                    zod_of_val(d['n1'] + 6, d['y']), zod_of_val(d['n1'] + 9, d['y'])],
    '押 3 肖（+3/+4/+5）': lambda d, k: [zod_of_val(d['n1'] + 3, d['y']),
                                    zod_of_val(d['n1'] + 4, d['y']), zod_of_val(d['n1'] + 5, d['y'])],
}
for label, fn in combos.items():
    seq = [any(z in d['nz'] for z in set(fn(d, 0))) for d in data]
    h, n, p, mm = rate(seq)
    s26 = [x for x, d in zip(seq, data) if d['year'] == '2026']
    h2, n2, p2, _ = rate(s26)
    s50 = seq[-50:]
    print("%-24s %d/%d=%.2f%%  最长连错%d  2026 %.2f%%  近50期 %.2f%%"
          % (label, h, n, p, mm, p2, sum(s50) / len(s50) * 100))

print("\n=== 五、下期(330) 取值 ===")
last = data[-1]
print("取数期 %s：首码%02d 尾码%02d 特%02d 最小平%02d 最大平%02d"
      % (recs[-1]["period"], last['n1'], last['n6'], last['sp'], last['mn'], last['mx']))
print("  首码+3 = %s   下期当年肖 = %s" % (zod_of_val(last['n1'] + 3, last['y']),
                                        ZODIAC_2026[((0 - 1) % 12 + off_of(last['nexty'])) % 12]))
