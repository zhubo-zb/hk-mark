import json
from collections import Counter, defaultdict
src = open('daily_pick.py').read().split('# ---------- 全量回测')[0]
src = src.replace("ao,na=upd('ao_draws.json','2'); hk,nh=upd('hk_draws.json','1')",
                  "ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))")
ns = {}; exec(src, ns)
rows = ns['rows']; SEG = ns['SEG']; N = len(rows)
ao_all = json.load(open('ao_draws.json'))
print('=== 一、尾数（全库 %d 期）===' % len(ao_all))
tc = Counter(x['sp']%10 for x in ao_all)
n = len(ao_all)
SZ = {0:4, 1:5,2:5,3:5,4:5,5:5,6:5,7:5,8:5,9:5}
print(' 尾  码数  实际开出率   保本线    差')
for t in range(10):
    r = 100*tc[t]/n; be = SZ[t]/47*100
    print(f'  {t}   {SZ[t]}    {r:6.2f}%     {be:6.2f}%   {r-be:+5.2f}')
print()
print('=== 二、两期港头组合 -> 澳彩头（5x5 卡方）===')
# 按窗口取港特序列
from collections import OrderedDict
win = OrderedDict()
for r in rows:
    key = (r['d'], r['hs'])
    win.setdefault(r['d'], r['hs'])
ds = sorted(win.keys())
hseq = [win[d] for d in ds]
print('窗口数', len(hseq))
m2 = defaultdict(Counter)
pos_m2 = defaultdict(lambda: defaultdict(Counter))
for r in rows:
    d = r['d']
    if d not in win: continue
    i = ds.index(d) if False else None
# 高效索引
idx = {d:i for i,d in enumerate(ds)}
for r in rows:
    i = idx.get(r['d'])
    if i is None or i < 1: continue
    key = (hseq[i-1]//10, hseq[i]//10)
    m2[key][r['a']//10] += 1
    pos_m2[r['pos']][key][r['a']//10] += 1
tot_all = sum(sum(c.values()) for c in m2.values())
base = Counter()
for k,c in m2.items():
    for h,v in c.items(): base[h]+=v
print('  基线澳头分布:', {h:round(100*base[h]/tot_all,1) for h in range(5)})
print()
print('  两期港头组合 -> 澳头（只列样本>=40的组合）:')
for k in sorted(m2, key=lambda k:-sum(m2[k].values())):
    t = sum(m2[k].values())
    if t < 40: continue
    line = '  '.join(f'{h}头{100*m2[k][h]/t:4.1f}%' for h in range(5))
    print(f'  港{k[0]}头->{k[1]}头  {t:4d}期  {line}')
print()
# 卡方
import math
def chi2(tab):
    r=len(tab); c=len(tab[0]); rt=[sum(row) for row in tab]; ct=[sum(tab[i][j] for i in range(r)) for j in range(c)]; tt=sum(rt)
    x=0
    for i in range(r):
        for j in range(c):
            e=rt[i]*ct[j]/tt
            if e>0: x+=(tab[i][j]-e)**2/e
    return x,(r-1)*(c-1)
tab=[[m2.get((a,b),Counter()).get(h,0) for h in range(5)] for a in range(5) for b in range(5)]
tab=[[x for x in row] for row in tab]
x,df=chi2(tab)
print(f'  25x5 一阶二联卡方 {x:.2f}  df={df}  临界(df=96,0.05)≈119.9')
