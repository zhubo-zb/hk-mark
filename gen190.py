import json,math
ao=json.load(open('ao_draws.json'))
N=len(ao)
ZY={2020:0,2021:1,2022:2,2023:3,2024:4,2025:5,2026:6}
def zy(d): return ZY[int(d[:4])]
def zod(n,z): return (z-(n-1)%12)%12
MAPS={'马年表(6=牛)':lambda k:(7-k)%12,'通用(6=蛇)':lambda k:(k-1)%12}
def seq(sp,zero12=True):
    a,b=divmod(sp,10); v=a*b
    if v==0: return 12 if zero12 else 10
    return (v-1)%12+1

# 反向：押该肖全部码（4码）
print(f"{'映射':<16}{'期数':>6}{'命中%':>8}{'保本%':>8}{'每期':>8}{'净':>8}{'基准连错':>8}")
for name,m in MAPS.items():
    na=h=net=0; cur=0; mx=0
    for i in range(2,N):
        z=zy(ao[i-1]['date']); k=m(seq(ao[i-1]['sp']))
        s={x for x in range(1,50) if zod(x,z)==k}
        na+=len(s)
        if ao[i]['sp'] in s: h+=1; net+=47-len(s); cur=0
        else: net-=len(s); cur+=1; mx=max(mx,cur)
    t=N-2
    print(f"{name:<16}{t:>6}{100*h/t:>8.2f}{100*na/t/47:>8.2f}{net/t:>+8.2f}{net:>+8d}{mx:>8}")
    # 分段
    seg=[]
    for s0 in range(0,t,t//5):
        s1=min(s0+t//5,t); hh=netn=0; nn=0
        for i in range(2+s0,2+s1):
            z=zy(ao[i-1]['date']); k=m(seq(ao[i-1]['sp']))
            st={x for x in range(1,50) if zod(x,z)==k}; nn+=len(st)
            if ao[i]['sp'] in st: hh+=1; netn+=47-len(st)
            else: netn-=len(st)
        seg.append(netn/ max(1,(s1-s0)))
    print("   分段:",' '.join(f'{v:+.2f}' for v in seg))

# 杀肖 单独（不加38池）：直接剔该肖，剩45码
print(f"\n{'杀该肖→剩45码（全样本）':<20}{'命中%':>8}{'保本%':>8}{'每期':>8}{'净':>8}")
for name,m in MAPS.items():
    h=0;net=0
    for i in range(2,N):
        z=zy(ao[i-1]['date']); k=m(seq(ao[i-1]['sp']))
        s={x for x in range(1,50) if zod(x,z)!=k}
        if ao[i]['sp'] in s: h+=1;net+=47-45
        else: net-=45
    t=N-2
    print(f"{name:<20}{100*h/t:>8.2f}{100*45/47:>8.2f}{net/t:>+8.2f}{net:>+8d}")

# 349 两版
def pool38(hist):
    c={}
    for x in hist: c[x['sp']]=c.get(x['sp'],0)+1
    return set(sorted(range(1,50), key=lambda n:(-c.get(n,0),n))[:38])
pl=pool38(ao)
s30={x for x in pl if x%10 not in (3,9)}
for name,m in MAPS.items():
    z=m(seq(ao[N-1]['sp']))
    s={x for x in s30 if zod(x,6)!=z}
    nm='鼠牛虎兔龙蛇马羊猴鸡狗猪'[z]
    print(f"\n杀{nm} → {len(s)}码:\n"+' '.join(f'{x:02d}' for x in sorted(s)))
