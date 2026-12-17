# -*- coding: utf-8 -*-
"""7 尾层扩维实验：在现有三层加权 + 配额 + z 裁决的框架上，
接入「与池无关的原始特征」作为第四层（WI 权重）和/或并入裁决 z（WZ）。
WI=0 且 WZ=0 时等价原算法 83.48%。
"""
import json
import os
import sys

W = (300, 200, 45)
K = int(os.environ.get('TK', '7'))
GUARD = int(os.environ.get('TGUARD', '3'))
Q24 = int(os.environ.get('TQ24', '5'))
Q28 = int(os.environ.get('TQ28', '1'))
WI = float(os.environ.get('WI', '0'))    # 独立特征 → 加权层
WZ = float(os.environ.get('WZ', '0'))    # 独立特征 z → 裁决
WS = float(os.environ.get('WS', '0'))    # 裁决 z 混入主排序（s += WS*tb）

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

ao = json.load(open('ao_draws.json', encoding='utf-8'))
ao.sort(key=lambda r: (r['date'], r['period']))
hk = json.load(open('hk_draws.json', encoding='utf-8'))
hk.sort(key=lambda r: (r['date'], r['period']))
_sp = [r['sp'] for r in ao]
_n49 = [r['nums'] for r in ao]
_hksp = [r['sp'] for r in hk]
_hkn = [r['nums'] for r in hk]
_hkp = 0
HKPREV = []
for r in ao:
    while _hkp + 1 < len(hk) and hk[_hkp + 1]['date'] < r['date']:
        _hkp += 1
    HKPREV.append(_hkp if hk[_hkp]['date'] < r['date'] else max(0, _hkp - 1))

ZOD = ['马', '蛇', '龙', '兔', '虎', '牛', '鼠', '猪', '狗', '鸡', '猴', '羊']
def zod_of(x):
    return ZOD[(x - 1) % 12]

# 把 ao 的期序号对齐到 H38 的行：H38 每行含 date/period，直接按 period+date 查
AOMAP = {}
for idx, r in enumerate(ao):
    AOMAP[(r['date'][:4], int(r['period']))] = idx

def indep(aoi, t):
    """与池完全无关的 8 个原始特征，全部只用第 aoi 期之前的数据"""
    codes = [t + 10 * k for k in range(5) if 1 <= t + 10 * k <= 49]
    if t == 0:
        codes = [10, 20, 30, 40]
    f10 = sum(1 for j in range(max(0, aoi - 10), aoi) if _sp[j] % 10 == t)
    f30 = sum(1 for j in range(max(0, aoi - 30), aoi) if _sp[j] % 10 == t)
    miss = 0
    for j in range(aoi - 1, max(-1, aoi - 60), -1):
        if _sp[j] % 10 == t:
            break
        miss += 1
    dprev = (t - _sp[aoi - 1] % 10) % 10 if aoi > 0 else 5
    hi = HKPREV[aoi]
    hkf = sum(1 for j in range(max(0, hi - 5), hi + 1) if _hksp[j] % 10 == t)
    hkd = (t - _hksp[hi] % 10) % 10
    recent = set()
    for j in range(max(0, aoi - 10), aoi):
        recent |= set(_n49[j])
    n49hit = sum(1 for x in codes if x in recent)
    zp = zod_of(_sp[aoi - 1]) if aoi > 0 else ZOD[0]
    zodhit = sum(1 for x in codes if zod_of(x) == zp)
    return [f10, f30, miss, dprev, hkf, hkd, n49hit, zodhit]

def zs(v):
    m = sum(v) / 10.0
    d = (sum((x - m) ** 2 for x in v) / 10.0) ** 0.5
    return [(x - m) / d if d > 1e-12 else 0.0 for x in v]

per = [int(H38[i][1]) for i in range(n)]
sp = [int(H38[i][2]) % 10 for i in range(n)]
pmsets = [set(int(v) % 10 for v in str(H38[i][3]).split()) for i in range(n)]
C24 = [counts(H24[i][3]) for i in range(n)]
C28 = [counts(H28[i][3]) for i in range(n)]
C38 = [counts(H38[i][3]) for i in range(n)]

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
    zp_ = [(pc[1 if t in pmset else 0] + 1.0) / (pt[1 if t in pmset else 0] + 10.0)
           if pt[1 if t in pmset else 0] else 0.1 for t in range(10)]
    zp_ = zs(zp_)
    return [zq[t] + ze[t] + zp_[t] for t in range(10)]

def pick(s24, s28, s38, qg, pmset, upto, aoi):
    s = [W[0] * s24[t] + W[1] * s28[t] + W[2] * s38[t] for t in range(10)]
    idf = [indep(aoi, t) for t in range(10)]
    if WI:
        # 8 个特征线性合成一个计数级得分，标准到 0~8 量级
        raw = [sum(x) for x in idf]
        zz = zs(raw)
        for t in range(10):
            s[t] += WI * zz[t]
    tb = prior(qg, pmset, upto)
    if WS:
        for t in range(10):
            s[t] = s[t] + WS * tb[t]
    if WZ:
        zz2 = [zs([idf[t][k] for t in range(10)]) for k in range(8)]
        for t in range(10):
            tb[t] += WZ * sum(zz2[k][t] for k in range(8)) / 8.0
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

start = 300
hit = 0
YR = {}
for i in range(start, n):
    key = (str(int(H38[i][0])), int(H38[i][1]))
    aoi = AOMAP.get(key)
    if aoi is None:
        continue
    order, _, _ = pick(C24[i], C28[i], C38[i], per[i] % 10, pmsets[i], i, aoi)
    ok = sp[i] in order[:K]
    if ok:
        hit += 1
    y = str(int(H38[i][0]))
    YR.setdefault(y, [0, 0])
    YR[y][1] += 1
    YR[y][0] += 1 if ok else 0
total = n - start
rate = round(hit * 100.0 / total, 2)
print('WI=%-5s WZ=%-5s WS=%-5s  %d/%d = %.2f%%%s' % (WI, WZ, WS, hit, total, rate, '   ← 超过 83.48' if rate > 83.48 else ''))
if os.environ.get('YEARSPLIT'):
    print('   分年: ' + '  '.join('%s %.2f%%' % (y, YR[y][0] * 100.0 / YR[y][1]) for y in sorted(YR)))
