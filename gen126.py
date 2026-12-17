import json, math
from collections import Counter, defaultdict
src = open('daily_pick.py').read().split('# ---------- 全量回测')[0]
src = src.replace("ao,na=upd('ao_draws.json','2'); hk,nh=upd('hk_draws.json','1')",
                  "ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))")
ns = {}; exec(src, ns)
rows = ns['rows']; SEG = ns['SEG']; N = len(rows); zhi = ns['zhi']; pick = ns['pick']; codes = ns['codes']
NM = ['01-05','06-09','10-14','15-19','20-24','25-29','30-34','35-39','40-44','45-49']
HD = ['0头','1头','2头','3头','4头']
def head(c): return min(c // 10, 4)
def segof(c):
    for i, (a, b) in enumerate(SEG):
        if a <= c <= b: return i
    return 9
def build(tr):
    cnt = defaultdict(Counter)
    for k in tr: cnt[rows[k]['pos']][segof(rows[k]['a'])] += 1
    PJ = {p: [s for s,_ in sorted(cnt[p].items(), key=lambda x:-x[1])[:4]] for p in range(1,7)}
    PJ = {p: (PJ[p] or list(range(4))) for p in PJ}
    h = defaultdict(Counter); n = Counter()
    for k in tr: h[rows[k]['pos']][rows[k]['a']] += 1; n[rows[k]['pos']] += 1
    CR = {p: {c: h[p][c]/n[p] for c in range(1,50)} for p in range(1,7)}
    R = defaultdict(Counter); rn = Counter()
    for k in tr: R[rows[k]['hs']//10][segof(rows[k]['a'])] += 1; rn[rows[k]['hs']//10] += 1
    Rr = {g: [R[g][s]/max(rn[g],1) for s in range(10)] for g in range(5)}
    TOP = {'Z': defaultdict(Counter), 'HK': defaultdict(Counter)}
    for k in tr:
        r = rows[k]
        TOP['Z'][(zhi(r['pa'], r['d']) if r['pa'] else '-', r['pos'])][segof(r['a'])] += 1
        TOP['HK'][r['hs']][segof(r['a'])] += 1
    TOPS = {k: {key: [s for s,_ in sorted(v.items(), key=lambda x:-x[1])] for key,v in d.items() if sum(v.values())>=30}
            for k,d in TOP.items()}
    return PJ, CR, Rr, TOPS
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
errs = []
allcnt = Counter(); errcnt = Counter()
for start in (800,1000,1200,1400,1600,1800,2000,2200):
    end = min(start+200, N)
    PJ, CR, Rr, TOPS = build(list(range(max(start,200))))
    st = 0
    for k in range(start, end):
        r = rows[k]
        bs, selA, rep = pick(r['pos'], r['hs']//10, r['hs']%10)
        # 不插换的纯底座（用于判断"插换是否把对头换掉"）
        base_seg = set(PJ[r['pos']])
        used = st >= 2
        cd = rescue(r, base(r,PJ), 3+st, TOPS) if used else out13(r,PJ,CR)
        h = r['a'] in cd
        allcnt[(r['hs']//10, head(r['a']))] += 1
        if not h:
            errcnt[(r['hs']//10, head(r['a']))] += 1
            poolh = {head(c) for c in cd}
            seg = segof(r['a'])
            hh_ = head(r['a'])
            if rep and rep[0] == 'SPECIAL':
                why = '特例规则(小尾+大头→01-09+40-49)'
            elif used:
                why = '救援期扩段后仍漏'
            elif hh_ not in poolh:
                if hh_ in {head(x) for x in codes(base_seg)}:
                    why = '港头插换把该头整段换出去'
                else:
                    why = '底座本来就没有这个头'
            else:
                why = '押了这个头，但段内码没选到'
            errs.append(dict(d=r['d'], p=r['pos'], hs=r['hs'], a=r['a'], pos=r['pos'],
                             pool=sorted(cd), k=len(cd), why=why, used=used, st=st,
                             rep=(rep[0] if rep else '-'), poolh=sorted(poolh), head=hh_, seg=seg))
        st = 0 if h else st + 1
json.dump(dict(errs=errs, allcnt={f'{a}|{b}':v for (a,b),v in allcnt.items()},
               errcnt={f'{a}|{b}':v for (a,b),v in errcnt.items()}),
          open('err_stat.json','w'), ensure_ascii=False, default=int)
print('错误期数', len(errs))
wc = Counter(e['why'] for e in errs)
for w, c in wc.most_common():
    print('  %-30s %5d  %.1f%%' % (w, c, 100*c/len(errs)))
print()
print('港头 × 澳头（全期 / 其中错）')
print('%-5s %s' % ('港头', ' '.join('%12s' % h for h in HD)))
for g in range(5):
    print('%-5s %s' % ('%d头' % g, ' '.join('%5d/%-6d' % (allcnt[(g,i)], errcnt[(g,i)]) for i in range(5))))
print()
print('按开奖头：错误数 / 期数 / 错率 / 最常见错因')
for i in range(5):
    n = sum(allcnt[(g,i)] for g in range(5)); e = sum(errcnt[(g,i)] for g in range(5))
    if not n: continue
    sub = Counter(x['why'] for x in errs if x['head']==i)
    top = sub.most_common(2)
    print('  %s %4d/%4d = %.1f%%   %s' % (HD[i], e, n, 100*e/n, '; '.join('%s %d' % (a,b) for a,b in top)))
