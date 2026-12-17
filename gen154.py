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
def seg_of_code(c):
    for i,(a,b) in enumerate(SEG):
        if a<=c<=b: return i
    return 9
def build(tr):
    cnt = defaultdict(Counter)
    for k in tr: cnt[rows[k]['pos']][ss[k]] += 1
    PJ = {p:[s for s,_ in sorted(cnt[p].items(), key=lambda x:-x[1])[:4]] for p in range(1,7)}
    PJ = {p:(PJ[p] or list(range(4))) for p in PJ}
    h = defaultdict(Counter); n = Counter()
    for k in tr: h[rows[k]['pos']][rows[k]['a']] += 1; n[rows[k]['pos']] += 1
    CR = {p:{c:(h[p][c]/n[p] if n[p] else 0) for c in range(1,50)} for p in range(1,7)}
    return PJ, CR

def tails(x): return x%10
def heshu(x): return (x//10 + x%10)%10

res = Counter(); tot = 0
K = 11
names = ['CR全史','CR近200','遗漏大(冷号)','遗漏小(热号)','段内序号前','段内序号后',
         '港特同尾','港特同合','港特对码(50-x)','近上期澳特','平码同尾','随机基线']
for start in (800,1000,1200,1400,1600,1800,2000,2200):
    end = min(start+200, N)
    tr = list(range(max(start,200)))
    PJ, CR = build(tr)
    hist = [rows[k]['a'] for k in tr]
    # 近200期频次
    rec_freq = {}
    for p in range(1,7):
        rec_freq[p] = Counter(rows[k]['a'] for k in tr[-200:] if rows[k]['pos']==p)
    last_seen = {}
    for p in range(1,7):
        d = {}
        for i,k in enumerate(tr):
            if rows[k]['pos']==p: d[rows[k]['a']] = i
        last_seen[p] = (d, len(tr))
    for k in range(start,end):
        r = rows[k]; pool = sorted(sum([list(range(SEG[s][0],SEG[s][1]+1)) for s in PJ[r['pos']]],[]))
        if r['a'] not in pool: continue
        tot += 1
        a = r['a']; p = r['pos']
        segi = {c: seg_of_code(c) for c in pool}
        # 段内序号
        order_in_seg = {}
        for sg in set(segi.values()):
            codes = sorted([c for c in pool if segi[c]==sg])
            for i,c in enumerate(codes): order_in_seg[c] = i
        ls, T = last_seen[p]
        pm = rows[k]['nums'] if 'nums' in rows[k] else []
        scores = {
            0: lambda c: -CR[p][c],
            1: lambda c: -rec_freq[p].get(c,0),
            2: lambda c: -(T - ls.get(c, -999)),
            3: lambda c: (T - ls.get(c, -999)),
            4: lambda c: order_in_seg[c],
            5: lambda c: -order_in_seg[c],
            6: lambda c: 0 if tails(c)==tails(r['hs']) else 1,
            7: lambda c: 0 if heshu(c)==heshu(r['hs']) else 1,
            8: lambda c: 0 if c==(50-r['hs']) else 1,
            9: lambda c: abs(c - rows[k-1]['a']) if k>0 else 0,
            10: lambda c: 0 if any(tails(c)==tails(x) for x in pm) else 1,
        }
        for idx, f in scores.items():
            srt = sorted(pool, key=lambda c:(f(c), c))
            if a in srt[:K]: res[names[idx]] += 1
        # 随机基线：确定性的伪随机，固定种子按 k
        rr = random.Random(k)
        s = pool[:]; rr.shuffle(s)
        if a in s[:K]: res['随机基线'] += 1
print(f'条件样本：开奖号在池内 {tot} 期。以下为"前 11 名覆盖开奖号"的比例')
print()
base = res['随机基线']/tot*100
for nm in names:
    v = 100*res[nm]/tot
    print(f'  {nm:16s} {v:5.2f}%   vs 随机 {base:5.2f}%   差 {v-base:+5.2f}')
json.dump({k:res[k] for k in names}, open('pick_rules.json','w'))
