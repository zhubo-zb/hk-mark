# -*- coding: utf-8 -*-
"""尾层配额结构实验：按池定额取尾 + 总分补位 / 冷尾救援位"""
import json
import itertools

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
per = [int(H38[i][1]) for i in range(n)]
sp = [int(H38[i][2]) % 10 for i in range(n)]
pms = [set(int(v) % 10 for v in str(H38[i][3]).split()) for i in range(n)]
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
            qc[sp[j]] += 1.0
            qt += 1
        b = 1 if sp[j] in pms[j] else 0
        pc[b] += 1.0
        pt[b] += 1
    zq = zs([(qc[t] + 1.0) / (qt + 10.0) if qt else 0.1 for t in range(10)])
    zp = zs([(pc[1 if t in pmset else 0] + 1.0) / (pt[1 if t in pmset else 0] + 10.0)
             if pt[1 if t in pmset else 0] else 0.1 for t in range(10)])
    return [zq[t] + zp[t] for t in range(10)]


W = (300, 200, 45)


def ranks(c, tb):
    return sorted(range(10), key=lambda q: (-c[q], -tb[q], q))


def quota_pick(q24, q28, q38, tb):
    """各池取前 q 个（去重），剩余名额按三池总分补"""
    s = [W[0] * 0 + 0 for _ in range(10)]  # placeholder
    return None


def run(mode, q24=0, q28=0, q38=0, rescue=0, resc_k=4):
    hit = 0
    tot = 0
    for i in range(300, n):
        tb = prior(per[i] % 10, pms[i], i)
        s = [W[0] * C24[i][q] + W[1] * C28[i][q] + W[2] * C38[i][q] for q in range(10)]
        chosen = []
        if mode == 'quota':
            for c, q in ((C24[i], q24), (C28[i], q28), (C38[i], q38)):
                for t in ranks(c, tb):
                    if q <= 0:
                        break
                    if t not in chosen:
                        chosen.append(t)
                        q -= 1
            for t in sorted(range(10), key=lambda q: (-s[q], -tb[q], q)):
                if len(chosen) >= K:
                    break
                if t not in chosen:
                    chosen.append(t)
        elif mode == 'rescue':
            for t in sorted(range(10), key=lambda q: (-s[q], -tb[q], q))[:K - rescue]:
                chosen.append(t)
            cold = [q for q in range(10) if q not in chosen
                    and C24[i][q] + C28[i][q] + C38[i][q] <= resc_k]
            cold.sort(key=lambda q: (-tb[q], -s[q], q))
            for t in cold[:rescue]:
                chosen.append(t)
            for t in sorted(range(10), key=lambda q: (-s[q], -tb[q], q)):
                if len(chosen) >= K:
                    break
                if t not in chosen:
                    chosen.append(t)
        else:
            chosen = sorted(range(10), key=lambda q: (-s[q], -tb[q], q))[:K]
        hit += 1 if sp[i] in chosen[:K] else 0
        tot += 1
    return round(hit * 100.0 / tot, 2)


if __name__ == '__main__':
    print('基线（总分排序）:', run('base'))
    print('\n各池定额 (q24,q28,q38|补位)')
    rows = []
    for q24, q28, q38 in itertools.product(range(0, 8), repeat=3):
        if q24 + q28 + q38 > K:
            continue
        if q24 + q28 + q38 < 3:
            continue
        r = run('quota', q24, q28, q38)
        rows.append((r, q24, q28, q38))
    rows.sort(key=lambda x: -x[0])
    for r, a, b, c in rows[:12]:
        print(f'  {a}/{b}/{c} → {r}%')
    print('\n冷尾救援位')
    for rescue in (1, 2):
        for k in (3, 4, 5):
            print(f'  救援{rescue}位 冷阈{k} → {run("rescue", rescue=rescue, resc_k=k)}%')
