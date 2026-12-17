import json,math
ao=json.load(open('ao_draws.json'));N=len(ao)
ZY={2020:0,2021:1,2022:2,2023:3,2024:4,2025:5,2026:6}
NUM='鼠牛虎兔龙蛇马羊猴鸡狗猪'
def zy(d):return ZY[int(d[:4])]
def zod(n,z):return (z-(n-1)%12)%12
def sx(k,y):return (ZY[y]-(k-1))%12
def mon(i):return int(ao[i]['date'][5:7])
def yr(i):return int(ao[i]['date'][:4])

# 反向押"月肖"4码 —— 逐年 + 连错 + 分段
print(f"{'年':<6}{'期数':>5}{'命中%':>8}{'保本8.51':>9}{'每期':>8}{'净':>7}{'最长连错':>8}")
allidx=list(range(2,N))
for y in [None]+list(range(2020,2027)):
    idx=[i for i in allidx if (y is None or yr(i)==y)]
    if not idx: continue
    h=0;cur=0;mx=0;net=0
    for i in idx:
        z=sx(mon(i),yr(i))
        if zod(ao[i]['sp'],z)==z: h+=1;net+=43;cur=0
        else: net-=4;cur+=1;mx=max(mx,cur)
    t=len(idx)
    lbl='全样本' if y is None else str(y)
    print(f"{lbl:<6}{t:>5}{100*h/t:>8.2f}{8.51:>9.2f}{net/t:>+8.2f}{net:>+7d}{mx:>8}")

# 五段
print("\n五段：")
seg=len(allidx)//5
for s in range(5):
    part=allidx[s*seg:(s+1)*seg] if s<4 else allidx[4*seg:]
    h=0;net=0
    for i in part:
        z=sx(mon(i),yr(i))
        if zod(ao[i]['sp'],z)==z: h+=1;net+=43
        else: net-=4
    print(f"  第{s+1}段 {len(part)}期 命中{100*h/len(part):>5.2f}% 每期{net/len(part):>+6.2f}")

# 月×肖 矩阵（跨全部年份，看哪些月-肖对特别准）
print(f"\n{'月':<4}{'目标肖':<6}{'期数':>5}{'该肖开出':>8}{'率%':>7}{'z':>6}")
mat=[]
for m in range(1,13):
    idx=[i for i in allidx if mon(i)==m]
    z26=sx(m,2026)
    hh=sum(1 for i in idx if zod(ao[i]['sp'],zy(ao[i]['date']))==sx(m,yr(i)))
    t=len(idx)
    p=hh/t;base=4/49
    zz=(p-base)/math.sqrt(base*(1-base)/t)
    mat.append((m,NUM[z26],t,hh,100*p,zz))
    print(f"{m:<4}{NUM[z26]:<6}{t:>5}{hh:>8}{100*p:>7.2f}{zz:>6.2f}")

# 逐年看 12月
print("\n12月（杀羊/押羊）：")
for y in range(2020,2027):
    idx=[i for i in allidx if mon(i)==12 and yr(i)==y]
    if not idx: continue
    hh=sum(1 for i in idx if zod(ao[i]['sp'],zy(ao[i]['date']))==sx(12,y))
    print(f"  {y}: {hh}/{len(idx)} = {100*hh/len(idx):.2f}%  押4码每期{47*hh/len(idx)-4:+.2f}")

# 剔除12月后
idx=[i for i in allidx if mon(i)!=12]
h=sum(1 for i in idx if zod(ao[i]['sp'],zy(ao[i]['date']))==sx(mon(i),yr(i)))
print(f"\n剔除12月：{len(idx)}期 命中{100*h/len(idx):.2f}% 每期{47*h/len(idx)-4:+.2f}")
