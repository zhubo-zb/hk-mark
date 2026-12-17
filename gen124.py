import json, math
from collections import Counter, defaultdict
src = open('daily_pick.py').read().split('# ---------- 全量回测')[0]
src = src.replace("ao,na=upd('ao_draws.json','2'); hk,nh=upd('hk_draws.json','1')",
                  "ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))")
ns = {}; exec(src, ns)
rows = ns['rows']; SEG = ns['SEG']; N = len(rows)
zhi = ns['zhi']
def segof(c):
    for i, (a, b) in enumerate(SEG):
        if a <= c <= b: return i
    return 9
ss = [segof(r['a']) for r in rows]

def build(tr):
    # PJ: 每个 pos 用 tr 的开奖段频次 top4
    cnt = defaultdict(Counter)
    for k in tr: cnt[rows[k]['pos']][ss[k]] += 1
    PJ = {p: [s for s, _ in sorted(cnt[p].items(), key=lambda x: -x[1])[:4]] for p in range(1, 7)}
    PJ = {p: (PJ[p] or list(range(4))) for p in PJ}
    # CR: 码 × pos 命中率
    h = defaultdict(Counter); n = Counter()
    for k in tr: h[rows[k]['pos']][rows[k]['a']] += 1; n[rows[k]['pos']] += 1
    CR = {p: {c: h[p][c] / n[p] for c in range(1, 50)} for p in range(1, 7)}
    # R: 港头 × 段
    hh = defaultdict(Counter); hn = Counter()
    for k in tr: hh[rows[k]['hs'] // 10][ss[k]] += 1; hn[rows[k]['hs'] // 10] += 1
    R = {g: [hh[g][s] / max(hn[g], 1) for s in range(10)] for g in range(5)}
    # TOPS: 生肖×pos / 港特 → 最热段序列表
    TOP = {'Z': defaultdict(Counter), 'HK': defaultdict(Counter)}
    for k in tr:
        r = rows[k]
        TOP['Z'][(zhi(r['pa'], r['d']) if r['pa'] else '-', r['pos'])][ss[k]] += 1
        TOP['HK'][r['hs']][ss[k]] += 1
    def order(cnt):
        return [s for s, _ in sorted(cnt.items(), key=lambda x: -x[1])]
    TOPS = {k: {key: order(v) for key, v in d.items() if sum(v.values()) >= 30} for k, d in TOP.items()}
    return PJ, CR, R, TOPS

def base(r, PJ):
    return sorted(sum([list(range(SEG[s][0], SEG[s][1] + 1)) for s in PJ[r['pos']]], []))

def out13(r, PJ, CR):
    pool = base(r, PJ)
    cd = sorted(pool, key=lambda c: -CR[r['pos']][c])[:11]
    outs = sorted([c for c in range(1, 50) if c not in pool], key=lambda c: -CR[r['pos']][c])
    return sorted(cd + outs[:2])

def rescue(r, cd, nz, TOPS, PJ):
    p = set(cd)
    keys = {'Z': (zhi(r['pa'], r['d']) if r['pa'] else '-', r['pos']), 'HK': r['hs']}
    for kind, nk in (('Z', nz), ('HK', 2)):
        for sg in TOPS[kind].get(keys[kind], [])[:nk]:
            a, b = SEG[sg]; seg = set(range(a, b + 1))
            if not (seg & p): p |= seg
    return sorted(p)

print('walk-forward：每折只用「之前的数据」重建整套参数，预测后面 200 期')
print('%-12s %6s %6s %6s %8s %8s %7s' % ('测试期', '期数', '命中', '命中%', '期望%', '净', '每期净'))
tot_ok = tot_amt = tot_exp = 0
for start in (800, 1000, 1200, 1400, 1600, 1800, 2000, 2200):
    end = min(start + 200, N)
    PJ, CR, R, TOPS = build(list(range(max(start, 200))))
    st = 0; ok = 0; amt = 0; pk = 0.0
    for k in range(start, end):
        r = rows[k]
        cd = rescue(r, base(r, PJ), 3 + max(st, 2), TOPS, PJ) if st >= 2 else out13(r, PJ, CR)
        hh_ = r['a'] in cd; ok += hh_; amt += len(cd); pk += len(cd) / 49
        st = 0 if hh_ else st + 1
    n = end - start
    tot_ok += ok; tot_amt += amt; tot_exp += pk
    print('%d-%d %6d %6d %5.2f%% %6.2f%% %+8d %+7.2f' % (start, end, n, ok, 100 * ok / n, 100 * pk / n, ok * 47 - amt, (ok * 47 - amt) / n))
tot_n = 2400 - 800
print('合计 %d 期：命中 %d，随机期望 %.0f，净 %+d，每期 %+.2f 注，月净 %+.0f' % (
    tot_n, tot_ok, tot_exp, tot_ok * 47 - tot_amt, (tot_ok * 47 - tot_amt) / tot_n, (tot_ok * 47 - tot_amt) / tot_n * 30))
