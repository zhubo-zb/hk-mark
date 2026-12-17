# -*- coding: utf-8 -*-
"""九肖不变（9 肖 / 36 码）下，把各种杀肖法拼成投票，看连错能不能压下来"""
import json, collections
import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
N = len(rows)
ORDER = ['鼠', '牛', '虎', '兔', '龙', '蛇', '马', '羊', '猴', '鸡', '狗', '猪']
IX = {z: i for i, z in enumerate(ORDER)}
CMc = [codes_map(l) for l in lys]
Pr = np.load('pr_cache.npz')['Pr']; PR_OK = np.load('pr_cache.npz')['ok']

RED = {1, 2, 7, 8, 12, 13, 18, 19, 23, 24, 29, 30, 34, 35, 40, 45, 46}
BLUE = {3, 4, 9, 10, 14, 15, 20, 25, 26, 31, 36, 37, 41, 42, 47, 48}


def col(n):
    return '红' if n in RED else ('蓝' if n in BLUE else '绿')


def seg(n):
    return (n - 1) // 7


def tsum(n):
    return sum(int(c) for c in str(n))


def big(n):
    return '大' if n >= 25 else '小'


def odd(n):
    return '单' if n % 2 else '双'


Z = np.array([IX[z] for z in zods])          # 每期特肖索引
NUM = np.array(nums)

# ---------- 每个方法给出 12 肖的“保留分” ----------
def s_hot(w, t):
    s = np.zeros(12)
    for z in Z[max(0, t - w):t]:
        s[z] += 1
    return s


def s_abs(t, w=200):
    s = np.full(12, -1e9)
    for z in range(12):
        for k in range(1, min(w, t) + 1):
            if Z[t - k] == z:
                s[z] = -k
                break
    return s


def s_tr(t, w=400):
    s = np.zeros(12)
    if t < 2:
        return s
    last = Z[t - 1]
    for k in range(1, min(w, t - 1) + 1):
        if Z[t - 1 - k] == last:
            s[Z[t - k]] += 1
    return s


def s_attr(t, attr, w=10):
    """号码属性（尾/波色/分段/合尾/大小/单双）近 w 期最热 1~2 类 -> 肖保留分"""
    c = collections.Counter(attr(int(x)) for x in NUM[max(0, t - w):t])
    hot = [k for k, v in c.most_common(2)]
    s = np.zeros(12)
    for i, z in enumerate(ORDER):
        for n in CMc[t][z]:
            if attr(n) in hot:
                s[i] += 1
    return s


M = {
    '热10': lambda t: s_hot(10, t),
    '热30': lambda t: s_hot(30, t),
    '热50': lambda t: s_hot(50, t),
    '热100': lambda t: s_hot(100, t),
    '最近出': lambda t: s_abs(t),
    '转移': lambda t: s_tr(t),
    'LR概率': lambda t: Pr[t].copy(),
    '热尾': lambda t: s_attr(t, lambda n: n % 10, 10),
    '热波色': lambda t: s_attr(t, col, 10),
    '热段': lambda t: s_attr(t, seg, 14),
    '热合尾': lambda t: s_attr(t, lambda n: tsum(n) % 10, 10),
    '热大小': lambda t: s_attr(t, big, 10),
    '热单双': lambda t: s_attr(t, odd, 10),
    '冷10': lambda t: -s_hot(10, t),
}

def rank(s):
    """返回 12 肖排序（分高在前）"""
    sc = np.asarray(s, float)
    sc = sc + np.random.RandomState(0).rand(12) * 1e-6   # 稳定打散并列
    return list(np.argsort(-sc))


def keep9(s):
    return rank(s)[:9]


def ev(keep, tag):
    hits = 0; n = 0; nc = 0; ret = 0.0; mx = 0; cur = 0
    recs = []
    for t in range(100, N):
        z9 = keep[t]
        codes = sorted(sum([CMc[t][ORDER[i]] for i in z9], []))
        hit = NUM[t] in set(codes)
        nc += len(codes); n += 1
        if hit:
            hits += 1; ret += 46.0 / len(codes) - 1.0; cur = 0
        else:
            ret -= 1.0; cur += 1; mx = max(mx, cur)
        recs.append((t, hit, cur))
    print('%-22s 中%5.2f%% 均%4.1f码 每元%+6.2f%% 最长连错%d' % (tag, 100 * hits / n, nc / n, 100 * ret / n, mx))
    return dict(rate=hits / n, nc=nc / n, ret=ret / n, mx=mx, recs=recs, n=n)


# ---------- 单法 ----------
print('单法（每法剔 3 肖、留 9 肖）')
single = {}
for name, f in M.items():
    keep = {t: keep9(f(t)) for t in range(100, N)}
    single[name] = ev(keep, name)

# ---------- 投票 ----------
print('\n投票：各法给出“保留 9 肖”，按票数取前 9')
def vote(methods, weights=None, tie_lr=True):
    keep = {}
    for t in range(100, N):
        v = np.zeros(12)
        for j, nm in enumerate(methods):
            w = 1.0 if weights is None else weights[j]
            for i in keep9(M[nm](t)):
                v[i] += w
        if tie_lr and 'LR概率' not in methods:
            v = v + Pr[t] * 0.05
        keep[t] = list(np.argsort(-v))[:9]
    return keep


EN = {
    '全14法': list(M.keys()),
    '除掉冷10': [k for k in M if k != '冷10'],
    '热+最近+转移': ['热10', '热30', '热50', '热100', '最近出', '转移'],
    '热+属性六法': ['热10', '热30', '热尾', '热波色', '热段', '热合尾'],
    '热+转移+LR': ['热10', '热30', '热50', '转移', 'LR概率'],
    '八大法': ['热10', '热30', '热50', '热100', '转移', 'LR概率', '热尾', '热段'],
}
ens = {}
for nm, ms in EN.items():
    ens[nm] = ev(vote(ms), '投票·' + nm)

json.dump(dict(single={k: {kk: vv for kk, vv in v.items() if kk != 'recs'} for k, v in single.items()},
               ens={k: {kk: vv for kk, vv in v.items() if kk != 'recs'} for k, v in ens.items()}),
          open('vote9.json', 'w'), ensure_ascii=False)
print('\n写 vote9.json')
