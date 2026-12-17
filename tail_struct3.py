# -*- coding: utf-8 -*-
"""尾层结构第三波：候选池过滤 + 按 pos 自适应配额"""
import json
import tail_struct2 as T

K = 7


def build(mode, p1=0, p2=0):
    F = []
    POS = []
    for i in range(300, T.n):
        tb = T.prior(T.per[i] % 10, T.pms[i], i)
        a, b, c = T.C24[i], T.C28[i], T.C38[i]
        s = T.sc_total(a, b, c)
        if mode == 'cand':
            tops = set(sorted(range(10), key=lambda q: (-a[q], q))[:p1]) | \
                   set(sorted(range(10), key=lambda q: (-b[q], q))[:p2])
            order = sorted(tops, key=lambda q: (-s[q], -tb[q], q))
            for q in sorted(range(10), key=lambda x: (-s[x], -tb[x], x)):
                if len(order) >= K:
                    break
                if q not in order:
                    order.append(q)
        elif mode == 'quota':
            order = []
            for cc, q in ((a, 5), (b, 1)):
                for t in sorted(range(10), key=lambda x: (-cc[x], -tb[x], x)):
                    if q <= 0:
                        break
                    if t not in order:
                        order.append(t)
                        q -= 1
            for t in sorted(range(10), key=lambda x: (-s[x], -tb[x], x)):
                if len(order) >= K:
                    break
                if t not in order:
                    order.append(t)
        else:
            order = sorted(range(10), key=lambda q: (-s[q], -tb[q], q))
        F.append(1 if T.sp[i] in order[:K] else 0)
        POS.append(min(i, 6))
    return F, POS


def stat(F, tag):
    L = len(F)
    f = lambda a, b: sum(F[a:b]) * 100.0 / (b - a)
    B6 = [(round(j * L / 6), round((j + 1) * L / 6)) for j in range(6)]
    print('%-22s 全%6.2f 前半%6.2f 后半%6.2f 最差块%6.2f 留出%6.2f' % (
        tag, sum(F) * 100.0 / L, f(0, L // 2), f(L // 2, L),
        min(f(*x) for x in B6), f(L - 364, L)))


if __name__ == '__main__':
    stat(build('base')[0], 'base')
    stat(build('quota')[0], 'quota 5/1/0')
    for m24 in (6, 7, 8, 9):
        for m28 in (2, 3, 4):
            stat(build('cand', m24, m28)[0], f'cand 24top{m24} U 28top{m28}')
    # pos 自适应：pos1（当期第1个平码位）用另一套
    print('\n按 pos 分组（base vs quota）')
    for mode in ('base', 'quota'):
        F, P = build(mode)
        for k in range(1, 7):
            idx = [j for j in range(len(F)) if P[j] == k]
            if len(idx) < 40:
                continue
            print('  %-6s pos%d n=%4d 命中%6.2f%%' % (mode, k, len(idx),
                  sum(F[j] for j in idx) * 100.0 / len(idx)))
