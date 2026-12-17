import json, random
from collections import Counter, defaultdict
src = open('daily_pick.py').read().split('# ---------- 全量回测')[0]
src = src.replace("ao,na=upd('ao_draws.json','2'); hk,nh=upd('hk_draws.json','1')",
                  "ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))")
ns = {}; exec(src, ns)
rows = ns['rows']; SEG = ns['SEG']; N = len(rows)
def segof(c):
    for i,(a,b) in enumerate(SEG):
        if a<=c<=b: return i
    return 9
ss = [segof(r['a']) for r in rows]
def build(tr):
    cnt = defaultdict(Counter)
    for k in tr: cnt[rows[k]['pos']][ss[k]] += 1
    PJ = {p:[s for s,_ in sorted(cnt[p].items(), key=lambda x:-x[1])[:4]] for p in range(1,7)}
    PJ = {p:(PJ[p] or list(range(4))) for p in PJ}
    h = defaultdict(Counter); n = Counter()
    for k in tr: h[rows[k]['pos']][rows[k]['a']] += 1; n[rows[k]['pos']] += 1
    CR = {p:{c:(h[p][c]/n[p] if n[p] else 0) for c in range(1,50)} for p in range(1,7)}
    m = defaultdict(Counter)
    for k in tr: m[rows[k]['pos']][rows[k]['a']] += 1
    return PJ, CR
def base(r,PJ): return sorted(sum([list(range(SEG[s][0],SEG[s][1]+1)) for s in PJ[r['pos']]],[]))

K = 11
out = Counter(); tot = 0
votehist = Counter()
for start in (800,1000,1200,1400,1600,1800,2000,2200):
    end = min(start+200,N); tr = list(range(max(start,200)))
    PJ, CR = build(tr)
    recf = {p: Counter(rows[k]['a'] for k in tr[-200:] if rows[k]['pos']==p) for p in range(1,7)}
    ls = {}
    for p in range(1,7):
        d = {}
        for i,k in enumerate(tr):
            if rows[k]['pos']==p: d[rows[k]['a']] = i
        ls[p] = (d, len(tr))
    for k in range(start,end):
        r = rows[k]; pool = base(r,PJ); a = r['a']; p = r['pos']
        if a not in pool: continue
        tot += 1
        # 段内序号
        ois = {}
        for sg in set(segof(c) for c in pool):
            codes = sorted([c for c in pool if segof(c)==sg])
            for i,c in enumerate(codes): ois[c] = i
        L, T = ls[p]
        pm = r.get('nums', [])
        def tl(x): return x%10
        def hs(x): return (x//10+x%10)%10
        rules = [
            lambda c: -CR[p][c],
            lambda c: -recf[p].get(c,0),
            lambda c: -(T-L.get(c,-999)),
            lambda c: (T-L.get(c,-999)),
            lambda c: ois[c],
            lambda c: -ois[c],
            lambda c: 0 if tl(c)==tl(r['hs']) else 1,
            lambda c: 0 if hs(c)==hs(r['hs']) else 1,
            lambda c: 0 if c==(50-r['hs']) else 1,
            lambda c: abs(c-rows[k-1]['a']) if k>0 else 0,
            lambda c: 0 if any(tl(c)==tl(x) for x in pm) else 1,
        ]
        votes = Counter()
        rulesets = []
        for f in rules:
            s = sorted(pool, key=lambda c:(f(c), c))
            s11 = s[:K]
            rulesets.append(set(s11))
            for c in s11: votes[c] += 1
        # 投票排序
        vt = sorted(pool, key=lambda c:(-votes[c], -CR[p][c]))
        if a in vt[:K]: out['vote_top11'] += 1
        # 共识门槛
        for th in (6,7,8,9):
            cand = [c for c in pool if votes[c]>=th]
            if a in cand: out[f'consensus_{th}'] += sum(1 for _ in [0])
        # 只统计是否被覆盖，且记录码数
        # 交集法：只在票>=6 的码里押
        for th in (5,6,7,8):
            cand = sorted([c for c in pool if votes[c]>=th], key=lambda c:-votes[c])
            if a in cand[:K]: out[f'only_ge{th}_top11'] += 1
        votehist[tuple(sorted(votes.values(), reverse=True)[:K])] += 1

print(f'条件样本 {tot} 期（开奖号在池内 19-20 码）')
print()
for key in ['vote_top11','only_ge5_top11','only_ge6_top11','only_ge7_top11','only_ge8_top11']:
    if out[key]:
        print(f'  {key:18s} {100*out[key]/tot:5.2f}%')
print()
print('对照：单规则 CR排序 60.15% / 港特对码 60.46% / 随机 57.10%')
print()
# 得票分布
allvotes=Counter()
for t,c in votehist.items(): allvotes[c]+=1
print('11码的得票数分布(前11名的票数):')
for k2 in sorted(allvotes):
    print(f'  票数{k2}: {allvotes[k2]} 期')
