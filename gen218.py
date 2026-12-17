import json
from collections import defaultdict

src = open('daily_pick.py').read().split('# ---------- 全量回测')[0]
src = src.replace("ao,na=upd('ao_draws.json','2'); hk,nh=upd('hk_draws.json','1')",
                  "ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json')); na=nh=0")
ns = {}
exec(src, ns)
rows = ns['rows']; SEG = ns['SEG']; NM = ns['NM']; PJ = ns['PJ']; R = ns['R']
CR = ns['CR']; TOPS = ns['TOPS']; RSL = ns['RSL']; trim = ns['trim']
codes = ns['codes']; zhi = ns['zhi']


def pick_v(pos, g, gw, v):
    tail_lim = 6 if v in ('tail6', 'tail6+swap') else 4
    if pos <= 3 and g >= 3 and gw <= tail_lim:
        return [0, 1, 8, 9], [0, 1, 8, 9], ['SPECIAL']
    if pos >= 5:
        return list(ns['POSPOOL'][pos]), list(ns['POSPOOL'][pos]), ['POOL']
    base = list(PJ[pos])
    low = min(base, key=lambda i: R[g][i])
    top1 = max(range(10), key=lambda i: R[g][i])
    order = sorted(range(10), key=lambda i: -R[g][i])
    outside = [s for s in order if s not in base]
    if v == 'five' and pos == 1 and outside:
        return base + [outside[0]], base + [outside[0]], []
    if v in ('swap', 'tail6+swap') and pos == 1 and outside:
        return base, [outside[0] if i == low else i for i in base], [[NM[outside[0]], NM[low]]]
    if top1 in base:
        return base, base, []
    return base, [top1 if i == low else i for i in base], [[NM[top1], NM[low]]]


def base13_v(r, v):
    bs, sel, _ = pick_v(r['pos'], r['hs'] // 10, r['hs'] % 10, v)
    return trim(r['pos'], codes(sel))


def out13_v(r, v):
    pool = sorted(base13_v(r, v))
    cd = sorted(pool, key=lambda c: -CR[r['pos']][c])[:11]
    out = sorted([c for c in range(1, 50) if c not in pool], key=lambda c: -CR[r['pos']][c])
    return sorted(cd + out[:2])


def rescue_v(r, cd, nz):
    p = set(cd)
    keys = {'Z': (zhi(r['pa'], r['d']) if r['pa'] else '-', r['pos']), 'HK': r['hs']}
    for kind in ('Z', 'HK'):
        nk = RSL['HK'] if kind == 'HK' else nz
        for s in TOPS[kind].get(keys[kind], [])[:nk]:
            seg = set(range(SEG[s][0], SEG[s][1] + 1))
            if not (seg & p):
                p |= seg
    return sorted(p)


def run(v):
    hit = 0; net = 0; sz = 0; mx = 0; cur = 0; cur_s = 0
    h13 = n13 = hr = nr = 0
    for r in rows:
        cd = rescue_v(r, base13_v(r, v), 3 + cur_s) if cur_s >= 2 else out13_v(r, v)
        is_hit = r['a'] in cd
        net += (47 - len(cd)) if is_hit else -len(cd)
        sz += len(cd); hit += is_hit
        if len(cd) <= 13:
            n13 += 1; h13 += is_hit
        else:
            nr += 1; hr += is_hit
        cur = 0 if is_hit else cur + 1
        mx = max(mx, cur)
        cur_s = 0 if is_hit else cur_s + 1
    return dict(hit=100 * hit / len(rows), sz=sz / len(rows), net=net, mx=mx,
                h13=100 * h13 / max(1, n13), n13=n13, hr=100 * hr / max(1, nr), nr=nr)


VS = ['base', 'tail6', 'swap', 'tail6+swap', 'five']
res = {}
for v in VS:
    res[v] = run(v)
print('%-12s %7s %7s %9s %8s | %s' % ('方案', '命中率', '均码', '净注', '最长连错', '13码档 / 救援档'))
for v in VS:
    x = res[v]
    print('%-12s %6.2f%% %7.2f %+9d %8d | %.2f%%(%d期) / %.2f%%(%d期)' % (
        v, x['hit'], x['sz'], x['net'], x['mx'], x['h13'], x['n13'], x['hr'], x['nr']))
json.dump(res, open('pos1_variants.json', 'w'), ensure_ascii=False)
