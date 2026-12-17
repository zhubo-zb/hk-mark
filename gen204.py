import json,math,datetime,re
from collections import Counter,defaultdict
ao=json.load(open('ao_draws.json'));N=len(ao)
ZY={2020:0,2021:1,2022:2,2023:3,2024:4,2025:5,2026:6}
CNY={2020:'2020-01-25',2021:'2021-02-12',2022:'2022-02-01',2023:'2023-01-22',2024:'2024-02-10',2025:'2025-01-29','2026':'2026-02-17'}
NUM='鼠牛虎兔龙蛇马羊猴鸡狗猪'
B=datetime.date(1900,1,31)
def dtd(s):return datetime.date(int(s[:4]),int(s[5:7]),int(s[8:10]))
def ln(d):
    y=int(d[:4]);return y-1 if d<CNY[y] else y
def zy(d):return ZY[ln(d)]
def zod(n,z):return (z-(n-1)%12)%12
def C(x):
    if x<=0: x=-x
    return (x-1)%49+1

# 码级信号：每个给出 1 个具体号码
def codesig(i):
    p=ao[i-1]; q=ao[i-2]; nums=p['nums']; t=p['sp']
    d=dtd(ao[i]['date'])
    s={
     '上期特码':t,
     '上期特×2':C(t*2),
     '特十位×个位':C((t//10)*(t%10)) if (t//10)*(t%10)>0 else 49,
     '末位平码':nums[5],
     '末平十位×个位':C((nums[5]//10)*(nums[5]%10)) if (nums[5]//10)*(nums[5]%10)>0 else 49,
     '最小平×特':C(min(nums)*t),
     '最大平×特':C(max(nums)*t),
     '日×特':C(d.day*t),
     '月×日×特':C(d.month*d.day*t),
     '六平和':C(sum(nums)),
     '两期特和':C(t+q['sp']),
     '特+六平和':C(t+sum(nums)),
     '本月第几期×特':C((sum(1 for x in ao[:i] if x['date'][:7]==ao[i]['date'][:7]))*t),
    }
    return s

rows=[]
for i in range(2,N):
    s=codesig(i); c=Counter(s.values())
    rows.append((i,c,ao[i]['sp']))

cnt=defaultdict(lambda:[0,0])
for i,c,sp in rows:
    for x in range(1,50):
        k=c[x]; cnt[k][0]+=1
        if x==sp: cnt[k][1]+=1
print(f"{'被指向次数':>10}{'码-期':>9}{'开出':>7}{'开出率%':>8}")
for k in sorted(cnt):
    t,h=cnt[k]
    print(f"{k:>10}{t:>9}{h:>7}{100*h/t:>8.2f}")
print(f"（随机 2.04%；13 个信号，平均每码被指 {sum(sum(c.values()) for i,c,sp in rows)/len(rows)/49:.2f} 次）")

# 38池 剔"被指≥k次"的码
def pool38(hist):
    c={}
    for x in hist: c[x['sp']]=c.get(x['sp'],0)+1
    return set(sorted(range(1,50), key=lambda n:(-c.get(n,0),n))[:38])
def run(name,sel,idxs):
    na=h=net=0;cur=mx=0
    for i in idxs:
        s=sel(i);n=len(s);na+=n
        if ao[i]['sp'] in s: h+=1;net+=47-n;cur=0
        else: net-=n;cur+=1;mx=max(mx,cur)
    t=len(idxs);avg=na/t
    print(f"{name:<40}{avg:>7.2f}{100*h/t:>8.2f}{100*avg/47:>8.2f}{net/t:>+8.2f}{net:>+8d}{mx:>6}")
allidx=list(range(800,N))
CS={i:Counter(codesig(i).values()) for i in allidx}
print(f"\n{'方案(全样本1663期)':<40}{'均码':>7}{'命中%':>8}{'保本%':>8}{'每期':>8}{'净':>8}{'连错':>6}")
run("38池 全押", lambda i:pool38(ao[:i]), allidx)
for k in (2,3):
    run(f"38池 剔『码被指≥{k}次』", lambda i,k=k:{x for x in pool38(ao[:i]) if CS[i][x]<k}, allidx)
run("38池 只留『码被指≥1次』", lambda i:{x for x in pool38(ao[:i]) if CS[i][x]>=1}, allidx)

txt=open('mat_tail2.txt',encoding='utf-8').read()
tail={int(a):(int(b),int(c)) for a,b,c in re.findall(r'第(\d+)期[\s\S]*?(\d)[\s\S]*?(\d)',txt)}
y26=[i for i in range(N) if ao[i]['date'].startswith('2026')]
def s30(i):
    pl=pool38(ao[:i]); k=tail.get(ao[i]['period'])
    return pl if k is None else {x for x in pl if x%10 not in k}
CS2={i:Counter(codesig(i).values()) for i in y26}
print(f"\n{'方案(2026年348期)':<40}{'均码':>7}{'命中%':>8}{'保本%':>8}{'每期':>8}{'净':>8}{'连错':>6}")
run("38∩杀尾（30码）", s30, y26)
for k in (2,3):
    run(f"30码 剔『码被指≥{k}次』", lambda i,k=k:{x for x in s30(i) if CS2[i][x]<k}, y26)
