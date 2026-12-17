import json,math,datetime,re,itertools
from collections import Counter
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
def mon(i):return int(ao[i]['date'][5:7])

SEQ_SIGS=['特十位×个位','末平十位×个位','日×上期特','最小平×特','最大平×特','两期特之和','平六和']
def sig_raw(i):
    n6=ao[i-1]['nums'][5]; t=ao[i-1]['sp']
    d={'值日肖':(dtd(ao[i]['date'])-B).days%12,
       '月肖':(datetime.date(int(ao[i]['date'][:4]),mon(i),1)-B).days%12,
       '上期特肖':zod(t,zy(ao[i-1]['date'])),
       '特十位×个位':(lambda v:12 if v==0 else (v-1)%12+1)((t//10)*(t%10)),
       '末平十位×个位':(lambda v:12 if v==0 else (v-1)%12+1)((n6//10)*(n6%10)),
       '日×上期特':(dtd(ao[i]['date']).day*t-1)%12+1,
       '最小平×特':(min(ao[i-1]['nums'])*t-1)%12+1,
       '最大平×特':(max(ao[i-1]['nums'])*t-1)%12+1,
       '两期特之和':(t+ao[i-2]['sp']-1)%12+1,
       '平六和':(sum(ao[i-1]['nums'])-1)%12+1}
    z={}
    for k,v in d.items():
        z[k]= (ZY[ln(ao[i]['date'])]-(v-1))%12 if k in SEQ_SIGS else v
    return z

def counts(i,zset=None):
    s=sig_raw(i)
    ks=zset or s.keys()
    return Counter(s[k] for k in ks)

# 全信号分层（复核）
rows=[(i,counts(i),zod(ao[i]['sp'],zy(ao[i]['date']))) for i in range(2,N)]
def layer(rows):
    cnt={}
    for i,c,w in rows:
        for z in range(12):
            k=c[z]; cnt.setdefault(k,[0,0]); cnt[k][0]+=1
            if z==w: cnt[k][1]+=1
    return cnt
print("全 10 信号：")
for k,(t,h) in sorted(layer(rows).items()):
    print(f"  被指向{k:>2}次: {h:>5}/{t:<6} = {100*h/t:>5.2f}%")

# 只用后半段信号（剔除退化严重的月肖、值日肖）
sub=[s for s in ['特十位×个位','末平十位×个位','日×上期特','最小平×特','最大平×特','两期特之和','平六和']]
rows_sub=[(i,counts(i,sub),zod(ao[i]['sp'],zy(ao[i]['date']))) for i in range(2,N)]
print("\n只用7个乘积类信号：")
c7=layer(rows_sub)
for k,(t,h) in sorted(c7.items()):
    print(f"  被指向{k:>2}次: {h:>5}/{t:<6} = {100*h/t:>5.2f}%")

# 38池 ∩ 剔冷肖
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
    print(f"{name:<38}{avg:>7.2f}{100*h/t:>8.2f}{100*avg/47:>8.2f}{net/t:>+8.2f}{net:>+8d}{mx:>6}")

allidx=list(range(800,N))
print(f"\n{'方案(全样本1663期)':<38}{'均码':>7}{'命中%':>8}{'保本%':>8}{'每期':>8}{'净':>8}{'连错':>6}")
run("38池 全押", lambda i:pool38(ao[:i]), allidx)
for thr in (2,3,4):
    run(f"38池 剔『被指≥{thr}次』的肖", lambda i,th=thr:{x for x in pool38(ao[:i]) if counts(i)[zod(x,zy(ao[i]['date']))]<th}, allidx)
for thr in (2,3):
    run(f"38池 剔『被指≥{thr}次』(仅7信号)", lambda i,th=thr:{x for x in pool38(ao[:i]) if counts(i,sub)[zod(x,zy(ao[i]['date']))]<th}, allidx)

# 2026 + 杀尾
txt=open('mat_tail2.txt',encoding='utf-8').read()
tail={int(a):(int(b),int(c)) for a,b,c in re.findall(r'第(\d+)期[\s\S]*?(\d)[\s\S]*?(\d)',txt)}
y26=[i for i in range(N) if ao[i]['date'].startswith('2026')]
def s30(i):
    pl=pool38(ao[:i]); k=tail.get(ao[i]['period'])
    return pl if k is None else {x for x in pl if x%10 not in k}
print(f"\n{'方案(2026年348期)':<38}{'均码':>7}{'命中%':>8}{'保本%':>8}{'每期':>8}{'净':>8}{'连错':>6}")
run("38∩杀尾（30码）", s30, y26)
for thr in (2,3):
    run(f"30码 剔『被指≥{thr}次』", lambda i,th=thr:{x for x in s30(i) if counts(i)[zod(x,zy(ao[i]['date']))]<th}, y26)

# 349 期实际指向
i=N-1
c=counts(i); 
print(f"\n349期（用348期数据）信号指向：")
s=sig_raw(i)
for k,v in s.items(): print(f"  {k}: {NUM[v]}")
print("  计数:", {NUM[z]:c[z] for z in range(12) if c[z]>0})
