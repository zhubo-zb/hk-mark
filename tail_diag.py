# -*- coding: utf-8 -*-
"""7 尾回测逐期诊断：找连错段，逆推真尾排名/三池计数/裁决贡献"""
import json

W = (300, 200, 45)
K = 7


def counts(s):
    c = [0] * 10
    for v in str(s).split():
        c[int(v) % 10] += 1
    return c


M38 = json.load(open('m38_auto.json', encoding='utf-8'))
M28 = json.load(open('m28_tail.json', encoding='utf-8'))
M24 = json.load(open('m24_tail.json', encoding='utf-8'))
H38, H28, H24 = M38['hist'], M28['hist'], M24['hist']
n = min(len(H38), len(H28), len(H24))

AO = json.load(open('ao_draws.json', encoding='utf-8'))[-n:]
dates = [AO[i]['date'] for i in range(n)]
per = [int(H38[i][1]) for i in range(n)]
sp = [int(H38[i][2]) for i in range(n)]
pmsets = [set(int(v) % 10 for v in str(H38[i][3]).split()) for i in range(n)]
C24 = [counts(H24[i][3]) for i in range(n)]
C28 = [counts(H28[i][3]) for i in range(n)]
C38 = [counts(H38[i][3]) for i in range(n)]


def zs(v):
    m = sum(v) / 10.0
    d = (sum((x - m) ** 2 for x in v) / 10.0) ** 0.5
    return [(x - m) / d if d > 1e-12 else 0.0 for x in v]


def prior(qg, pmset, upto):
    qc = [0.0] * 10
    qt = 0
    pc = [0.0, 0.0]
    pt = [0, 0]
    for j in range(upto):
        if per[j] % 10 == qg:
            qc[sp[j] % 10] += 1.0
            qt += 1
        b = 1 if (sp[j] % 10) in pmsets[j] else 0
        pc[b] += 1.0
        pt[b] += 1
    zq = zs([(qc[t] + 1.0) / (qt + 10.0) if qt else 0.1 for t in range(10)])
    zp = [(pc[1 if t in pmset else 0] + 1.0) / (pt[1 if t in pmset else 0] + 10.0)
          if pt[1 if t in pmset else 0] else 0.1 for t in range(10)]
    zp = zs(zp)
    return [zq[t] + zp[t] for t in range(10)], zq, zp


def pick(s24, s28, s38, qg, pmset, upto):
    s = [W[0] * s24[t] + W[1] * s28[t] + W[2] * s38[t] for t in range(10)]
    tb, zq, zp = prior(qg, pmset, upto)
    order = sorted(range(10), key=lambda t: (-s[t], -tb[t], t))
    return order, s, tb, zq, zp


start = 300
recs = []
hit = 0
for i in range(start, n):
    order, s, tb, zq, zp = pick(C24[i], C28[i], C38[i], per[i] % 10, pmsets[i], i)
    t = sp[i] % 10
    ok = t in order[:K]
    hit += 1 if ok else 0
    recs.append(dict(i=i, d=dates[i], p=per[i], sp=sp[i], t=t, ok=ok,
                     rk=order.index(t), s=s[t], s7=s[order[K - 1]], s8=s[order[K]],
                     gap=s[t] - s[order[K - 1]], tb=tb[t],
                     c24=C24[i][t], c28=C28[i][t], c38=C38[i][t],
                     zq=zq[t], zp=zp[t], tails=order[:K]))
total = n - start
print('回测', hit, '/', total, '=', round(hit * 100.0 / total, 2), '%')

runs = []
cur = []
for r in recs:
    if r['ok']:
        if len(cur) >= 2:
            runs.append(cur)
        cur = []
    else:
        cur.append(r)
if len(cur) >= 2:
    runs.append(cur)
print('连错>=2 段共', len(runs), '段')
for run in runs[-6:]:
    print('  p' + str(run[0]['p']) + '->p' + str(run[-1]['p']) + ' 共' + str(len(run)) + '期')
print()
print('最近 14 期明细  rk=真尾排名(从0起)  gap=真尾得分-第7名得分')
print('日期        期号   特码  真尾  选中  rk   gap    池24/28/38  裁决z')
for r in recs[-14:]:
    print(f"{r['d'][5:]:<11} p{r['p']:<4} {r['sp']:>4}  {r['t']:>4}  "
          f"{'Y' if r['ok'] else 'N':<4} {r['rk']:>2} {r['gap']:>7.0f}  "
          f"{r['c24']:>2}/{r['c28']:>2}/{r['c38']:>2}  {r['tb']:>6.2f}")
print()
print('连错段完整逆推')
for run in runs[-3:]:
    for r in run:
        print(f"p{r['p']} {r['d'][5:]} 特{r['sp']}(尾{r['t']}) 排名{r['rk']} "
              f"得分{r['s']:.0f} 第7{r['s7']:.0f} 第8{r['s8']:.0f} gap{r['gap']:.0f} "
              f"池({r['c24']},{r['c28']},{r['c38']}) 裁决{r['tb']:.2f} 选{r['tails']}")
json.dump(recs, open('tail_diag.json', 'w'), ensure_ascii=False)
