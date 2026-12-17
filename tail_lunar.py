# -*- coding: utf-8 -*-
"""尾层新维度实验：农历/干支类日期特征作为特尾条件先验
维度：日干(10)、日支(12)、农历月(12)、农历日尾(10)、年干(10)、节气标志(2)
做法：复刻 tail_export 的选尾逻辑（配额 5/1 + GUARD3 + 期号尾/期奇偶/平码尾先验），
      再叠加一个"日期维度条件概率 z"，扫权重 w。
口径：与生产一致，第 300 期起滚动，共 1864 期。
"""
import json
from lunar_python import Solar

W = (300, 200, 45)
K = 7
GUARD = 3
Q24, Q28 = 5, 1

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
sp = [int(H38[i][2]) % 10 for i in range(n)]
per = [int(H38[i][1]) for i in range(n)]
pmsets = [set(int(v) % 10 for v in str(H38[i][3]).split()) for i in range(n)]
C24 = [counts(H24[i][3]) for i in range(n)]
C28 = [counts(H28[i][3]) for i in range(n)]
C38 = [counts(H38[i][3]) for i in range(n)]

AO = json.load(open('ao_draws.json', encoding='utf-8'))
# m38 hist 与 ao_draws 尾部对齐（两者末条均为 2026 p349）
assert len(AO) >= n
DATES = [str(AO[len(AO) - n + i]['date']) for i in range(n)]
assert int(AO[-1]['period']) == int(H38[-1][1]), (AO[-1]['period'], H38[-1][1])

def dims_of(dstr):
    y, m, d = [int(x) for x in dstr.split('-')[:3]]
    l = Solar.fromYmd(y, m, d).getLunar()
    he = l.getDayGan() + l.getDayZhi()
    GAN = '甲乙丙丁戊己庚辛壬癸'
    ZHI = '子丑寅卯辰巳午未申酉戌亥'
    return dict(
        gan=max(0, GAN.find(l.getDayGan())),
        zhi=max(0, ZHI.find(l.getDayZhi())),
        lmonth=(abs(int(l.getMonth())) % 12),
        ldday=d % 10 if False else l.getDay() % 10,
        ygan=max(0, GAN.find(l.getYearInGanZhi()[0])),
        jq=1 if l.getJieQi() else 0,
        wx_=l.getDayGan(),
    )

DIMS = [dims_of(s) for s in DATES]
ND = {'gan': 10, 'zhi': 12, 'lmonth': 12, 'ldday': 10, 'ygan': 10, 'jq': 2}

def zs(v):
    m = sum(v) / 10.0
    d = (sum((x - m) ** 2 for x in v) / 10.0) ** 0.5
    return [(x - m) / d if d > 1e-12 else 0.0 for x in v]

def base_prior(qg, pmset, upto):
    qc = [0.0] * 10; qt = 0
    ec = [0.0] * 10; et = 0
    pc = [0.0, 0.0]; pt = [0, 0]
    par = per[upto] % 2 if upto < len(per) else 0
    for j in range(upto):
        if per[j] % 10 == qg:
            qc[sp[j]] += 1.0; qt += 1
        if per[j] % 2 == par:
            ec[sp[j]] += 1.0; et += 1
        b = 1 if sp[j] in pmsets[j] else 0
        pc[b] += 1.0; pt[b] += 1
    zq = zs([(qc[t] + 1.0) / (qt + 10.0) if qt else 0.1 for t in range(10)])
    ze = zs([(ec[t] + 1.0) / (et + 10.0) if et else 0.1 for t in range(10)])
    zp = zs([(pc[1 if t in pmset else 0] + 1.0) / (pt[1 if t in pmset else 0] + 10.0)
             if pt[1 if t in pmset else 0] else 0.1 for t in range(10)])
    return [zq[t] + ze[t] + zp[t] for t in range(10)]

def pick(s24, s28, s38, tb):
    s = [W[0] * s24[t] + W[1] * s28[t] + W[2] * s38[t] for t in range(10)]
    chosen = []
    top24 = sorted(range(10), key=lambda x: (-s24[x], -tb[x], x))
    if s24[top24[4]] >= GUARD:
        for c, quota in ((s24, Q24), (s28, Q28)):
            for t in sorted(range(10), key=lambda x: (-c[x], -tb[x], x)):
                if quota <= 0:
                    break
                if t not in chosen:
                    chosen.append(t); quota -= 1
    for t in sorted(range(10), key=lambda x: (-s[x], -tb[x], x)):
        if len(chosen) >= 10:
            break
        if t not in chosen:
            chosen.append(t)
    return chosen

def run(dim=None, w=0.0, alpha=1.0):
    start = 300
    cnt = {k: [[0.0] * 10 for _ in range(ND[k])] for k in ND}
    hit = 0
    for i in range(start, n):
        tb = base_prior(per[i] % 10, pmsets[i], i)
        if dim is not None:
            st = DIMS[i][dim]
            row = cnt[dim][st]
            tot = sum(row)
            p = [(row[t] + alpha) / (tot + alpha * 10) for t in range(10)]
            zz = zs(p)
            tb = [tb[t] + w * zz[t] for t in range(10)]
        order = pick(C24[i], C28[i], C38[i], tb)
        if sp[i] in order[:K]:
            hit += 1
        for k in ND:
            cnt[k][DIMS[i][k]][sp[i]] += 1.0
    tot = n - start
    return round(hit * 100.0 / tot, 2), hit, tot

print('BASE(无日期维度)', run())
for dim in ('gan', 'zhi', 'lmonth', 'ldday', 'ygan', 'jq'):
    for w in (0.2, 0.5, 1.0):
        print('%-8s w=%.1f' % (dim, w), run(dim, w)[0])
