# -*- coding: utf-8 -*-
"""把港彩迁移模型分当剔码信号，与生产 24 池混合，看能否提高 24 档命中率。"""
import json
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
import hk_model as H

HK = H.load('hk_draws.json'); AO = H.load('ao_draws.json')
HKTR = [r for r in HK if r['date'] < '2020-01-01']
Xh, yh, Th = H.feats(HKTR, start=100)
clf = HistGradientBoostingClassifier(max_iter=200, max_depth=4, learning_rate=0.06,
                                     min_samples_leaf=40, l2_regularization=1.0, random_state=0)
clf.fit(Xh, yh)
Xa, ya, Ta = H.feats(AO, start=100)
PA = clf.predict_proba(Xa)[:, 1].reshape(Ta, 49)   # 行 i ↔ 期 index 100+i
M24 = json.load(open('m24_auto.json', encoding='utf-8'))['hist']
M38 = json.load(open('m38_auto.json', encoding='utf-8'))['hist']
n = len(M24)
assert n == len(M38) == 2164
off = len(AO) - n              # 2164 期对应 AO 尾部
def S(x): return set(int(v) for v in str(x).split())
P24 = [S(h[3]) for h in M24]; P38 = [S(h[3]) for h in M38]
SP = [int(h[2]) for h in M38]
def pr(i):
    return PA[off + i - 100]
base = round(sum(1 for i in range(n) if SP[i] in P24[i]) * 100.0 / n, 2)
print('24 池基线', base, '（n=%d，含前 300 期）' % n)
def rate(sel):
    return round(sum(1 for i in range(n) if SP[i] in sel[i]) * 100.0 / n, 2)
for t in (2, 3, 4, 6, 8):
    sel = {}
    for i in range(n):
        p = pr(i); cidx = np.array(H.CODES)
        pv = {c: p[c - 1] for c in cidx}
        low = sorted(P24[i], key=lambda c: pv[c])[:t]
        out = P24[i] - set(low)
        pool = 49 if False else set()
        cand = sorted((P38[i] | set(range(1, 50))), key=lambda c: -pv[c])
        for c in cand:
            if len(out) >= 24: break
            if c not in out: out.add(c)
        sel[i] = out
    print('剔%d换模型高分' % t, rate(sel))
for t in (2, 4, 6):
    sel = {}
    for i in range(n):
        p = pr(i); pv = {c: p[c - 1] for c in H.CODES}
        low = sorted(P24[i], key=lambda c: pv[c])[:t]
        out = P24[i] - set(low)
        cand = sorted(P38[i] - out, key=lambda c: -pv[c])
        for c in cand:
            if len(out) >= 24: break
            out.add(c)
        sel[i] = out
    print('剔%d换38池模型高分' % t, rate(sel))
