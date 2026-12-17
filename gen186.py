import json,re,math
ao=json.load(open('ao_draws.json'))
N=len(ao)
def r49(x):
    if x<=0: x=-x
    return (x-1)%49+1
def factors(i):
    p=ao[i-1]; q=ao[i-2]; nums=p['nums']; sp=p['sp']
    return dict(t1=sp,t2=q['sp'],mn=min(nums),mx=max(nums))
def prods(i):
    f=factors(i)
    return {'tt':f['t1']*f['t1'],'tpt':f['t1']*f['t2'],'mx_t':f['mx']*f['t1'],
            'mn_t':f['mn']*f['t1'],'mn':f['mn'],'mx':f['mx'],
            'mn_mx':f['mn']*f['mx'],'all':f['t1']*f['mn']*f['mx']}
def pool38(hist):
    c={}
    for x in hist: c[x['sp']]=c.get(x['sp'],0)+1
    return set(sorted(range(1,50), key=lambda n:(-c.get(n,0),n))[:38])

# 关键检验：池内"乘积码"命中率 vs 池内其他码命中率
inp=0; inh=0; outp=0; outh=0
for i in range(800,N):
    pool=pool38(ao[:i]); pm=set(r49(v) for v in prods(i).values()); sp=ao[i]['sp']
    for x in pool:
        if x in pm:
            inp+=1
            if x==sp: inh+=1
        else:
            outp+=1
            if x==sp: outh+=1
def wilson_ci(k,n):
    if n==0: return (0,0)
    p=k/n; z=1.96
    d=1+z*z/n
    c=(p+z*z/(2*n))/d; m=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return (c-m,c+m)
print(f"池内 乘积码：出现 {inp}，命中 {inh} = {100*inh/inp:.2f}%/码  CI {tuple(round(100*v,2) for v in wilson_ci(inh,inp))}")
print(f"池内 其他码：出现 {outp}，命中 {outh} = {100*outh/outp:.2f}%/码  CI {tuple(round(100*v,2) for v in wilson_ci(outh,outp))}")
print(f"池内全部：{100*(inh+outh)/(inp+outp):.2f}%")
z=(inh/inp-outh/outp)/math.sqrt((inh+outh)/((inp+outp))*(1-(inh+outh)/(inp+outp))*(1/inp+1/outp))
print(f"两比例差 z = {z:.2f}")

# 杀尾资料
txt=open('mat_tail2.txt',encoding='utf-8').read()
tail={int(a):(int(b),int(c)) for a,b,c in re.findall(r'第(\d+)期[\s\S]*?(\d)[\s\S]*?(\d)',txt)}
print("\n杀尾条数",len(tail))

# 2026 段
y2026=[i for i in range(N) if ao[i]['date'].startswith('2026')]
print("2026 期数",len(y2026), y2026[0], y2026[-1])

def run(name, sel, idxs):
    n_avg=0; hit=0; net=0
    for i in idxs:
        s=sel(i); n=len(s); n_avg+=n
        if ao[i]['sp'] in s: hit+=1; net+=47-n
        else: net-=n
    tot=len(idxs); avg=n_avg/tot
    print(f"{name:<30}{avg:>7.2f}{100*hit/tot:>8.2f}{100*avg/47:>8.2f}{net/tot:>+8.2f}{net:>+8d}")
    return net/tot

def P(i): return set(r49(v) for v in prods(i).values())
def K(i):
    p=ao[i]['period']
    return tail.get(p,(None,None))

print(f"\n{'方案（2026年348期）':<30}{'均码':>7}{'命中%':>8}{'保本%':>8}{'每期':>8}{'净':>8}")
run("38池 全押", lambda i: pool38(ao[:i]), y2026)

def kill_sel(i, extra=None):
    pl=pool38(ao[:i]); k=K(i)
    s=pl if k[0] is None else {x for x in pl if x%10 not in k}
    if extra: s=extra(i,s)
    return s
run("38池 ∩ 杀2尾", lambda i: kill_sel(i), y2026)
run("38∩杀尾 − 乘积码8", lambda i: kill_sel(i, lambda i,s: s-P(i)), y2026)
run("38∩杀尾 − 乘积码±2", lambda i: kill_sel(i, lambda i,s: {x for x in s if all(abs(x-v)>2 for v in P(i))}), y2026)
def near(k):
    def f(i):
        pl=pool38(ao[:i]); kk=K(i)
        s=pl if kk[0] is None else {x for x in pl if x%10 not in kk}
        aps=P(i)
        return set(sorted(s,key=lambda x:(min(abs(x-v) for v in aps),x))[:k])
    return f
for k in (20,25,28):
    run(f"38∩杀尾 近乘积码取前{k}", near(k), y2026)

# 全样本显著性：近乘积码取前20
def ztest(k_,n_,tot):
    p=k_/tot; q=n_/47
    sd=math.sqrt(p*(1-p)/tot)
    return (p-q)/sd
n_avg=0;hit=0
for i in range(800,N):
    pl=pool38(ao[:i]); aps=P(i)
    s=set(sorted(pl,key=lambda x:(min(abs(x-v) for v in aps),x))[:20])
    n_avg+=20
    if ao[i]['sp'] in s: hit+=1
tot=N-800
print(f"\n全样本 38池近乘积码前20：{100*hit/tot:.2f}% vs 保本 {100*20/47:.2f}%  z={ztest(hit,20,tot):.2f}")
