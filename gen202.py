import json,math,datetime
from collections import Counter,defaultdict
ao=json.load(open('ao_draws.json'));N=len(ao)
ZY={2020:0,2021:1,2022:2,2023:3,2024:4,2025:5,2026:6}
CNY={2020:'2020-01-25',2021:'2021-02-12',2022:'2022-02-01',2023:'2023-01-22',2024:'2024-02-10',2025:'2025-01-29',2026:'2026-02-17'}
NUM='鼠牛虎兔龙蛇马羊猴鸡狗猪'
def ln(d):
    y=int(d[:4]);return y-1 if d<CNY[y] else y
def zy(d):return ZY[ln(d)]
def zod(n,z):return (z-(n-1)%12)%12
B=datetime.date(1900,1,31)
def dtd(s):return datetime.date(int(s[:4]),int(s[5:7]),int(s[8:10]))

SIGS={}
def sig(name):
    def deco(f): SIGS[name]=f; return f
    return deco
@sig('值日肖')
def _(i): return (dtd(ao[i]['date'])-B).days%12
@sig('月肖')
def _(i): return (datetime.date(int(ao[i]['date'][:4]),int(ao[i]['date'][5:7]),1)-B).days%12
@sig('上期特肖')
def _(i): return zod(ao[i-1]['sp'],zy(ao[i-1]['date']))
@sig('特十位×个位')
def _(i):
    a,b=divmod(ao[i-1]['sp'],10);v=a*b
    return 12 if v==0 else (v-1)%12+1
@sig('末平十位×个位')
def _(i):
    v=(ao[i-1]['nums'][5]//10)*(ao[i-1]['nums'][5]%10)
    return 12 if v==0 else (v-1)%12+1
@sig('日×上期特')
def _(i):
    v=dtd(ao[i]['date']).day*ao[i-1]['sp']
    return (v-1)%12+1
@sig('最小平×特')
def _(i):
    v=min(ao[i-1]['nums'])*ao[i-1]['sp']
    return (v-1)%12+1
@sig('最大平×特')
def _(i):
    v=max(ao[i-1]['nums'])*ao[i-1]['sp']
    return (v-1)%12+1
@sig('两期特之和')
def _(i):
    v=ao[i-1]['sp']+ao[i-2]['sp']
    return (v-1)%12+1
@sig('平六和')
def _(i):
    v=sum(ao[i-1]['nums'])
    return (v-1)%12+1

# 注意：各信号的"12 序号"或"生肖索引"混用了，统一转成生肖索引
# 值日/月肖已经是生肖索引；其余是 1-12 序号，需转成当年生肖索引
SEQ={'特十位×个位','末平十位×个位','日×上期特','最小平×特','最大平×特','两期特之和','平六和'}
def sigz(i):
    d={}
    for k,f in SIGS.items():
        v=f(i)
        if k in SEQ:
            v=(ZY[ln(ao[i]['date'])]-(v-1))%12
        d[k]=v
    return d

# 分层：开奖肖的"被指向计数" vs 随机
rows=[]
for i in range(2,N):
    d=sigz(i)
    c=Counter(d.values())
    c_win=c[zod(ao[i]['sp'],zy(ao[i]['date']))]
    others=[c[z] for z in range(12) if z!=zod(ao[i]['sp'],zy(ao[i]['date']))]
    rows.append((c_win,sum(others)/11,ao[i]['sp'],i,c))
print(f"期数 {len(rows)}")
print(f"开奖肖平均被指向 {sum(r[0] for r in rows)/len(rows):.3f} 次")
print(f"其他肖平均被指向 {sum(r[1] for r in rows)/len(rows):.3f} 次")

# 每个"被指向k次"的肖，开出率
print(f"\n{'被指向次数':>10}{'肖次出现':>8}{'开出次数':>8}{'开出率%':>8}")
cnt=defaultdict(lambda:[0,0])
for c_win,_,sp,i,c in rows:
    for z in range(12):
        k=c[z]; cnt[k][0]+=1
        if z==zod(sp,zy(ao[i]['date'])): cnt[k][1]+=1
for k in sorted(cnt):
    t,h=cnt[k]
    print(f"{k:>10}{t:>8}{h:>8}{100*h/t:>8.2f}")

# 押"被指向最多"的肖 / 杀它
print(f"\n{'策略':<22}{'命中%':>8}{'保本%':>8}{'每期':>8}{'净':>8}{'连错':>6}")
def bymax(pick_max=True):
    na=h=net=0;cur=mx=0
    for c_win,_,sp,i,c in rows:
        mxv=max(c.values());best=[z for z in c if c[z]==mxv]
        grp=[x for x in range(1,50) if zod(x,zy(ao[i]['date'])) in best]
        n=len(grp);na+=n
        if sp in grp: h+=1;net+=47-n;cur=0
        else: net-=n;cur+=1;mx=max(mx,cur)
    return na,h,net,mx,len(rows)
na,h,net,mx,t=bymax()
print(f"{'押被指向最多的肖':<22}{100*h/t:>8.2f}{100*na/t/47:>8.2f}{net/t:>+8.2f}{net:>+8d}{mx:>6}")
na,h,net,mx,t=bymax()
print(f"{'杀被指向最多的肖':<22}{100*(1-h/t):>8.2f}{100*(49-na/t)/47:>8.2f}{-(net+na*2-49*h)/t:>+8.2f}{-(net+na*2-49*h):>+8d}{mx:>6}")
