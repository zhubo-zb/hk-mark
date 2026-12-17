# -*- coding: utf-8 -*-
import json

D = json.load(open("ao_all.json"))
D = D[::-1]
N = len(D)
ts = [int(r["numberList"][6]["number"]) for r in D]
ps = [[int(x["number"]) for x in r["numberList"][:6]] for r in D]
per = [int(r["period"]) for r in D]


def psize(tail):
    return 4 if tail == 0 else 5


def span(t):
    a = ps[t] + [ts[t]]
    return max(a) - min(a)


def hsum(t):
    return sum(ps[t])


def allsum(t):
    return sum(ps[t]) + ts[t]


M = {}


def reg(name, fn):
    M[name] = fn


# ── 一、特码自身变形（东莞福彩「特码+5」、广东福彩「特码+3」）
for n in range(1, 10):
    reg("特码+%d" % n, lambda t, n=n: (ts[t] + n) % 10)
for n in (2, 3, 4, 5, 7):
    reg("特码×%d" % n, lambda t, n=n: (ts[t] * n) % 10)
reg("上期特码尾(同尾不连)", lambda t: ts[t] % 10)

# ── 二、两期特码联动
reg("本期特+上期特", lambda t: (ts[t] + ts[t - 1]) % 10)
reg("本期特-上期特", lambda t: (ts[t] - ts[t - 1]) % 10)
reg("本期特×上期特", lambda t: (ts[t] * ts[t - 1]) % 10)
reg("两期特码和之差", lambda t: abs(ts[t] - ts[t - 1]) % 10)

# ── 三、和值系（广东福彩「和值尾」）
reg("平码和值尾", lambda t: hsum(t) % 10)
reg("全号和值尾", lambda t: allsum(t) % 10)
for n in (2, 3, 4, 5):
    reg("和值尾×%d" % n, lambda t, n=n: (hsum(t) % 10 * n) % 10)
reg("和值尾+跨度尾", lambda t: (hsum(t) % 10 + span(t) % 10) % 10)
reg("和值尾×跨度尾", lambda t: (hsum(t) % 10 * span(t) % 10) % 10)
reg("和值尾-跨度尾", lambda t: (hsum(t) % 10 - span(t) % 10) % 10)
reg("前三期和尾相加", lambda t: (hsum(t) + hsum(t - 1) + hsum(t - 2)) % 10)
reg("前两期和值相加", lambda t: (hsum(t) + hsum(t - 1)) % 10)
reg("前两期和值相减", lambda t: (hsum(t) - hsum(t - 1)) % 10)
reg("全号和÷8余数", lambda t: (allsum(t) // 8) % 10)
reg("全号和×0.618尾", lambda t: int(allsum(t) * 0.618) % 10)

# ── 四、平码位次组合（东莞福彩「第一位+3」、第三位+上上期第一位等）
reg("第一平码+3", lambda t: (ps[t][0] + 3) % 10)
reg("第三位+上期第一位", lambda t: (ps[t][2] + ps[t - 1][0]) % 10)
reg("第二位+第六位", lambda t: (ps[t][1] + ps[t][5]) % 10)
reg("第一位+第六位", lambda t: (ps[t][0] + ps[t][5]) % 10)
reg("特码+上期第三位", lambda t: (ts[t] + ps[t - 1][2]) % 10)
reg("特码+隔期第六位", lambda t: (ts[t] + ps[t - 1][5]) % 10)
reg("特码+本期第一平码", lambda t: (ts[t] + ps[t][0]) % 10)
reg("特码-本期第一平码", lambda t: (ts[t] - ps[t][0]) % 10)

# ── 五、跨度系
reg("跨度尾", lambda t: span(t) % 10)
reg("特码×跨度", lambda t: (ts[t] * span(t)) % 10)
reg("特码+跨度", lambda t: (ts[t] + span(t)) % 10)
reg("跨度±特码尾", lambda t: (span(t) % 10 - ts[t] % 10) % 10)

# ── 六、期号系（乐彩「期号×3」「期号各位和」）
reg("期号×3", lambda t: (per[t] * 3) % 10)
reg("期号各位和", lambda t: sum(int(c) for c in str(per[t])) % 10)
reg("期号尾", lambda t: per[t] % 10)
reg("期号+特码尾", lambda t: (per[t] % 10 + ts[t] % 10) % 10)
reg("期号×特码", lambda t: (per[t] * ts[t]) % 10)

# ── 七、统计系（冷热尾）
def hot(t, w):
    c = [0] * 10
    for i in range(t - w + 1, t + 1):
        c[ts[i] % 10] += 1
    return max(range(10), key=lambda x: (c[x], x))


def coldmiss(t, w):
    c = [0] * 10
    for i in range(t - w + 1, t + 1):
        c[ts[i] % 10] += 1
    return min(range(10), key=lambda x: (c[x], x))


def omis(t):
    last = {}
    for i in range(0, t + 1):
        last[ts[i] % 10] = i
    best, bv = None, -1
    for k in range(10):
        m = t - last.get(k, -1)
        if m > bv:
            bv, best = m, k
    return best


def hmiss(t):
    last = {}
    for i in range(0, t + 1):
        last[ts[i] % 10] = i
    best, bv = None, 10 ** 9
    for k in range(10):
        m = t - last.get(k, -1)
        if m < bv:
            bv, best = m, k
    return best


reg("近20期最热尾", lambda t: hot(t, 20))
reg("近50期最热尾", lambda t: hot(t, 50))
reg("近20期最冷尾", lambda t: coldmiss(t, 20))
reg("近50期最冷尾", lambda t: coldmiss(t, 50))
reg("遗漏最大尾", lambda t: omis(t))
reg("遗漏最小尾", lambda t: hmiss(t))

# ── 八、固定基准
reg("固定杀0尾(仅4码)", lambda t: 0)
reg("固定杀2尾", lambda t: 2)
reg("固定杀7尾", lambda t: 7)


START = 60
res = {}
for name, fn in M.items():
    ok = 0
    tot = 0
    seq = []
    errs = []
    miss = 0
    mx = 0
    sizes = 0
    for t in range(START, N - 1):
        k = fn(t) % 10
        good = (ts[t + 1] % 10 != k)
        seq.append(1 if good else 0)
        tot += 1
        sizes += 49 - psize(k)
        if good:
            ok += 1
            miss = 0
        else:
            errs.append(per[t + 1])
            miss += 1
            mx = max(mx, miss)
    rate = ok / tot
    size = sizes / tot
    h = tot // 2
    a = sum(seq[:h]) / h
    b = sum(seq[h:]) / (tot - h)
    # 杀到 6 或 9 的比例
    k69 = sum(1 for t in range(START, N - 1) if fn(t) % 10 in (6, 9)) / tot
    cur = fn(N - 1) % 10
    # 每元（46 倍）
    ev46 = rate * 46 / size - 1
    # 盈亏平衡赔率
    be = size / rate
    base = size / 49.0
    res[name] = dict(name=name, n=tot, ok=ok, rate=rate, a=a, b=b,
                     size=size, ev46=ev46, be=be, mx=mx, nerr=len(errs),
                     base=base, ex=rate - base, k69=k69,
                     cur=cur, cur_size=49 - psize(cur), last_errs=errs[-6:])

json.dump(res, open("kill_tail.json", "w"), ensure_ascii=False, indent=1)
print("done", len(res))
