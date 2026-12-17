import json
from collections import Counter, defaultdict
from bisect import bisect_left
src = open('daily_pick.py').read().split('# ---------- 全量回测')[0]
src = src.replace("ao,na=upd('ao_draws.json','2'); hk,nh=upd('hk_draws.json','1')",
                  "ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))")
ns = {}; exec(src, ns)
rows = ns['rows']; SEG = ns['SEG']; N = len(rows); zhi = ns['zhi']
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
    CR = {p:{c:h[p][c]/n[p] for c in range(1,50)} for p in range(1,7)}
    return PJ, CR

def base(r,PJ):
    return sorted(sum([list(range(SEG[s][0],SEG[s][1]+1)) for s in PJ[r['pos']]],[]))
def out13(r,PJ,CR):
    pool = base(r,PJ)
    cd = sorted(pool, key=lambda c:-CR[r['pos']][c])[:11]
    outs = sorted([c for c in range(1,50) if c not in pool], key=lambda c:-CR[r['pos']][c])
    return sorted(cd+outs[:2])

# ---- walk-forward 1600 期 ----
rec = []
for start in (800,1000,1200,1400,1600,1800,2000,2200):
    end = min(start+200, N)
    PJ, CR = build(list(range(max(start,200))))
    for k in range(start,end):
        r = rows[k]; cd = out13(r,PJ,CR)
        rec.append(dict(k=k, pos=r['pos'], d=r['d'], hs=r['hs'], a=r['a'], cd=cd,
                        hit=1 if r['a'] in cd else 0))
amt = sum(len(x['cd']) for x in rec); ok = sum(x['hit'] for x in rec); n = len(rec)
net = ok*47 - amt

# 连错
streaks = []; cur = 0; longest = 0; lpos = 0
for i,x in enumerate(rec):
    if x['hit']: 
        if cur: streaks.append(cur); cur = 0
    else:
        cur += 1
        if cur > longest: longest = cur; lpos = i
if cur: streaks.append(cur)
dist = Counter(streaks)

# 命中后归因：错的时候开奖号在哪个头
miss_head = Counter(); hit_head = Counter()
for x in rec:
    (hit_head if x['hit'] else miss_head)[x['a']//10] += 1
# 错的时候，开奖号离池子最近的那段
segmiss = Counter()
for x in rec:
    if not x['hit']:
        segmiss[segof(x['a'])] += 1

# 按月
mon = defaultdict(lambda:[0,0,0])
for x in rec:
    m = x['d'][:7]; mon[m][0] += 1; mon[m][1] += x['hit']; mon[m][2] += len(x['cd'])
mons = sorted(mon)

# 分段 200
seg200 = []
for i in range(0,n,200):
    block = rec[i:i+200]
    o = sum(y['hit'] for y in block); a2 = sum(len(y['cd']) for y in block)
    seg200.append((block[0]['d'], block[-1]['d'], len(block), o, 100*o/len(block), o*47-a2, (o*47-a2)/len(block)))

json.dump(dict(rec=rec, dist=dict(dist), longest=longest, lpos=lpos,
               miss_head=dict(miss_head), hit_head=dict(hit_head), segmiss=dict(segmiss),
               mons=mons, mon={k:v for k,v in mon.items()}, seg200=seg200,
               ok=ok, n=n, amt=amt, net=net),
          open('stat13.json','w'))
print('walk-forward 13 码：%d 期 命中 %.2f%% 均码 %.1f 净 %+d 每期 %+.2f 月 %+.0f 最长连错 %d'
      % (n, 100*ok/n, amt/n, net, net/n, net/n*30, longest))
print('连错分布', dict(sorted(dist.items())))
print('错期开奖头', dict(sorted(miss_head.items())))
print('命中头', dict(sorted(hit_head.items())))
print('分段:')
for s in seg200: print('  %s~%s %d 期 命中 %5.2f%% 净 %+6d 每期 %+.2f' % s)
print('最近12月:')
for m in mons[-12:]:
    v = mon[m]; print('  %s %3d期 命中 %5.2f%% 净 %+5d' % (m, v[0], 100*v[1]/v[0], v[1]*47-v[2]))
