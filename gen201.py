import json,math,datetime
ao=json.load(open('ao_draws.json'));N=len(ao)
ZY={2020:0,2021:1,2022:2,2023:3,2024:4,2025:5,2026:6}
CNY={2020:'2020-01-25',2021:'2021-02-12',2022:'2022-02-01',2023:'2023-01-22',2024:'2024-02-10',2025:'2025-01-29',2026:'2026-02-17'}
NUM='鼠牛虎兔龙蛇马羊猴鸡狗猪'
def ln_year(d):
    y=int(d[:4]);return y-1 if d<CNY[y] else y
def zy(d):return ZY[ln_year(d)]
def zod(n,z):return (z-(n-1)%12)%12
BASE=datetime.date(1900,1,31)   # 甲子日 = 子(鼠)
def dtd(s):return datetime.date(int(s[:4]),int(s[5:7]),int(s[8:10]))
def dayzhi(s,off=0):return NUM[((dtd(s)-BASE).days+off)%12]

# 1. 值日肖 vs 开奖肖：同肖率
print("=== 值日肖（甲子基准） vs 开奖特肖 同肖率（随机 8.16%）===")
for off in range(12):
    h=0
    for i in range(N):
        if NUM[zod(ao[i]['sp'],zy(ao[i]['date']))]==dayzhi(ao[i]['date'],off): h+=1
    p=h/N
    print(f"  offset{off:>2} ({NUM[off]}起): {100*p:>5.2f}%  每期押4码 {47*p-4:>+5.2f}")

# 2. 杀值日肖 / 押值日肖
print("\n=== 押/杀 值日肖（offset=0）===")
na=h=netP=netK=0;cur=mx=0
for i in range(N):
    z=NUM.index(dayzhi(ao[i]['date'],0))
    zzv=zy(ao[i]['date'])
    grp=[x for x in range(1,50) if zod(x,zzv)==z]
    n=len(grp);na+=n
    if ao[i]['sp'] in grp: h+=1;netP+=47-n;cur=0
    else: netP-=n;cur+=1;mx=max(mx,cur)
    if ao[i]['sp'] not in grp: netK+=47-(49-n)
    else: netK-=(49-n)
print(f"  押: 均{na/N:.2f}码 命中{100*h/N:.2f}% 每期{netP/N:+.2f} 连错{mx}")
print(f"  杀: 杀对{100*(1-h/N):.2f}% 每期{netK/N:+.2f}  保本{100*(49-na/N)/47:.2f}%")

# 3. 组合：值日肖 × 特肖（上期特码的肖）
print("\n=== 组合检验：值日肖与上期特肖的关系 ===")
for off in range(12):
    h=t=0;h2=t2=0
    for i in range(2,N):
        dz=NUM.index(dayzhi(ao[i]['date'],off))
        pz=zod(ao[i-1]['sp'],zy(ao[i-1]['date']))  # 上期特肖
        cur=zod(ao[i]['sp'],zy(ao[i]['date']))      # 本期特肖
        if dz==pz:  # 值日肖=上期特肖 的期
            t2+=1
            if cur==dz: h2+=1
print("  （跳过，改测：值日肖=上期特肖时，本期再出同肖的比例）")
for off in range(12):
    t2=h2=0
    for i in range(2,N):
        dz=NUM.index(dayzhi(ao[i]['date'],off))
        pz=zod(ao[i-1]['sp'],zy(ao[i-1]['date']))
        cur=zod(ao[i]['sp'],zy(ao[i]['date']))
        if dz==pz:
            t2+=1
            if cur==dz: h2+=1
    if t2>50:
        print(f"  offset{off:>2}: {h2}/{t2} = {100*h2/t2:.2f}% (基线 8.16%)")

# 4. 每月直肖：当月1日的值日肖
print("\n=== 每月直肖（当月1日值日肖）→ 押/杀 ===")
def month_zhi(y,m,off=0):
    return dayzhi(f"{y}-{m:02d}-01",off)
for off in range(12):
    h=0;net=0;cur=mx=0
    for i in range(N):
        y=int(ao[i]['date'][:4]);m=int(ao[i]['date'][5:7])
        z=NUM.index(month_zhi(y,m,off));zzv=zy(ao[i]['date'])
        grp=[x for x in range(1,50) if zod(x,zzv)==z]
        if ao[i]['sp'] in grp: h+=1;net+=47-len(grp);cur=0
        else: net-=len(grp);cur+=1;mx=max(mx,cur)
    if off in (0,):
        print(f"  offset0 押命中{100*h/N:.2f}% 每期{net/N:+.2f} 连错{mx}")
print("  全offset扫描：")
for off in range(12):
    h=0;net=0
    for i in range(N):
        y=int(ao[i]['date'][:4]);m=int(ao[i]['date'][5:7])
        z=NUM.index(month_zhi(y,m,off));zzv=zy(ao[i]['date'])
        grp=[x for x in range(1,50) if zod(x,zzv)==z]
        if ao[i]['sp'] in grp: net+=47-len(grp)
        else: net-=len(grp)
    print(f"    off{off:>2} {net/N:>+6.2f}/期",end='')
print()
