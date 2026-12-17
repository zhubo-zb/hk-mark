# -*- coding: utf-8 -*-
# 关键检验：每年那个"5 码生肖"（本命年肖）是否被池系统性打折？
import json, numpy as np
from scipy.stats import chisquare, binomtest
H = json.load(open('mo_hist.json'))['draws']
ORDER = ['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
# 每年：号码->生肖 映射（取该年最后一期，含 7 个号，累计足量）
year_map = {}
for x in H:
    y = x['date'][:4]
    if y not in year_map: year_map[y] = {}
    for a, b in zip(list(x['numbers']) + [x['special']], x['zodiac']):
        year_map[y][a] = b
print("=== 各年的 5 码生肖（本命年肖）===")
five = {}
for y in sorted(year_map):
    from collections import Counter
    c = Counter(year_map[y].values())
    if len(c) == 12:
        five[y] = [k for k, v in c.items() if v == 5][0]
        print(f"  {y}  {five[y]} 年   码数 {dict(sorted(c.items(), key=lambda t: -t[1]))}")

# final9 池记录，按期
R = [x for x in json.load(open('final9.json'))['recs'] if 'c' in x and 'sn' in x]
print(f"\n池记录 {len(R)} 期  {R[0]['d']} ~ {R[-1]['d']}")

print("\n=== 核心：本命年肖（5 码） vs 其他肖（4 码）的池覆盖率 ===")
print(f"{'年':<6}{'5码肖':>5}{'该肖期数':>8}{'覆盖':>8}{'其余期数':>9}{'覆盖':>8}{'差':>8}{'p':>8}")
rows = []
for y in sorted(set(x['d'][:4] for x in R)):
    if y not in five: continue
    fz = five[y]
    a = [x for x in R if x['d'][:4] == y and x['sz'] == fz]
    b = [x for x in R if x['d'][:4] == y and x['sz'] != fz]
    ha = np.mean([int(x['sn'] in x['c']) for x in a]) if a else 0
    hb = np.mean([int(x['sn'] in x['c']) for x in b]) if b else 0
    n1, k1 = len(a), int(sum(int(x['sn'] in x['c']) for x in a))
    res = binomtest(k1, n1, hb) if n1 else None
    p = res.pvalue if res else 1
    rows.append(dict(y=y, fz=fz, n=n1, hit=ha, hn=len(b), hb=hb, p=float(p)))
    print(f"{y:<6}{fz:>5}{n1:>8}{ha*100:>7.1f}%{len(b):>9}{hb*100:>7.1f}%{(ha-hb)*100:>+7.1f}{p:>8.3f}")

print("\n=== 汇总：本命年肖整体 ===")
A = [x for x in R if x['d'][:4] in five and x['sz'] == five[x['d'][:4]]]
B = [x for x in R if x['d'][:4] in five and x['sz'] != five[x['d'][:4]]]
ha = np.mean([int(x['sn'] in x['c']) for x in A])
hb = np.mean([int(x['sn'] in x['c']) for x in B])
k1 = sum(int(x['sn'] in x['c']) for x in A)
print(f"  本命肖期 {len(A)} 期，覆盖 {ha*100:.2f}%  其余 {len(B)} 期，覆盖 {hb*100:.2f}%  差 {(ha-hb)*100:+.2f}")
print(f"  二项检验 p = {binomtest(k1, len(A), hb).pvalue:.4f}")

# 5 码肖多一个码，理论覆盖应该更高：同等池口径下，"该肖至少 1 码在池"的随机期望
print(f"\n  参考：该肖有 5 码时，若池随机含 78.6% 的号码，该肖被覆盖期望 = {(1-(1-0.7857)**5)*100:.1f}%")
print(f"        4 码时 = {(1-(1-0.7857)**4)*100:.1f}%")
print("        → 5 码肖本来就该比 4 码肖覆盖高 2.5 个点，实测若更低就是被打压")

# 1 号跨年：它是"环 1"，环 1 的 5 个号是否都在高漏名单
print("\n=== 1 号（环 1 头号）逐年漏率 ===")
for y in sorted(set(x['d'][:4] for x in R)):
    s = [x for x in R if x['d'][:4] == y and x['sn'] % 12 == 1]
    if len(s) >= 8:
        mr = 1 - np.mean([int(x['sn'] in x['c']) for x in s])
        print(f"  {y}  环1期数 {len(s):>3}  漏率 {mr*100:.1f}%   当年环1生肖 {year_map[y].get(1,'?')}")

json.dump(dict(rows=rows, five=five, A_hit=float(ha), B_hit=float(hb),
               A_n=len(A), B_n=len(B), p=float(binomtest(k1, len(A), hb).pvalue)),
          open('ring_year.json','w'), ensure_ascii=False)
print("\nsaved ring_year.json")
