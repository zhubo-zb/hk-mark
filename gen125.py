import json, math
from collections import Counter, defaultdict
src = open('daily_pick.py').read().split('# ---------- 全量回测')[0]
src = src.replace("ao,na=upd('ao_draws.json','2'); hk,nh=upd('hk_draws.json','1')",
                  "ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))")
ns = {}; exec(src, ns)
rows = ns['rows']; SEG = ns['SEG']; N = len(rows); zhi = ns['zhi']
def segof(c):
    for i, (a, b) in enumerate(SEG):
        if a <= c <= b: return i
    return 9
ss = [segof(r['a']) for r in rows]
def build(tr):
    cnt = defaultdict(Counter)
    for k in tr: cnt[rows[k]['pos']][ss[k]] += 1
    PJ = {p: [s for s,_ in sorted(cnt[p].items(), key=lambda x:-x[1])[:4]] for p in range(1,7)}
    PJ = {p: (PJ[p] or list(range(4))) for p in PJ}
    h = defaultdict(Counter); n = Counter()
    for k in tr: h[rows[k]['pos']][rows[k]['a']] += 1; n[rows[k]['pos']] += 1
    CR = {p: {c: h[p][c]/n[p] for c in range(1,50)} for p in range(1,7)}
    TOP = {'Z': defaultdict(Counter), 'HK': defaultdict(Counter)}
    for k in tr:
        r = rows[k]
        TOP['Z'][(zhi(r['pa'], r['d']) if r['pa'] else '-', r['pos'])][ss[k]] += 1
        TOP['HK'][r['hs']][ss[k]] += 1
    TOPS = {k: {key: [s for s,_ in sorted(v.items(), key=lambda x:-x[1])] for key,v in d.items() if sum(v.values())>=30}
            for k,d in TOP.items()}
    return PJ, CR, TOPS
def base(r, PJ): return sorted(sum([list(range(SEG[s][0],SEG[s][1]+1)) for s in PJ[r['pos']]], []))
def out13(r, PJ, CR):
    pool = base(r, PJ)
    cd = sorted(pool, key=lambda c:-CR[r['pos']][c])[:11]
    outs = sorted([c for c in range(1,50) if c not in pool], key=lambda c:-CR[r['pos']][c])
    return sorted(cd+outs[:2])
def rescue(r, cd, nz, TOPS):
    p = set(cd)
    keys = {'Z': (zhi(r['pa'], r['d']) if r['pa'] else '-', r['pos']), 'HK': r['hs']}
    for kind, nk in (('Z', nz), ('HK', 2)):
        for sg in TOPS[kind].get(keys[kind], [])[:nk]:
            a,b = SEG[sg]; seg = set(range(a,b+1))
            if not (seg & p): p |= seg
    return sorted(p)

def sim(mode, bet=1.0):
    tot_ok = tot_cost = tot_back = 0; cur = 0; mx = 0; runs = Counter(); n = 0
    for start in (800,1000,1200,1400,1600,1800,2000,2200):
        end = min(start+200, N)
        PJ, CR, TOPS = build(list(range(max(start,200))))
        st = 0
        for k in range(start,end):
            r = rows[k]
            if mode == 'base':
                cd = rescue(r, base(r,PJ), 3+max(st,2), TOPS) if st >= 2 else out13(r,PJ,CR)
            elif mode == 'blank1':
                cd = list(range(1,50)) if st >= 1 else out13(r,PJ,CR)
            elif mode == 'blank2':
                cd = list(range(1,50)) if st >= 2 else (rescue(r, base(r,PJ), 3+st, TOPS) if st>=1 else out13(r,PJ,CR))
            elif mode == 'wide2':
                if st >= 2: cd = rescue(r, base(r,PJ), 7, TOPS)
                elif st == 1: cd = rescue(r, base(r,PJ), 5, TOPS)
                else: cd = out13(r,PJ,CR)
            elif mode == 'wide3':
                if st >= 2: cd = sorted(set(rescue(r, base(r,PJ), 7, TOPS)) | set(rescue(r, base(r,PJ), 9, TOPS)))
                elif st == 1: cd = rescue(r, base(r,PJ), 6, TOPS)
                else: cd = out13(r,PJ,CR)
            h = r['a'] in cd
            unit = bet if mode != 'flat' else 13.0/len(cd)
            tot_ok += h; tot_cost += len(cd)*unit
            if h: tot_back += 47*unit
            if not h:
                cur += 1; mx = max(mx, cur)
            else:
                if cur: runs[cur] += 1
                cur = 0
            st = 0 if h else st+1
            n += 1
        if cur: runs[cur] += 1
    net = tot_back - tot_cost
    return n, tot_ok, net, net/n, mx, dict(sorted(runs.items()))

print('walk-forward 1600 期（无泄漏），看连错长度和代价')
print('%-24s %6s %7s %9s %9s %8s' % ('方案', '命中率', '最长连错', '净(注)', '每期', '月净'))
for mode, label in (('base','现方案：13码+递增救援'), ('blank1','连错1期后全包49码'), ('blank2','连错2期后全包49码'),
                    ('wide2','连错1期35码/2期45码'), ('wide3','连错1期40码/2期50码')):
    n, ok, net, per, mx, runs = sim(mode)
    print('%-24s %6.2f%% %7d %+9d %+9.2f %+8.0f   连错分布%s' % (label, 100*ok/n, mx, net, per, per*30, runs))
n, ok, net, per, mx, runs = sim('base', bet=1.0)
print()
print('固定总投入（每期只押 13 注，码多则单注变小，注只能取整到 0.01）')
n2, ok2, net2, per2, mx2, runs2 = sim('flat')
print('%-24s %6.2f%% %7d %+9.2f %+9.2f %+8.0f' % ('13码+递增救援 固定13注', 100*ok2/n2, mx2, net2, per2, per2*30))
