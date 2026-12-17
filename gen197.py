import json,math,datetime
ao=json.load(open('ao_draws.json'));N=len(ao)
ZY={2020:0,2021:1,2022:2,2023:3,2024:4,2025:5,2026:6}
CNY={2020:'2020-01-25',2021:'2021-02-12',2022:'2022-02-01',2023:'2023-01-22',
     2024:'2024-02-10',2025:'2025-01-29',2026:'2026-02-17'}
NUM='鼠牛虎兔龙蛇马羊猴鸡狗猪'
def ln_year(d):   # 农历年
    y=int(d[:4])
    return y-1 if d<CNY[y] else y
def zy(d): return ZY[ln_year(d)]
def zod(n,z): return (z-(n-1)%12)%12
def sx(k,y): return (ZY[y]-(k-1))%12   # 序号k → 生肖（按农历年y的表）
def mon(i): return int(ao[i]['date'][5:7])
def yr(i): return int(ao[i]['date'][:4])

def run_rule(tag):
    print(f"\n=== {tag}：押『月数序号对应肖』4码 ===")
    print(f"{'年':<8}{'期数':>5}{'命中%':>8}{'保本':>7}{'每期':>8}{'净':>7}{'最长连错':>7}")
    allidx=list(range(2,N))
    for y in [None]+list(range(2020,2027)):
        idx=[i for i in allidx if (y is None or yr(i)==y)]
        if not idx: continue
        h=cur=mx=net=0
        for i in idx:
            z=sx(mon(i),ln_year(ao[i]['date']))
            if zod(ao[i]['sp'],zy(ao[i]['date']))==z: h+=1;net+=43;cur=0
            else: net-=4;cur+=1;mx=max(mx,cur)
        t=len(idx);lbl='全样本' if y is None else str(y)
        print(f"{lbl:<8}{t:>5}{100*h/t:>8.2f}{8.51:>7.2f}{net/t:>+8.2f}{net:>+7d}{mx:>7}")
    # 五段
    seg=len(allidx)//5;segv=[]
    for s in range(5):
        part=allidx[s*seg:(s+1)*seg] if s<4 else allidx[4*seg:]
        h=net=0
        for i in part:
            z=sx(mon(i),ln_year(ao[i]['date']))
            if zod(ao[i]['sp'],zy(ao[i]['date']))==z: h+=1;net+=43
            else: net-=4
        segv.append(net/len(part))
    print("  分段:",' '.join(f'{v:+.2f}' for v in segv))
    # 逐月
    print(f"  逐月：",end='')
    for m in range(1,13):
        idx=[i for i in allidx if mon(i)==m]
        hh=sum(1 for i in idx if zod(ao[i]['sp'],zy(ao[i]['date']))==sx(m,ln_year(ao[i]['date'])))
        print(f"{m}月{100*hh/len(idx):.1f}%  ",end='')
    print()
    # 只有 m=1（当年生肖在1月）
    return

run_rule("修正春节后")

# 对比：旧版（不看春节）
print("\n=== 对照：不修正春节（直接按公历年）===")
def zy_old(d): return ZY[int(d[:4])]
h=0
for i in range(2,N):
    z=sx(mon(i),int(ao[i]['date'][:4]))
    if zod(ao[i]['sp'],zy_old(ao[i]['date']))==z: h+=1
print(f"  命中 {100*h/(N-2):.2f}%  每期 {47*h/(N-2)-4:+.2f}")

# 2026 年 1-12 月实际押的肖（修正后）
print("\n2026 各月押的肖（按农历年修正）：")
for m in range(1,13):
    idx=[i for i in range(N) if ao[i]['date'].startswith('2026-') and mon(i)==m]
    if not idx: continue
    zs=set(NUM[sx(m,ln_year(ao[i]['date']))] for i in idx)
    print(f"  {m}月: {zs}")
