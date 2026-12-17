# -*- coding: utf-8 -*-
"""五行 / 波色 当期构成 + 上期特码五行转移 的号码级信号实验。
数据：ao_all.json 的 numberList 提供每号 shengXiao/color/wuXing 静态属性；
dump38 提供 sc 与每期特码。
"""
import json
import numpy as np

D = json.load(open('/tmp/dump38.json', encoding='utf-8'))
T = len(D) // 49
SC = np.array([[D[i * 49 + j]['sc'] for j in range(49)] for i in range(T)], dtype=np.float64)
Y = np.array([[D[i * 49 + j]['hit'] for j in range(49)] for i in range(T)], dtype=np.int8)
C = np.array([D[j]['c'] for j in range(49)])
SP = np.array([C[np.argmax(Y[i])] if Y[i].sum() else 0 for i in range(T)])

A = json.load(open('ao_all.json', encoding='utf-8'))
WX, CL = {}, {}
for rec in A:
    for it in rec.get('numberList') or []:
        n = int(it['number'])
        WX[n] = it.get('wuXing')
        CL[n] = it.get('color')
WXS = ['金', '木', '水', '火', '土']
print('属性覆盖', len(WX), len(CL))

def wxi(c):
    return WXS.index(WX[c]) if WX.get(c) in WXS else -1

def ci(c):
    return int(CL[c]) - 1 if CL.get(c) else -1

def test(rows, kind, lam, nstate, alpha=1.0):
    cf = np.array([wxi(c) if kind == 'wx' else ci(c) for c in C])
    cnt = np.zeros((nstate, nstate))
    out = {}
    for k in (24, 28, 38):
        h = 0
        cl = cnt.copy()
        for i in rows:
            prev = wxi(SP[i - 1]) if kind == 'wx' else ci(SP[i - 1])
            nxt = wxi(SP[i]) if kind == 'wx' else ci(SP[i])
            if prev < 0 or nxt < 0:
                cl_local = cl
                p = np.full(nstate, 1.0 / nstate)
            else:
                tot = cl[prev].sum()
                p = (cl[prev] + alpha) / (tot + alpha * nstate)
                cl[prev, nxt] += 1
            z = np.log(p[cf] / (1.0 / nstate))
            score = SC[i] / (np.abs(SC[i]).std() + 1e-9) - lam * np.where(cf >= 0, z, 0.0)
            idx = np.argsort(score)[:k]
            h += int(Y[i][idx].sum())
        out[k] = round(h * 100.0 / len(rows), 2)
    return out

rows = list(range(120, T))
base = {k: round(sum(int(Y[i][np.argsort(SC[i])[:k]].sum()) for i in rows) * 100.0 / len(rows), 2) for k in (24, 28, 38)}
print('基线', base)
for kind, ns in (('wx', 5), ('color', 3)):
    for lam in (0.1, 0.3, 0.7):
        print(kind, 'lam=%.1f' % lam, test(rows, kind, lam, ns))
