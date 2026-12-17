# -*- coding: utf-8 -*-
"""期尾专项第二轮：状态机与结构分歧维度（此前未试）
维度：
  S1 连错状态（上期命中/1连错/2连错+）作为特尾条件先验
  S2 上期特尾落在哪些池（24/28/38 三元）
  S3 24 池与 28 池的尾集合分歧度（|尾集合差|）
  S4 三池同尾计数一致性（方差越大越不可靠）
  S5 当期 24 池最大计数 / 第 5 名计数（池陡峭度）
做法：叠进现有尾层裁决或三池总分，扫权重。
口径：1864 期（第 300 期起），配额 5/1 + GUARD3。
"""
import json

Q24, Q28, GUARD, K = 5, 1, 3, 7
W = (300, 200, 45)

def counts(s):
    c = [0] * 10
    for v in str(s).split():
        c[int(v) % 10] += 1
    return c

M38 = json.load(open('m38_auto.json', encoding='utf-8'))['hist']
M28 = json.load(open('m28_tail.json', encoding='utf-8'))['hist']
M24 = json.load(open('m24_tail.json', encoding='utf-8'))['hist']
n = min(len(M38), len(M28), len(M24))
sp = [int(M38[i][2]) % 10 for i in range(n)]
per = [int(M38[i][1]) for i in range(n)]
pmsets = [set(int(v) % 10 for v in str(M38[i][3]).split()) for i in range(n)]
C24 = [counts(M24[i][3]) for i in range(n)]
C28 = [counts(M28[i][3]) for i in range(n)]
C38 = [counts(M38[i][3]) for i in range(n)]
def tset(c): return {t for t in range(10) if c[t] > 0}
T24 = [tset(C24[i]) for i in range(n)]
T28 = [tset(C28[i]) for i in range(n)]
T38 = [tset(C38[i]) for i in range(n)]

def zs(v):
    m = sum(v) / 10.0
    d = (sum((x - m) ** 2 for x in v) / 10.0) ** 0.5
    return [(x - m) / d if d > 1e-12 else 0.0 for x in v]

def base_prior(qg, pmset, upto):
    qc = [0.0] * 10; qt = 0
    ec = [0.0] * 10; et = 0
    pc = [0.0, 0.0]; pt = [0, 0]
    par = per[upto] % 2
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

def pick(i, tb, mod=None, w=0.0, extra=None):
    s24, s28, s38 = C24[i], C28[i], C38[i]
    if extra is not None:
        s24 = [s24[t] + w * extra[t] for t in range(10)]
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

def run(mode=None, w=0.0, alpha=1.0, start=300):
    hit = 0
    streak = [0.0] * 10; st_tot = 0
    st_cnt = {0: [0.0] * 10, 1: [0.0] * 10, 2: [0.0] * 10}
    st_n = {0: 0, 1: 0, 2: 0}
    prevmiss = 0
    for i in range(start, n):
        tb = base_prior(per[i] % 10, pmsets[i], i)
        extra = None
        if mode == 'streak':
            key = min(prevmiss, 2)
            row = st_cnt[key]
            tot = st_n[key]
            p = [(row[t] + alpha) / (tot + alpha * 10) for t in range(10)]
            extra = zs(p)
        elif mode == 'struct_var':
            extra = []
            for t in range(10):
                v = [C24[i][t], C28[i][t], C38[i][t]]
                m = sum(v) / 3.0
                extra.append(-((sum((x - m) ** 2 for x in v) / 3.0) ** 0.5))
        elif mode == 'steep':
            v = sorted(C24[i], reverse=True)
            extra = [1.0 if t == max(range(10), key=lambda x: C24[i][x]) else 0.0 for t in range(10)]
        order = pick(i, tb, extra=extra, w=w)
        ok = 1 if sp[i] in order[:K] else 0
        hit += ok
        key = min(prevmiss, 2)
        st_cnt[key][sp[i]] += 1.0
        st_n[key] += 1
        prevmiss = 0 if ok else prevmiss + 1
    return round(hit * 100.0 / (n - start), 2), hit

print('BASE', run())
for w in (0.2, 0.5, 1.0, 2.0):
    print('连错状态 w=%.1f' % w, run('streak', w)[0])
for w in (0.1, 0.3, 0.6):
    print('三池方差(负) w=%.1f' % w, run('struct_var', w)[0])
for w in (0.3, 0.8):
    print('24池最陡尾 w=%.1f' % w, run('steep', w)[0])

# 连错状态的实际分布（是否真的不同）
import collections
dist = {k: collections.Counter() for k in (0, 1, 2)}
prevmiss = 0
h = 0
for i in range(300, n):
    key = min(prevmiss, 2)
    dist[key][sp[i]] += 1
    ok = 1 if sp[i] in pick(i, base_prior(per[i] % 10, pmsets[i], i))[:K] else 0
    prevmiss = 0 if ok else prevmiss + 1
print('连错状态期数', {k: sum(v.values()) for k, v in dist.items()})
print('各状态特尾分布', {k: dict(sorted(v.items())) for k, v in dist.items()})
