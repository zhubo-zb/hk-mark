import json,math,re,datetime
ao=json.load(open('ao_draws.json'));N=len(ao)
ZY={2020:0,2021:1,2022:2,2023:3,2024:4,2025:5,2026:6}
NUM='鼠牛虎兔龙蛇马羊猴鸡狗猪'
def zy(d):return ZY[int(d[:4])]
def zod(n,z):return (z-(n-1)%12)%12
# 序号k(1-12) → 当年生肖索引：k=1 对应当年生肖
def sx(k,y): return (ZY[y]-(k-1))%12

# 1. 全样本：每月杀"月数序号对应肖"
def sel(i):
    m=int(ao[i]['date'][5:7]); y=int(ao[i]['date'][:4])
    z=sx(m,y)
    return {x for x in range(1,50) if zod(x,z)!=z}, NUM[z], z
h=t=net=0
for i in range(2,N):
    s,_,_=sel(i); t+=1
    if ao[i]['sp'] in s: h+=1; net+=47-45
    else: net-=45
p=h/t; base=45/49
print(f"全样本 {t}期：杀对 {t-h}/{t} = {100*(t-h)/t:.2f}%  （随机 {100*base:.2f}%，z={(p-base)/math.sqrt(base*(1-base)/t):+.2f}）")
print(f"  押满45码每期 {net/t:+.2f}")

print(f"\n{'年':<6}{'期数':>5}{'杀对%':>8}{'z':>7}")
for y in range(2020,2027):
    idx=[i for i in range(2,N) if ao[i]['date'].startswith(str(y))]
    if not idx: continue
    hh=0
    for i in idx:
        s,_,_=sel(i)
        if ao[i]['sp'] not in s: hh+=1
    print(f"{y:<6}{len(idx):>5}{100*hh/len(idx):>8.2f}{(hh/len(idx)-base)/math.sqrt(base*(1-base)/len(idx)):>7.2f}")

print(f"\n{'月':<5}{'杀肖(2026表)':<8}{'期数':>5}{'杀对%':>8}{'随机':>7}{'差':>7}")
for m in range(1,13):
    idx=[i for i in range(2,N) if int(ao[i]['date'][5:7])==m]
    if not idx: continue
    hh=sum(1 for i in idx if ao[i]['sp'] not in sel(i)[0])
    print(f"{m:<5}{NUM[sx(m,2026)]:<8}{len(idx):>5}{100*hh/len(idx):>8.2f}{100*base:>7.2f}{100*hh/len(idx)-100*base:>+7.2f}")

# 2. 叠加 30 码（2026）
def pool38(hist):
    c={}
    for x in hist: c[x['sp']]=c.get(x['sp'],0)+1
    return set(sorted(range(1,50), key=lambda n:(-c.get(n,0),n))[:38])
txt=open('mat_tail2.txt',encoding='utf-8').read()
tail={int(a):(int(b),int(c)) for a,b,c in re.findall(r'第(\d+)期[\s\S]*?(\d)[\s\S]*?(\d)',txt)}
y26=[i for i in range(N) if ao[i]['date'].startswith('2026')]
def run(name,fn,idxs):
    na=h=net=0
    for i in idxs:
        s=fn(i);n=len(s);na+=n
        if ao[i]['sp'] in s: h+=1;net+=47-n
        else: net-=n
    t=len(idxs);avg=na/t
    print(f"{name:<32}{avg:>7.2f}{100*h/t:>8.2f}{100*avg/47:>8.2f}{net/t:>+8.2f}{net:>+8d}")
def s30(i):
    pl=pool38(ao[:i]); k=tail.get(ao[i]['period'])
    return pl if k is None else {x for x in pl if x%10 not in k}
print(f"\n{'方案(2026年348期)':<32}{'均码':>7}{'命中%':>8}{'保本%':>8}{'每期':>8}{'净':>8}")
run("38∩杀尾（30码）", s30, y26)
run("30码 ⋂ 非月肖", lambda i: s30(i)-(s30(i)&sel(i)[0]^s30(i)), y26)
run("30码 剔月肖", lambda i: {x for x in s30(i) if x in sel(i)[0]}, y26)

# 3. 只按月肖打（4码）反向
h2=0
for i in range(2,N):
    m=int(ao[i]['date'][5:7]);y=int(ao[i]['date'][:4]);z=sx(m,y)
    if zod(ao[i]['sp'],z)==z: h2+=1
t2=N-2
print(f"\n反向押月肖(4码)：命中 {100*h2/t2:.2f}%，保本 {100*4/47:.2f}%，每期 {47*h2/t2-4:+.2f}")
# 349
m=12; print(f"\n349期 12月 → 杀羊 {[x for x in range(1,50) if zod(x,6)==sx(12,2026)]}")
