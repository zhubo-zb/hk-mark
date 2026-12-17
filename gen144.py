import json
from collections import Counter, defaultdict
src = open('daily_pick.py').read().split('# ---------- 全量回测')[0]
src = src.replace("ao,na=upd('ao_draws.json','2'); hk,nh=upd('hk_draws.json','1')",
                  "ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))")
ns = {}; exec(src, ns)
rows = ns['rows']; N = len(rows)
def segof(c):
    for i, (a, b) in enumerate(ns['SEG']):
        if a <= c <= b: return i
    return 9
def build(tr):
    h = defaultdict(Counter); n = Counter()
    for k in tr: h[rows[k]['pos']][rows[k]['a']] += 1; n[rows[k]['pos']] += 1
    return {p: {c: h[p][c]/n[p] for c in range(1, 50)} for p in range(1, 7)}
def sim(kill):
    ok = cnt = cost = back = 0
    for start in (800,1000,1200,1400,1600,1800,2000,2200):
        end = min(start+200, N)
        CR = build(list(range(max(start,200))))
        for k in range(start, end):
            r = rows[k]; pos = r['pos']
            cold = sorted(range(1,50), key=lambda c: (CR[pos][c], c))[:kill]
            cd = [c for c in range(1,50) if c not in cold]
            cnt += 1; cost += len(cd)
            if r['a'] in cd: ok += 1; back += 47
    return cnt, 100*ok/cnt, cost/cnt, back-cost, (back-cost)/cnt
print('排除法实测（walk-forward 1600 期，每期按当期 CR 最低的 N 个号杀掉，押剩下全部）')
print(f"{'方案':22s}{'均码':>6s}{'命中':>9s}{'保本线':>9s}{'差':>7s}{'净':>9s}{'每期':>8s}")
for kill in (1, 2, 3, 4, 5, 7, 9):
    cnt, hit, av, net, per = sim(kill)
    print(f"{'杀'+str(kill)+'码 押'+str(49-kill)+'码':22s}{av:6.1f}{hit:8.2f}%{av/47*100:8.2f}%{hit-av/47*100:+7.2f}{net:9d}{per:+8.2f}")
print()
print('对照：不杀任何码，押全 49 码（保本 104.26%）')
cnt, hit, av, net, per = sim(0)
print(f"  均码 {av:.0f}  命中 {hit:.2f}%  每期 {per:+.2f} 注")
print()
print('理论：押 K 码的保本线 = K/47；押 48 码 = 102.13%，超过 100%，物理上不可能达到。')
for K in (49, 48, 47, 46, 45, 44):
    print(f"  押 {K} 码 保本 {K/47*100:6.2f}%   {'必亏' if K/47*100>=100 else '可能打平/盈利'}")
