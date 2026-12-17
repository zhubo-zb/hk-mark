import json,math
from collections import Counter,defaultdict
ao=json.load(open('ao_draws.json'));N=len(ao)
def C(x):
    if x<=0: x=-x
    return (x-1)%49+1

# A. 位置 × 特（6 个平码位置的码 × 上期特）
print("=== 位置码 × 上期特 模49，看哪个位置的乘积有信息 ===")
print(f"{'位置':<8}{'命中':>7}{'率%':>7}{'z':>7}")
for k in range(6):
    h=0
    for i in range(2,N):
        v=C(ao[i-1]['nums'][k]*ao[i-1]['sp'])
        if v==ao[i]['sp']: h+=1
    t=N-2;p=h/t
    print(f"pos{k+1:<5}{h:>7}{100*p:>7.2f}{(p-1/49)/math.sqrt((1/49)*(48/49)/t):>7.2f}")

# B. 位置码 + 特 模49
print(f"\n{'位置码+特':<10}{'命中':>7}{'率%':>7}{'z':>7}")
for k in range(6):
    h=0
    for i in range(2,N):
        v=C(ao[i-1]['nums'][k]+ao[i-1]['sp'])
        if v==ao[i]['sp']: h+=1
    t=N-2;p=h/t
    print(f"pos{k+1:<6}{h:>7}{100*p:>7.2f}{(p-1/49)/math.sqrt((1/49)*(48/49)/t):>7.2f}")

# C. 和值尾 / 跨度尾 → 下期尾
print("\n=== 六平和值尾 / 跨度 → 下期尾 ===")
for name,f in [('和值尾',lambda i:sum(ao[i-1]['nums'])%10),
               ('跨度(尾)',lambda i:(max(ao[i-1]['nums'])-min(ao[i-1]['nums']))%10),
               ('和值+特尾',lambda i:(sum(ao[i-1]['nums'])+ao[i-1]['sp'])%10)]:
    h=0
    for i in range(2,N):
        if ao[i]['sp']%10==f(i): h+=1
    t=N-2;p=h/t
    print(f"  {name}: 命中{100*p:.2f}%（随机10%）z={(p-0.1)/math.sqrt(0.1*0.9/t):+.2f}")

# D. 位置码 → 下期段/头
print("\n=== 位置码 × 特 的尾/头 → 下期同尾/同头 ===")
for k in range(6):
    ht=hh=0;t=N-2
    for i in range(2,N):
        v=C(ao[i-1]['nums'][k]*ao[i-1]['sp'])
        if v%10==ao[i]['sp']%10: ht+=1
        if v//10==ao[i]['sp']//10: hh+=1
    print(f"  pos{k+1}: 同尾{100*ht/t:>5.2f}%(随机10) 同头{100*hh/t:>5.2f}%(随机~20)")

# E. 特码与上期特的差值 → 下期码
print("\n=== 两期特差/和 模49 ===")
for name,f in [('差(t-prev)',lambda i:C(ao[i-1]['sp']-ao[i-2]['sp'])),
               ('和(t+prev)',lambda i:C(ao[i-1]['sp']+ao[i-2]['sp'])),
               ('2t-prev',lambda i:C(2*ao[i-1]['sp']-ao[i-2]['sp'])),
               ('abs差',lambda i:C(abs(ao[i-1]['sp']-ao[i-2]['sp'])) or 49)]:
    h=0
    for i in range(2,N):
        if f(i)==ao[i]['sp']: h+=1
    t=N-2;p=h/t
    print(f"  {name}: 命中{100*p:.2f}% z={(p-1/49)/math.sqrt((1/49)*(48/49)/t):+.2f}")

# F. 38池 结合位置信号：剔"位置乘积码"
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
def pmset(i):
    return {C(ao[i-1]['nums'][k]*ao[i-1]['sp']) for k in range(6)}
def pssum(i):
    return {C(ao[i-1]['nums'][k]+ao[i-1]['sp']) for k in range(6)}
print(f"\n{'方案(全样本1663期)':<40}{'均码':>7}{'命中%':>8}{'保本%':>8}{'每期':>8}{'净':>8}{'连错':>6}")
run("38池 全押", lambda i:pool38(ao[:i]), allidx)
run("38池 剔6位置乘积码", lambda i:pool38(ao[:i])-pmset(i), allidx)
run("38池 剔6位置相加码", lambda i:pool38(ao[:i])-pssum(i), allidx)
