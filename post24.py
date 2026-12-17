# -*- coding: utf-8 -*-
"""24 码池的尾结构后处理实验
思路：24 码由 38 码剔除 14 码，若剔错尾则整尾失守。
变体 A：38 池内按 (尾分 s + λ*tb) 排序取前 24
变体 B：保留 24 池原码，但把落在「被杀尾」的码替换为 38 池中落在「选中尾」的码
回测口径与生产一致（n=2164，起点由 m38 hist 决定）
"""
import json

W = (300, 200, 45)
K = 7
GUARD = 3


def counts(s):
    c = [0] * 10
    for v in str(s).split():
        c[int(v) % 10] += 1
    return c


M38 = json.load(open('m38_auto.json', encoding='utf-8'))
M28 = json.load(open('m28_tail.json', encoding='utf-8'))
M24 = json.load(open('m24_tail.json', encoding='utf-8'))
M24P = json.load(open('m24_auto.json', encoding='utf-8'))

H38, H28, H24 = M38['hist'], M28['hist'], M24['hist']
n = min(len(H38), len(H28), len(H24), len(M24P['hist']))
sp = [int(H38[i][2]) % 10 for i in range(n)]
per = [int(H38[i][1]) for i in range(n)]
pmsets = [set(int(v) % 10 for v in str(H38[i][3]).split()) for i in range(n)]
C24 = [counts(H24[i][3]) for i in range(n)]
C28 = [counts(H28[i][3]) for i in range(n)]
C38 = [counts(H38[i][3]) for i in range(n)]
P24 = [sorted(int(v) for v in str(M24P['hist'][i][3]).split()) for i in range(n)]
P38 = [sorted(int(v) for v in str(H38[i][3]).split()) for i in range(n)]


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
    zp = [(pc[1 if t in pmset else 0] + 1.0) / (pt[1 if t in pmset else 0] + 10.0)
          if pt[1 if t in pmset else 0] else 0.1 for t in range(10)]
    zp = zs(zp)
    return [zq[t] + ze[t] + zp[t] for t in range(10)]


def tailscore(s24, s28, s38, qg, pmset, upto):
    s = [W[0] * s24[t] + W[1] * s28[t] + W[2] * s38[t] for t in range(10)]
    tb = prior(qg, pmset, upto)
    chosen = []
    top24 = sorted(range(10), key=lambda x: (-s24[x], -tb[x], x))
    if s24[top24[4]] >= GUARD:
        for c, quota in ((s24, 5), (s28, 1)):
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


def rateof(sel, start=300):
    h = sum(1 for i in range(start, n) if (M38['hist'][i][2] and 0) or int(M38['hist'][i][2]) in set(sel[i]))
    return round(h * 100.0 / (n - start), 2), h, n - start


def seg(sel, start=300):
    r, h, t = rateof(sel, start)
    B = [(300 + round(j * (n - 300) / 6), 300 + round((j + 1) * (n - 300) / 6)) for j in range(6)]
    ws = min(sum(1 for i in range(a, b) if int(M38['hist'][i][2]) in set(sel[i])) * 100.0 / (b - a) for a, b in B)
    ho = sum(1 for i in range(n - 364, n) if int(M38['hist'][i][2]) in set(sel[i])) * 100.0 / 364
    h2 = sum(1 for i in range((n + 300) // 2, n) if int(M38['hist'][i][2]) in set(sel[i])) * 100.0 / (n - (n + 300) // 2)
    return dict(rate=r, hit=h, tot=t, worst=round(ws, 2), hold=round(ho, 2), h2=round(h2, 2))


def build(mode, lam=0.0, keep_kill=False, p32=None):
    sel = {}
    for i in range(300, n):
        order, s, tb = tailscore(C24[i], C28[i], C38[i], per[i] % 10, pmsets[i], i)
        ok_tails = set(order[:K])
        code_score = {}
        for c in P38[i]:
            t = c % 10
            code_score[c] = (s[t] + lam * tb[t], 1 if t in ok_tails else 0)
        if mode == 'A':
            sel[i] = sorted(P38[i], key=lambda c: (-code_score[c][0], c))[:24]
        elif mode == 'B':
            base = P24[i][:]
            keep = [c for c in base if (c % 10) in ok_tails]
            rest = [c for c in base if (c % 10) not in ok_tails]
            extra = [c for c in P38[i] if c not in base and (c % 10) in ok_tails]
            extra.sort(key=lambda c: (-code_score[c][0], c))
            out = keep[:]
            for c in extra:
                if len(out) >= 24:
                    break
                out.append(c)
            if len(out) < 24:
                rest.sort(key=lambda c: (-code_score[c][0], c))
                for c in rest:
                    if len(out) >= 24:
                        break
                    out.append(c)
            sel[i] = out
        elif mode == 'C':  # 两池合一：24池原码 + 38池补，按尾分排序取 24
            cand = set(P24[i]) | set(P38[i])
            sel[i] = sorted(cand, key=lambda c: (-code_score[c][0], c))[:24]
    return sel


print('生产 24 池基准', seg({i: set(P24[i]) for i in range(300, n)}))
print('生产 38 池        ', seg({i: set(P38[i]) for i in range(300, n)}))
for lam in (0.0, 0.3, 0.6, 1.0):
    print('A lam=%.1f' % lam, seg(build('A', lam)))
for lam in (0.0, 0.3, 0.6, 1.0):
    print('B lam=%.1f' % lam, seg(build('B', lam)))
for lam in (0.0, 0.3, 0.6):
    print('C lam=%.1f' % lam, seg(build('C', lam)))
