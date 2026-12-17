# -*- coding: utf-8 -*-
"""38 池定向补丁：只救「被配额剔掉、但 sc 排名很靠前」的码。

诊断依据（2164 期）：
  A 组（配额剔掉的真码，87 期）：sc 排名中位 35，其中排名 20-30 的有 18 期
  B 组（配额救回的真码，116 期）：sc 排名中位 43，几乎都在 39 以上
  → 排名很靠前却被剔除，多半是配额误伤；排名 31+ 的则确实该让位。
只按排名阈值 T 触发，不动其他期。
"""
import json

H = json.load(open('m38_auto.json', encoding='utf-8'))['hist']
D = json.load(open('/tmp/dump38.json', encoding='utf-8'))
n = len(H)

ROWS = []
for i in range(n):
    blk = {x['c']: x for x in D[i * 49:(i + 1) * 49]}
    order = sorted(blk, key=lambda c: blk[c]['sc'])
    ROWS.append(dict(sp=int(H[i][2]),
                     pool=set(int(v) for v in H[i][3].split()),
                     order=order,
                     rank={c: k + 1 for k, c in enumerate(order)},
                     sc={c: blk[c]['sc'] for c in blk}))

base = sum(1 for r in ROWS if r['sp'] in r['pool']) * 100.0 / n
print('基线 %.2f%%' % base)

def patch(T, k=1, only_tail=True):
    hits = 0
    trig = 0
    for r in ROWS:
        sel = set(r['pool'])
        top38 = set(r['order'][:38])
        only_sc = sorted(top38 - r['pool'], key=lambda c: r['rank'][c])
        only_pool = r['pool'] - top38
        if only_sc and only_pool:
            add = [c for c in only_sc if r['rank'][c] <= T][:k]
            if add:
                drop = sorted(only_pool, key=lambda c: -r['sc'][c])[:len(add)]
                sel = (sel - set(drop)) | set(add)
                trig += 1
        if r['sp'] in sel:
            hits += 1
    return hits * 100.0 / n, trig

print('\n阈值 T（只救排名 ≤ T 的被剔码）:')
for T in (22, 25, 28, 30, 32, 34, 36, 38):
    rt, trig = patch(T)
    print('  T=%-3d %.2f%%  触发 %d 期' % (T, rt, trig))

# 触发条件下的"纯度"：这些被救码里有多少真的是特码
print('\n纯度（被救码中真为特码的比例）:')
for T in (25, 30, 32, 34, 38):
    tot = hit = 0
    for r in ROWS:
        top38 = set(r['order'][:38])
        only_pool = r['pool'] - top38
        if not only_pool:
            continue
        for c in top38 - r['pool']:
            if r['rank'][c] <= T:
                tot += 1
                if c == r['sp']:
                    hit += 1
    print('  T=%-3d 被救码 %d 个，其中真特码 %d（%.1f%%，随机基线约 2%%)' % (
        T, tot, hit, hit * 100.0 / max(1, tot)))
