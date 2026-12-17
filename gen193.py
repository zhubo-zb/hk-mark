import json,re,math,datetime
ao=json.load(open('ao_draws.json'))
N=len(ao)
ZY={2020:0,2021:1,2022:2,2023:3,2024:4,2025:5,2026:6}
def zy(d): return ZY[int(d[:4])]
def zod(n,z): return (z-(n-1)%12)%12
M=lambda k:(7-k)%12
def dt(d): return datetime.date(int(d[:4]),int(d[5:7]),int(d[8:10]))
def seq(v): return (v-1)%12+1
def md(i): return dt(ao[i]['date']).month*dt(ao[i]['date']).day*ao[i-1]['sp']

y26=[i for i in range(N) if ao[i]['date'].startswith('2026')]
h=0
for i in y26:
    z=zy(ao[i-1]['date']); k=M(seq(md(i)))
    if zod(ao[i]['sp'],z)==k: h+=1
print(f"2026年月日×特(M马年表)：杀对 {len(y26)-h}/{len(y26)} = {100*(len(y26)-h)/len(y26):.2f}%（全样本 91.79%）")

# 349
sp=ao[N-1]['sp']; d=datetime.date(2026,12,15)
NUM='鼠牛虎兔龙蛇马羊猴鸡狗猪'
for name,v in [('日×特',15*sp),('月日×特',12*15*sp),('日期串×特',20261215*sp)]:
    k=seq(v); z=M(k)
    codes=[x for x in range(1,50) if zod(x,6)==z]
    print(f"{name}: {v} → 序号{k} → 马年表杀【{NUM[z]}】{codes}")

# 30码 + 杀 猪/羊
def pool38(hist):
    c={}
    for x in hist: c[x['sp']]=c.get(x['sp'],0)+1
    return set(sorted(range(1,50), key=lambda n:(-c.get(n,0),n))[:38])
pl=pool38(ao); s30={x for x in pl if x%10 not in (3,9)}
print("\n30码:",' '.join(f'{x:02d}' for x in sorted(s30)))
for nm in ['猪','羊']:
    z=NUM.index(nm); s=sorted(x for x in s30 if zod(x,6)!=z)
    print(f"杀{nm} → {len(s)}码: "+' '.join(f'{x:02d}' for x in s))
