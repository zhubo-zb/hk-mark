# -*- coding: utf-8 -*-
"""生成每期「现行 7 尾算法」的推荐记录（TAIL_HIST），供页面历史记录里的
"推荐尾数"一栏替换旧的锚尾±3 版本。

输出 tail_hist.json：
  {"p":{"<period>":"t1 t2 ... t7"}, "stat":{...}, "n":..., "hit":..., "rate":...}
"""
import json
import os

W = (300, 200, 45)
K = 7
GUARD = 3
Q24 = 5
Q28 = 1

def counts(s):
    c = [0] * 10
    for v in str(s).split():
        c[int(v) % 10] += 1
    return c

RECS = json.load(open('recs28_state.json', encoding='utf-8'))
M38 = json.load(open('m38_auto.json', encoding='utf-8'))
M28 = json.load(open('m28_tail.json', encoding='utf-8'))
M24 = json.load(open('m24_tail.json', encoding='utf-8'))
H38, H28, H24 = M38['hist'], M28['hist'], M24['hist']
n = min(len(H38), len(H28), len(H24))
# hist 与 recs 末尾对齐（hist[i] ↔ recs[len(recs)-n+i]）
AL = RECS[len(RECS) - n:]
mism = sum(1 for i in range(n) if int(AL[i]['a']) != int(H38[i][2]))
print('对齐校验：hist[0]=', H38[0][:3], 'recs=', AL[0]['d'], AL[0]['p'], AL[0]['a'],
      '｜特码不符', mism, '/', n)
DT = [str(AL[i]['d']) for i in range(n)]

sp = [int(H38[i][2]) % 10 for i in range(n)]
per = [int(H38[i][1]) for i in range(n)]  # 年内期号
yr = [int(H38[i][0]) for i in range(n)]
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
    ec = [0.0] * 10
    et = 0
    pc = [0.0, 0.0]
    pt = [0, 0]
    par = per[upto] % 2 if upto < len(per) else 0
    for j in range(upto):
        if per[j] % 10 == qg:
            qc[sp[j]] += 1.0
            qt += 1
        if per[j] % 2 == par:
            ec[sp[j]] += 1.0
            et += 1
        b = 1 if sp[j] in pmsets[j] else 0
        pc[b] += 1.0
        pt[b] += 1
    zq = zs([(qc[t] + 1.0) / (qt + 10.0) if qt else 0.1 for t in range(10)])
    ze = zs([(ec[t] + 1.0) / (et + 10.0) if et else 0.1 for t in range(10)])
    zpv = [(pc[1 if t in pmset else 0] + 1.0) / (pt[1 if t in pmset else 0] + 10.0)
           if pt[1 if t in pmset else 0] else 0.1 for t in range(10)]
    zpv = zs(zpv)
    return [zq[t] + ze[t] + zpv[t] for t in range(10)]

def pick(s24, s28, s38, qg, pmset, upto):
    s = [W[0] * s24[t] + W[1] * s28[t] + W[2] * s38[t] for t in range(10)]
    tb = prior(qg, pmset, upto)
    chosen = []
    top24 = sorted(range(10), key=lambda x: (-s24[x], -tb[x], x))
    if s24[top24[4]] >= GUARD:
        for c, quota in ((s24, Q24), (s28, Q28)):
            for t in sorted(range(10), key=lambda x: (-c[x], -tb[x], x)):
                if quota <= 0:
                    break
                if t not in chosen:
                    chosen.append(t)
                    quota -= 1
    for t in sorted(range(10), key=lambda x: (-s[x], -tb[x], x)):
        if len(chosen) >= 10:
            break
        if t not in chosen:
            chosen.append(t)
    return chosen

start = 300
out = {}
hit = 0
tot = 0
for i in range(start, n):
    order = pick(C24[i], C28[i], C38[i], per[i] % 10, pmsets[i], i)
    out[DT[i]] = ' '.join(str(t) for t in sorted(order[:K]))
    tot += 1
    if sp[i] in order[:K]:
        hit += 1

# 当期（待开）也用同一逻辑
p = int(M38['meta']['pend_p'])
cn24 = counts(M24['next'][str(p)] if str(p) in M24['next'] else M24['next'])
cn28 = counts(M28['next'][str(p)] if str(p) in M28['next'] else M28['next'])
cn38 = counts(M38['next'][str(p)] if str(p) in M38['next'] else M38['next'])
order = pick(cn24, cn28, cn38, int(p) % 10, pmsets[-1], n)
out['NEXT-%d' % p] = ' '.join(str(t) for t in sorted(order[:K]))

data = dict(p=out, n=tot, hit=hit, rate=round(hit * 100.0 / tot, 2), keys=['%d-%d' % (yr[start], per[start]), '%d-%d' % (yr[n-1], per[n-1])],
            label='配额结构 7 尾（24池前5+28池前1+三池补位，期尾/期奇偶/平码尾裁决）')
json.dump(data, open('tail_hist.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('TAIL_HIST 期数 %d（%d-%d ~ %d-%d）命中 %d = %.2f%%' % (tot, yr[start], per[start], yr[n-1], per[n-1], hit, hit * 100.0 / tot))
print('当期 p%d: %s' % (p, out['NEXT-%d' % p]))
print('体积 %.1f KB' % (os.path.getsize('tail_hist.json') / 1024.0))
