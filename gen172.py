import json
from collections import Counter
ao=[x for x in json.load(open('ao_draws.json')) if x['sp']]
rec=json.load(open('stat13.json'))['rec']
HD={0:list(range(1,10)),1:list(range(10,20)),2:list(range(20,30)),3:list(range(30,40)),4:list(range(40,50))}
def H(v): return v//10

def stat(seq,label):
    n=len(seq); h=sum(1 for v in seq if v[0]); K=sum(v[1] for v in seq); net=h*47-K
    cur=0;lng=0;runs=[]
    for v in seq:
        if v[0]:
            if cur: runs.append(cur)
            cur=0
        else: cur+=1; lng=max(lng,cur)
    if cur: runs.append(cur)
    print(f'  {label:34s} 均码{K/n:5.2f} 命中{100*h/n:5.2f}% 保本{K/n/47*100:5.2f}% 净{net:+6d} 每期{net/n:+.2f} 月{net/n*30:+.0f} 连错{lng:2d} ≥8:{sum(1 for r in runs if r>=8):2d} ≥12:{sum(1 for r in runs if r>=12)}')
    return net

def build(rulefn):
    """rulefn(prev) -> 该期押的码集合，None 表示用原 13 码"""
    seq=[]
    for x in rec:
        k=x['k']; prev=H(ao[k-1]['sp'])
        pool=rulefn(prev)
        p = pool if pool else set(x['cd'])
        seq.append((ao[k]['sp'] in p, len(p)))
    return seq

print('=== 只在“上期4头”那 345 期换打法，其余期原13码 ===')
print('  对照：该345期原13码 命中24.64% 每期-1.42')
combos={
 '0+4头(19码,集中2头)': set(HD[0])|set(HD[4]),
 '0+2+4头(29码,3头)':   set(HD[0])|set(HD[2])|set(HD[4]),
 '0+1+2+4头(39码,4头)': set(HD[0])|set(HD[1])|set(HD[2])|set(HD[4]),
 '五头全押(49码)':      set(range(1,50)),
 '均匀每头4码(20码)':    set([1,4,7,9, 10,13,16,19, 20,23,26,29, 30,33,36,39, 40,43,46,49]),
 '均匀每头2码(10码)':    set([1,9, 10,19, 20,29, 30,39, 40,49]),
 '均匀每头6码(30码)':    set([1,3,5,7,8,9, 10,12,14,16,18,19, 20,22,24,26,28,29, 30,32,34,36,38,39, 40,42,44,46,48,49]),
}
for name,pool in combos.items():
    s=[(ao[x['k']]['sp'] in pool, len(pool)) for x in rec if H(ao[x['k']-1]['sp'])==4]
    hh=sum(1 for v in s if v[0]); net=47*hh-len(pool)*len(s)
    cur=0;lng=0
    for v in s:
        if v[0]: cur=0
        else: cur+=1; lng=max(lng,cur)
    print(f'  {name:22s} 345期 命中{100*hh/len(s):5.2f}% 保本{len(pool)/47*100:5.2f}% 净{net:+5d} 每期{net/len(s):+.2f} 该档连错{lng}')
print()
print('=== 拉到全 1600 期（其他档仍原13码）===')
for name,pool in combos.items():
    stat(build(lambda p: pool if p==4 else None), name)
print()
print('=== 三档全改的版本，分别用 19码 / 29码 / 39码 ===')
for name,pool in (('0+4头19码',set(HD[0])|set(HD[4])),('0+2+4头29码',set(HD[0])|set(HD[2])|set(HD[4])),('0+1+2+4头39码',set(HD[0])|set(HD[1])|set(HD[2])|set(HD[4]))):
    def r(p,pool=pool):
        if p==0: return pool
        if p==1: return set(HD[0])|set(HD[1]) if name!='0+1+2+4头39码' else pool
        if p==4: return pool
        return None
    stat(build(r), '三档·'+name)
print()
print('=== 纯随机均匀基线：随机挑 20 码（全库 2463 期理论）===')
print('  20码保本 42.55%，随机命中 20/49=40.82%，每期 47*0.4082-20 = -0.81')
print('  10码保本 21.28%，随机命中 10/49=20.41%，每期 47*0.2041-10 = -0.41')
