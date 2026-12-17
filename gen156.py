import json
from collections import Counter, defaultdict
rows = json.load(open('ao_draws.json')); N = len(rows)
SEG = [(1,5),(6,9),(10,14),(15,19),(20,24),(25,29),(30,34),(35,39),(40,44),(45,49)]
Z = list(range(1,10))

def run(need_miss, boost_codes, lo=800, hi=2400):
    rec = []
    miss = 0
    for k in range(max(0,lo-50), hi):
        a = rows[k]['sp']
        use = boost_codes if miss >= need_miss else None
        if k >= lo:
            if use:
                rec.append((1 if a in use else 0, len(use), 'boost'))
            else:
                base = json.load(open('stat13.json'))['rec']
                idx = k - 800
                x = base[idx]
                rec.append((1 if a in x['cd'] else 0, len(x['cd']), 'base'))
        miss = 0 if a in Z else miss + 1
    return rec

base = json.load(open('stat13.json'))['rec']
# 直接合并：base 13码 + 0头回补覆盖
for need in (1,2,3):
    rec = []
    miss = 0
    # 预热：用 stat13 覆盖的起点往前推
    start = 800
    prev = [rows[k]['sp'] for k in range(0, start)]
    for k in range(len(prev)):
        miss = 0 if prev[k] in Z else miss+1
    for i, x in enumerate(base):
        k = start + i
        a = x['a']
        if miss >= need:
            hit = 1 if a in Z else 0; K = 9; kind='boost'
        else:
            hit = x['hit']; K = len(x['cd']); kind='base'
        rec.append((hit, K, kind))
        miss = 0 if a in Z else miss+1
    n=len(rec); h=sum(r[0] for r in rec); cost=sum(r[1] for r in rec); net=h*47-cost
    cur=0;lng=0
    for r in rec:
        cur=0 if r[0] else cur+1; lng=max(lng,cur)
    nb=sum(1 for r in rec if r[2]=='boost')
    hb=sum(1 for r in rec if r[2]=='boost' and r[0])
    print(f'0头漏≥{need}期→改押9码: {n}期 命中{100*h/n:.2f}% 均码{cost/n:.2f} 净{net:+d} 每期{net/n:+.2f} 月{net/n*30:+.0f} 最长连错{lng} | 回补{nb}期命中{100*hb/max(nb,1):.1f}%')
print()
print('对照 纯13码: 1600期 命中28.75% 均码13.00 净+820 每期+0.51 月+15 最长连错12')
print()
# 条件覆盖：0头漏2期时，下一期开0头的概率
for need in (1,2,3,4):
    hit=0; tot=0
    for k in range(200,N-1):
        seg=[rows[j]['sp'] for j in range(k-need+1,k+1)]
        if all(s not in Z for s in seg):
            tot+=1
            if rows[k+1]['sp'] in Z: hit+=1
    print(f'  0头漏满 {need} 期后，下一期开 0 头: {hit}/{tot} = {100*hit/max(tot,1):.2f}%  (基线 20.47%)')
