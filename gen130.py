import json, math
from collections import Counter, defaultdict
src = open('daily_pick.py').read().split('# ---------- 全量回测')[0]
src = src.replace("ao,na=upd('ao_draws.json','2'); hk,nh=upd('hk_draws.json','1')",
                  "ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))")
ns = {}; exec(src, ns)
rows = ns['rows']; SEG = ns['SEG']; N = len(rows); codes = ns['codes']; zhi = ns['zhi']
def segof(c):
    for i, (a, b) in enumerate(SEG):
        if a <= c <= b: return i
    return 9
def build(tr):
    cnt = defaultdict(Counter)
    for k in tr: cnt[rows[k]['pos']][segof(rows[k]['a'])] += 1
    PJ = {p: [s for s,_ in sorted(cnt[p].items(), key=lambda x:-x[1])[:8]] for p in range(1,7)}
    h = defaultdict(Counter); n = Counter()
    for k in tr: h[rows[k]['pos']][rows[k]['a']] += 1; n[rows[k]['pos']] += 1
    CR = {p: {c: h[p][c]/n[p] for c in range(1,50)} for p in range(1,7)}
    R = defaultdict(Counter); rn = Counter()
    for k in tr: R[rows[k]['hs']//10][segof(rows[k]['a'])] += 1; rn[rows[k]['hs']//10] += 1
    return PJ, CR, R, rn
def run(ks, K):
    tot=ok=0; net=0; mx=cur=0
    for start in (800,1000,1200,1400,1600,1800,2000,2200):
        end=min(start+200,N)
        PJ,CR,R,rn=build(list(range(max(start,200))))
        cur=0
        for k in range(start,end):
            r=rows[k]; a=r['a']; pos=r['pos']
            segs = PJ[pos][:ks]
            hot = max(range(10), key=lambda s: R[r['hs']//10][s]/max(rn[r['hs']//10],1))
            if hot not in segs: segs = segs[:(ks-1)] + [hot]
            pool = codes(segs)
            cd = sorted(pool, key=lambda c: (-CR[pos][c], c))[:K]
            h = a in cd
            ok += h; tot += 1; net += ((47-K) if h else -K)
            if h: cur=0
            else: cur+=1; mx=max(mx,cur)
        if cur: mx=max(mx,cur)
    return 100*ok/tot, mx, net
print('段数 × 剪到 K 码（walk-forward 1600 期，平注 1）')
print('%-14s %7s %7s %9s %8s' % ('方案','命中','最长连','净','每期'))
for ks in (4,5,6,7,8):
    for K in (13,15,17):
        h,mx,net=run(ks,K)
        print('%-14s %6.2f%% %6d %9d %8.2f' % ('%d段剪%d码'%(ks,K), h, mx, net, net/1600))
