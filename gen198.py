import json,math,datetime
ao=json.load(open('ao_draws.json'));N=len(ao)
ZY={2020:0,2021:1,2022:2,2023:3,2024:4,2025:5,2026:6}
CNY={2020:'2020-01-25',2021:'2021-02-12',2022:'2022-02-01',2023:'2023-01-22',2024:'2024-02-10',2025:'2025-01-29',2026:'2026-02-17'}
NUM='鼠牛虎兔龙蛇马羊猴鸡狗猪'
def ln_year(d):
    y=int(d[:4]);return y-1 if d<CNY[y] else y
def zy(d):return ZY[ln_year(d)]
def zod(n,z):return (z-(n-1)%12)%12
def mon(i):return int(ao[i]['date'][5:7])
def yr(i):return int(ao[i]['date'][:4])

# B：固定"月→号码群"（2026马年表，跨年不变）
FIX={m:[x for x in range(1,50) if (x-m)%12==0] for m in range(1,13)}
print("固定对应（2026马年表，跨年不变）：")
for m in range(1,13):
    print(f"  {m}月 → {[f'{x:02d}' for x in FIX[m]]}")

def runB():
    print(f"\n=== B：每月固定押/杀这组码（跨年不变）===")
    print(f"{'年':<8}{'期数':>5}{'押命中%':>9}{'押每期':>8}{'杀对%':>8}{'杀每期':>8}{'最长连错':>7}")
    allidx=list(range(2,N))
    for y in [None]+list(range(2020,2027)):
        idx=[i for i in allidx if (y is None or yr(i)==y)]
        if not idx: continue
        h=0;cur=mx=0;netP=netK=0;nk=0
        for i in idx:
            grp=FIX[mon(i)]; n=len(grp); nk+=n
            if ao[i]['sp'] in grp: h+=1;netP+=47-n;cur=0
            else: netP-=n;cur+=1;mx=max(mx,cur)
            # 杀：剩 49-n 码
            if ao[i]['sp'] not in grp: netK+=47-(49-n)
            else: netK-=(49-n)
        t=len(idx);lbl='全样本' if y is None else str(y)
        print(f"{lbl:<8}{t:>5}{100*h/t:>9.2f}{netP/t:>+8.2f}{100*(1-h/t):>8.2f}{netK/t:>+8.2f}{mx:>7}")
    # 五段
    seg=len(allidx)//5
    v=[]
    for s in range(5):
        part=allidx[s*seg:(s+1)*seg] if s<4 else allidx[4*seg:]
        h=net=0
        for i in part:
            grp=FIX[mon(i)];n=len(grp)
            if ao[i]['sp'] in grp: h+=1;net+=47-n
            else: net-=n
        v.append(net/len(part))
    print("  押方向五段:",' '.join(f'{a:+.2f}' for a in v))

runB()

# A：每年换表 —— 展示每年每月实际押的肖
print("\n=== A：每年按当年表（1月押1号码当年的肖）===")
print("每年 1 月、7 月、12 月实际押的肖：")
for y in range(2020,2027):
    idx=[i for i in range(N) if yr(i)==y]
    if not idx: continue
    zs={}
    for i in idx:
        lz=ln_year(ao[i]['date'])
        zs.setdefault((zy(ao[i]['date'])),None)
    s1={NUM[(ZY[ln_year(ao[i]['date'])] - 0)%12] for i in idx if mon(i)==1}
    s7={NUM[(ZY[ln_year(ao[i]['date'])] - 6)%12] for i in idx if mon(i)==7}
    s12={NUM[(ZY[ln_year(ao[i]['date'])] - 11)%12] for i in idx if mon(i)==12}
    print(f"  {y}: 1月{s1} 7月{s7} 12月{s12}")
