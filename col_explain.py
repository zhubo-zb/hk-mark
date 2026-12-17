# -*- coding: utf-8 -*-
"""拆解"列向20"：位置条件号频怎么算、本期每个码的分数"""
import json, numpy as np

mo = json.load(open('mo_hist.json'))['draws']
S = np.array([d['special'] for d in mo], int)
F = json.load(open('final9.json'))
pool = np.array(F['next9']['codes'], int)
W = 5
n = len(S)                      # 2461 期，下一期是第 2461 号索引
p = n % W                       # = 1

# 位置 p 的历史样本
hp = np.arange(n) % W
sel = S[hp == p]
cnt = np.bincount(sel - 1, minlength=49)
tot = len(sel)
w = (cnt + 0.5) / (tot + 24.5)

# 池内排序
order = pool[np.argsort(-w[pool - 1])]
rows = []
for i, c in enumerate(order):
    rows.append(dict(code=int(c), hits=int(cnt[c - 1]), w=round(float(w[c - 1]), 4), rank=i + 1))

# 全 49 码的排序（对照：池外有没有更高分的）
allord = np.argsort(-w) + 1
pool_set = set(pool.tolist())
top_all = [dict(code=int(c), hits=int(cnt[c - 1]), in_pool=bool(c in pool_set)) for c in allord[:24]]

out = dict(W=W, pos=int(p), n_per_pos=int(tot), pool_size=len(pool),
           order=rows, top_all=top_all,
           cut20=rows[19]['w'] if len(rows) >= 20 else None,
           cut21=rows[20]['w'] if len(rows) > 20 else None,
           col=json.load(open('coldev5.json'))['next']['c8'] if True else None,
           base=round(1 / W, 4))
json.dump(out, open('explain_col.json', 'w'), ensure_ascii=False, indent=1)

print('位置', p, '历史样本', tot, '期望每号', round(tot / 49, 1))
print('池内排序（前 24）:')
for r in rows[:24]:
    mark = '  <-- 20 码线' if r['rank'] == 20 else ''
    print(' %2d. %02d  历史上该位置出过 %2d 次  分数 %.4f%s' % (r['rank'], r['code'], r['hits'], r['w'], mark))
print('20 码线分数', round(out['cut20'], 4), ' 第21', round(out['cut21'], 4) if out['cut21'] else None)
print('全 49 排序前 24:')
print([ (t['code'], t['hits'], '池' if t['in_pool'] else '池外') for t in top_all])
