import json,math,datetime
ao=json.load(open('ao_draws.json'))
N=len(ao)
ZY={2020:0,2021:1,2022:2,2023:3,2024:4,2025:5,2026:6}
def zy(d): return ZY[int(d[:4])]
def zod(n,z): return (z-(n-1)%12)%12
M=lambda k:(7-k)%12
def dt(d): return datetime.date(int(d[:4]),int(d[5:7]),int(d[8:10]))
def seq(v): return (v-1)%12+1
NUM='鼠牛虎兔龙蛇马羊猴鸡狗猪'

# 逐年
print(f"{'年':<6}{'期数':>6}{'杀对':>6}{'杀对%':>8}{'随机%':>8}{'z':>7}")
for y in range(2020,2027):
    idx=[i for i in range(2,N) if ao[i]['date'].startswith(str(y))]
    if not idx: continue
    h=0
    for i in idx:
        k=M(seq(dt(ao[i]['date']).month*dt(ao[i]['date']).day*ao[i-1]['sp']))
        z=zy(ao[i-1]['date'])
        if zod(ao[i]['sp'],z)==k: h+=1
    t=len(idx); base=45/49
    print(f"{y:<6}{t:>6}{t-h:>6}{100*(t-h)/t:>8.2f}{100*base:>8.2f}{(h/t-base)/math.sqrt(base*(1-base)/t):>7.2f}")

# 2026 逐月
print("\n2026 逐月：")
for m0 in range(1,13):
    idx=[i for i in range(N) if ao[i]['date'].startswith('2026-') and int(ao[i]['date'][5:7])==m0]
    if not idx: continue
    h=0
    for i in idx:
        k=M(seq(m0*dt(ao[i]['date']).day*ao[i-1]['sp']))
        z=zy(ao[i-1]['date'])
        if zod(ao[i]['sp'],z)==k: h+=1
    print(f"  {m0:>2}月 {len(idx):>3}期 杀对{len(idx)-h:>3} = {100*(len(idx)-h)/len(idx):>6.2f}%")

# 2026 分5段
idx=[i for i in range(N) if ao[i]['date'].startswith('2026')]
print("\n2026 五段：")
seg=len(idx)//5
for s in range(5):
    part=idx[s*seg:(s+1)*seg] if s<4 else idx[4*seg:]
    h=0
    for i in part:
        k=M(seq(dt(ao[i]['date']).month*dt(ao[i]['date']).day*ao[i-1]['sp']))
        z=zy(ao[i-1]['date'])
        if zod(ao[i]['sp'],z)==k: h+=1
    print(f"  第{s+1}段 {len(part)}期 杀对{len(part)-h:>3} = {100*(len(part)-h)/len(part):>6.2f}%")

# 被杀肖的分布（2026）
from collections import Counter
c=Counter()
for i in idx:
    c[NUM[M(seq(dt(ao[i]['date']).month*dt(ao[i]['date']).day*ao[i-1]['sp']))]]+=1
print("\n2026 被杀肖频次：",dict(c.most_common()))
c2=Counter(NUM[zod(ao[i]['sp'],zy(ao[i]['date']))] for i in idx)
print("2026 实际开奖肖分布：",dict(c2.most_common()))
# 期望：每肖 348/12=29
bad=[(k,v) for k,v in c.items() if v>40]
print("被杀超过40次的肖：",bad)

# 手工核对最近8期
print("\n最近8期逐条：")
for i in range(N-8,N):
    d=dt(ao[i]['date']); sp0=ao[i-1]['sp']
    v=d.month*d.day*sp0; k=M(seq(v))
    z=zy(ao[i-1]['date'])
    ok = zod(ao[i]['sp'],z)!=k
    print(f"  第{ao[i]['period']}期 {ao[i]['date']} 上期特{sp0:>2} → {d.month}×{d.day}×{sp0}={v} →序号{seq(v)} 杀{NUM[k]}  本期特{ao[i]['sp']:>2}({NUM[zod(ao[i]['sp'],z)]}) {'杀对' if ok else '杀错✗'}")
