import json, bisect
from collections import defaultdict
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
ao.sort(key=lambda x:(x['date'],int(x['period'])))
hk.sort(key=lambda x:(x['date'],int(x['period'])))
hd=[x['date'] for x in hk]
Z26=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
def zoff(y): return ((2026-y)%12+12)%12
def zodiac(n,y): return Z26[(n-1+zoff(y))%12]
def road_z(z,y):
    mn=min(n for n in range(1,50) if zodiac(n,y)==z); t=mn%10
    return '147' if t in (1,4,7) else ('258' if t in (2,5,8) else '0369')
def road_x(n,y): return road_z(zodiac(n,y),y)
def road_t(n):
    t=n%10
    return '147' if t in (1,4,7) else ('258' if t in (2,5,8) else '0369')
def hd_(n): return 0 if n<10 else n//10
rows=[]
for r in ao:
    i=bisect.bisect_left(hd,r['date'])-1
    if i<0: continue
    h=hk[i]; hy=int(h['date'][:4])
    g=road_x(h['sp'],hy)+'/'+road_t(h['sp'])
    rows.append(dict(d=r['date'],p=r['period'],sp=r['sp'],hkd=h['date'],hksp=h['sp'],g=g))
print('总期数',len(rows))
print('起',rows[0]['d'],'止',rows[-1]['d'])
gc=defaultdict(int)
for x in rows: gc[x['g']]+=1
for g in sorted(gc): print('  %-10s %d期'%(g,gc[g]))
json.dump(rows,open('full_rows.json','w'),ensure_ascii=False,default=int)
print('--- 期号连续性 ---')
seq=[int(x['p']) for x in rows if x['d'][:4]=='2026']
print('2026 期号 %d..%d 共%d期'%(seq[0],seq[-1],len(seq)))
gaps=[(seq[i],seq[i+1]) for i in range(len(seq)-1) if seq[i+1]-seq[i]!=1]
print('2026 断号:',gaps if gaps else '无')
s2=[int(x['p']) for x in rows]
g2=[(s2[i],s2[i+1]) for i in range(len(s2)-1) if s2[i+1]-s2[i]!=1]
print('全量断号处:',len(g2),g2[:10])
