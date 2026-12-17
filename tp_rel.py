# -*- coding: utf-8 -*-
"""逆向：特码与平码、上一期与这一期的关系（带内部随机标签对照）"""
import json, numpy as np

mo = json.load(open('mo_hist.json'))['draws']
hk = json.load(open('hk_hist.json'))['draws']
ORDER = ['鼠', '牛', '虎', '兔', '龙', '蛇', '马', '羊', '猴', '鸡', '狗', '猪']

def prep(ds):
    nums = np.array([d['numbers'] for d in ds], int)      # (n,6)
    sp = np.array([d['special'] for d in ds], int)
    zi = np.array([[ORDER.index(z) for z in d['zodiac']] for d in ds], int)  # 7 个（含特肖）
    wob = np.array([d['wave'] for d in ds])
    return nums, sp, zi, wob

def feats(nums, sp, onehot):
    """onehot: 每期哪一个位置是特码（0..6），用于随机标签对照"""
    n = len(sp)
    row = np.arange(n)
    alln = np.concatenate([nums, sp[:, None]], axis=1)   # 7 号，最后一列是真特码
    d = []
    for i in range(n):
        seven = alln[i]
        t = seven[onehot[i]]
        others = np.delete(seven, onehot[i])
        dist = np.abs(others - t)
        d.append([
            dist.min(),                          # 最近平码距离
            dist.mean(),                         # 平均距离
            int((t % 10) in set((others % 10).tolist())),      # 同尾
            int(np.any(np.abs(others - t) == 1)),               # 邻号
            int(np.any(np.minimum(np.abs(others - t), 49 - np.abs(others - t)) == 1)),
            int((t in (7, 14, 21, 28, 35, 42, 49))),            # 特码是 7 的倍数
            int(t > others.mean()),              # 特码大于平码均值
            int(abs(t - others.mean()) ),        # 与平码均值的偏差
        ])
    return np.array(d, float)

def summarize(F):
    return dict(near=F[:, 0].mean(), avg=F[:, 1].mean(),
                tail=F[:, 2].mean(), near1=F[:, 3].mean(),
                wrap1=F[:, 4].mean(), mult7=F[:, 5].mean(),
                above=F[:, 6].mean(), dev=F[:, 7].mean(),
                near_med=float(np.median(F[:, 0])))

rng = np.random.default_rng(20261213)
out = {}
for name, ds in (('mo', mo), ('hk', hk)):
    nums, sp, zi, wob = prep(ds)
    n = len(sp)
    real = feats(nums, sp, np.full(n, 6))
    # 随机标签：每期 7 个号里随机挑一个当"特码"
    labels = rng.integers(0, 7, size=(400, n))
    nulls = [summarize(feats(nums, sp, labels[r])) for r in range(400)]
    key = lambda s, k: s[k]
    res = {'real': {k: round(float(v), 4) for k, v in summarize(real).items()}, 'null': {}, 'p': {}}
    for k in ('near', 'avg', 'tail', 'near1', 'wrap1', 'mult7', 'above'):
        vals = np.array([x[k] for x in nulls]); rv = summarize(real)[k]
        res['null'][k] = dict(med=round(float(np.median(vals)), 4),
                              q5=round(float(np.percentile(vals, 5)), 4),
                              q95=round(float(np.percentile(vals, 95)), 4),
                              p=round(float((np.abs(vals - np.median(vals)) >= abs(rv - np.median(vals))).mean()), 4))
    out[name] = res

# 生肖转移 12x12（上期特肖 -> 本期特肖）
def trans(zi):
    zs = zi[:, 6]
    T = np.zeros((12, 12))
    for i in range(len(zs) - 1): T[zs[i], zs[i + 1]] += 1
    return T

from scipy import stats
for name, ds in (('mo', mo), ('hk', hk)):
    nums, sp, zi, wob = prep(ds)
    T = trans(zi)
    p = float(stats.chi2_contingency(T)[1])
    # 牛之后开什么
    zs = zi[:, 6]
    niu = ORDER.index('牛')
    nxt = zs[1:][zs[:-1] == niu]
    eats = np.bincount(nxt, minlength=12)
    # 最近 10 次 牛->?
    idx = [i for i in range(len(zs) - 1) if zs[i] == niu][-12:]
    seq = [(int(ds[i]['issue']), ORDER[zs[i]], ORDER[zs[i + 1]]) for i in idx]
    out[name]['trans_p'] = round(p, 4)
    out[name]['after_niu'] = dict(cnt=[int(x) for x in eats],
                                  exp=round(float(len(nxt)) / 12, 1),
                                  n=int(len(nxt)),
                                  recent=seq)

# 上一期特码 -> 本期特码 的距离（vs 打乱期序）
for name, ds in (('mo', mo), ('hk', hk)):
    nums, sp, zi, wob = prep(ds)
    d = np.abs(sp[1:] - sp[:-1])
    d = np.minimum(d, 49 - d)
    p = sp.copy(); rng.shuffle(p)
    nd = np.minimum(np.abs(p[1:] - p[:-1]), 49 - np.abs(p[1:] - p[:-1]))
    out[name]['lag1'] = dict(real_mean=round(float(d.mean()), 3), null_mean=round(float(nd.mean()), 3),
                             real_same=round(float((sp[1:] == sp[:-1]).mean()), 4),
                             null_same=round(float((p[1:] == p[:-1]).mean()), 4))

json.dump(out, open('tprel.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk in ('real',)} for k, v in out.items()}, ensure_ascii=False))
for name in ('mo', 'hk'):
    r = out[name]
    print('---', name, '真实:', r['real'])
    print('   实时p:', {k: v['p'] for k, v in r['p'].items()})
    print('   生肖转移 p', r['trans_p'], '牛之后开（近12次）', r['after_niu']['recent'][-6:])
