# -*- coding: utf-8 -*-
"""导出当期 7 尾
规则：三池尾密度分层计码（24尾池×300 + 28尾池×150 + 38池×30）
      + 并列裁决：期号尾数条件先验 z 与「上期6平码是否含该尾」先验 z 之和，大者优先
回测：对应期逐期滚动（自第 300 条起），先验只用当前期之前的数据（扩展窗，无前视）
"""
import json

W = (300, 200, 45)
K = int(__import__('os').environ.get('TK','7'))
GUARD = int(__import__('os').environ.get('TGUARD','3'))
Q24 = int(__import__('os').environ.get('TQ24','5'))
Q28 = int(__import__('os').environ.get('TQ28','1'))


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

# 行格式： [0]=date, [1]=period, [2]=sp, [3]=当期池号码
sp = [int(H38[i][2]) % 10 for i in range(n)]
per = [int(H38[i][1]) for i in range(n)]
pmsets = [set(int(v) % 10 for v in str(H38[i][3]).split()) for i in range(n)]
C24 = [counts(H24[i][3]) for i in range(n)]
C28 = [counts(H28[i][3]) for i in range(n)]
C38 = [counts(H38[i][3]) for i in range(n)]


def zs(v):
    m = sum(v) / 10.0
    d = (sum((x - m) ** 2 for x in v) / 10.0) ** 0.5
    return [(x - m) / d if d > 1e-12 else 0.0 for x in v]


def prior(qg, pmset, upto):
    """用 [0,upto) 的历史估三个先验，返回 z 合成裁决分：
       期号尾条件 | 上期平码是否含该尾 | 期号奇偶条件（2026-12-16 新增，+0.22pp）"""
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
    zp = [(pc[1 if t in pmset else 0] + 1.0) / (pt[1 if t in pmset else 0] + 10.0)
          if pt[1 if t in pmset else 0] else 0.1 for t in range(10)]
    zp = zs(zp)
    return [zq[t] + ze[t] + zp[t] for t in range(10)]


def pick(s24, s28, s38, qg, pmset, upto):
    """配额结构：24 尾池定额取前 5、28 尾池定额取 1，剩余名额按三池总分补位；
       守卫：24 池第 5 名计数 >= GUARD 时才启用配额，池子过于平坦则退回总分排序"""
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
    return chosen, s, tb


# 滚动回测：第 i 期的池预测第 i 期特尾，先验取自 [0,i)
start = 300
hit = 0
for i in range(start, n):
    order, _, _ = pick(C24[i], C28[i], C38[i], per[i] % 10, pmsets[i], i)
    if sp[i] in order[:K]:
        hit += 1
total = n - start
rate = round(hit * 100.0 / total, 2)

p = str(M38['meta']['pend_p'])
cn24 = counts(M24['next'][p])
cn28 = counts(M28['next'][p])
cn38 = counts(M38['next'][p])
ng = (int(p)) % 10
npmset = pmsets[-1]  # 上期 6 平码尾
order, s, tb = pick(cn24, cn28, cn38, ng, npmset, n)

out = dict(p=int(p), d=M38['meta'].get('asofday', ''),
           tails=sorted(order[:K]), kill=sorted(order[K:]),
           score={str(t): s[t] for t in range(10)},
           rate=rate, n=total,
           label='★配额结构·24池前5+28池前1补位（守卫3）+ 期尾·期奇偶·平码尾裁决')
json.dump(out, open(__import__('os').environ.get('TOUT','tail_pick.json'), 'w'), ensure_ascii=False)
print('TAILPICK p%d 期尾%d 尾%s 杀%s' % (out['p'], ng, out['tails'], out['kill']))
print('回测 %d/%d = %.2f%%' % (hit, total, rate))
print('得分:', {t: s[t] for t in order})
print('裁决z:', {t: round(tb[t], 2) for t in order})
