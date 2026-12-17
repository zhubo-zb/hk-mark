import json, math
from collections import Counter, defaultdict
src = open('daily_pick.py').read().split('# ---------- 全量回测')[0]
src = src.replace("ao,na=upd('ao_draws.json','2'); hk,nh=upd('hk_draws.json','1')",
                  "ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))")
ns = {}; exec(src, ns)
rows = ns['rows']; SEG = ns['SEG']; N = len(rows); codes = ns['codes']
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
    return PJ, CR
RANK_ALL = Counter(); RANK_IN = Counter(); NIN = 0; NTOT = 0
ranks_by_pos = defaultdict(Counter)
for start in (800,1000,1200,1400,1600,1800,2000,2200):
    end = min(start+200, N)
    PJ, CR = build(list(range(max(start,200))))
    for k in range(start, end):
        r = rows[k]; a = r['a']; pos = r['pos']
        order = sorted(range(1,50), key=lambda c: (-CR[pos][c], c))
        rk = order.index(a) + 1
        RANK_ALL[rk] += 1; NTOT += 1
        ranks_by_pos[pos][rk] += 1
        pool = codes(PJ[pos])
        if a in pool:
            NIN += 1
            inner = sorted(pool, key=lambda c: (-CR[pos][c], c))
            RANK_IN[inner.index(a)+1] += 1
print('== 底座 4 段覆盖率 ==')
print('  开奖号落在训练段 top4 段内: %d/%d = %.1f%%（理论 20/49=40.8%%）' % (NIN, NTOT, 100*NIN/NTOT))
print()
print('== 开奖号在"底座 20 码"的 CR 排名（只有落进底座的那 %d 期）==' % NIN)
cum = 0
for i in range(1, 21):
    cum += RANK_IN[i]
    print('  排名 %2d: %4d 期  %5.1f%%   累计前%d名覆盖 %5.1f%%' % (i, RANK_IN[i], 100*RANK_IN[i]/NIN, i, 100*cum/NIN))
print()
print('== 开奖号在全 49 码 CR 排名分布（检验排序有没有信息）==')
exp = NTOT/49
chi = sum((RANK_ALL[i]-exp)**2/exp for i in range(1,50))
print('  卡方 %.1f（自由度 48，5%% 临界 65.2）→ %s' % (chi, '显著，排序有信息' if chi > 65.2 else '不显著，排序等于随机'))
for lo in range(1, 50, 10):
    seg_ = sum(RANK_ALL[i] for i in range(lo, min(lo+10, 50)))
    n_ = len(range(lo, min(lo+10, 50)))
    print('  排名 %2d-%2d: %5.1f%%  （随机期望 %.1f%%）' % (lo, min(lo+9, 49), 100*seg_/NTOT, 100*n_/49))
print()
print('== 按位置分开看：开奖号落在"该位置 CR 前 13"的比例 ==')
for p in range(1, 7):
    n = sum(ranks_by_pos[p].values())
    t13 = sum(v for rk, v in ranks_by_pos[p].items() if rk <= 13)
    t20 = sum(v for rk, v in ranks_by_pos[p].items() if rk <= 20)
    print('  pos%d %4d 期  前13名 %5.1f%%（随机 26.5%%）  前20名 %5.1f%%（随机 40.8%%）' % (p, n, 100*t13/n, 100*t20/n))
