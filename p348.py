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
def hd(n): return 0 if n<10 else n//10
def cs(y,S,T,meth,heads=None):
    xs=set([n for n in range(1,50) if road_x(n,y)==S])
    ts=set([n for n in range(1,50) if road_t(n)==T])
    u=xs&ts if meth=='∩' else xs|ts
    if heads: u=set([x for x in u if hd(x) in heads])
    return u
y=2026
S,T='147','147'
L1=cs(y,S,T,'∩',(0,4))
L2=L1|cs(y,'0369','0369','∩')
L3=L2|cs(y,S,T,'∪')
L4=L3|cs(y,'0369','0369','∪')
print('147/147 各层 2026 码单')
for nm,u in [('L1 交集0+4头',L1),('L2 +对面∩',L2),('L3 +本格∪',L3),('L4 +对面∪ 全',L4)]:
    print(' %-14s %2d码：%s'%(nm,len(u),' '.join('%02d'%x for x in sorted(u))))
print()
print('147肖全集:', ' '.join('%02d'%x for x in sorted([n for n in range(1,50) if road_x(n,y)=='147'])))
print('147尾全集:', ' '.join('%02d'%x for x in sorted([n for n in range(1,50) if road_t(n)=='147'])))
print('0369肖全集:', ' '.join('%02d'%x for x in sorted([n for n in range(1,50) if road_x(n,y)=='0369'])))
print('0369尾全集:', ' '.join('%02d'%x for x in sorted([n for n in range(1,50) if road_t(n)=='0369'])))
print()
miss=[n for n in range(1,50) if n not in L4]
print('L4 全未覆盖:', ' '.join('%02d'%x for x in miss), '（%d码）'%len(miss))
