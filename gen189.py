import json,math
ao=json.load(open('ao_draws.json'))
N=len(ao)
ZY={2020:0,2021:1,2022:2,2023:3,2024:4,2025:5,2026:6}
def zy(d): return ZY[int(d[:4])]
def zod(n,z): return (z-(n-1)%12)%12
MAPS={'马年表':lambda k:(7-k)%12,'通用':lambda k:(k-1)%12,'逆通用':lambda k:(9-k)%12}
def seq(sp):
    a,b=divmod(sp,10); v=a*b
    return 12 if v==0 else (v-1)%12+1
def pool38(hist):
    c={}
    for x in hist: c[x['sp']]=c.get(x['sp'],0)+1
    return set(sorted(range(1,50), key=lambda n:(-c.get(n,0),n))[:38])

# 关键检验：38池内 被杀肖的码 vs 其他码，真实命中率
for name,m in MAPS.items():
    inp=inh=outp=outh=0
    for i in range(800,N):
        pl=pool38(ao[:i]); z=zy(ao[i-1]['date'])
        k=m(seq(ao[i-1]['sp'])); sp=ao[i]['sp']
        for x in pl:
            if zod(x,z)==k:
                inp+=1
                if x==sp: inh+=1
            else:
                outp+=1
                if x==sp: outh+=1
    p1=inh/inp; p2=outh/outp
    p=(inh+outh)/(inp+outp)
    zz=(p1-p2)/math.sqrt(p*(1-p)*(1/inp+1/outp))
    print(f"{name}：池内杀肖码 {inp}次/中{inh} = {100*p1:.2f}%/码 | 其他 {outp}次/中{outh} = {100*p2:.2f}%/码 | z={zz:.2f}")

# 全样本 38池 ∩ 杀1肖
print(f"\n{'方案（全样本1663期）':<30}{'均码':>7}{'命中%':>8}{'保本%':>8}{'每期':>8}{'净':>8}")
def run(name,sel,idxs):
    na=0;h=0;net=0
    for i in idxs:
        s=sel(i);n=len(s);na+=n
        if ao[i]['sp'] in s: h+=1;net+=47-n
        else: net-=n
    t=len(idxs);avg=na/t
    print(f"{name:<30}{avg:>7.2f}{100*h/t:>8.2f}{100*avg/47:>8.2f}{net/t:>+8.2f}{net:>+8d}")
allt=list(range(800,N))
run("38池 全押", lambda i:pool38(ao[:i]), allt)
for name,m in MAPS.items():
    def f(i,m=m):
        pl=pool38(ao[:i]); z=zy(ao[i-1]['date']); k=m(seq(ao[i-1]['sp']))
        return {x for x in pl if zod(x,z)!=k}
    run("38池 杀1肖["+name+"]", f, allt)

# 349期 两种映射
sp=ao[N-1]['sp']; zy26=6; k=seq(sp)
names='鼠牛虎兔龙蛇马羊猴鸡狗猪'
print(f"\n348期特 {sp}：十位{sp//10}×个位{sp%10}={sp//10*(sp%10)}，归到序号 {k}")
for name,m in MAPS.items():
    z=m(k)
    codes=[x for x in range(1,50) if zod(x,zy26)==z]
    pl=pool38(ao)
    print(f"  {name}: 杀{names[z]} {codes} → 池内被砍 {sorted(x for x in pl if x in codes)}")
