import json,re,math
ao=json.load(open('ao_draws.json'))
N=len(ao)
ZY={2020:0,2021:1,2022:2,2023:3,2024:4,2025:5,2026:6}
def year_zy(d): return ZY[int(d[:4])]
# 生肖索引 鼠0牛1虎2龙3兔4蛇5马6羊7猴8鸡9狗10猪11
def zodiac_of_num(n,zy): return (zy-(n-1)%12)%12

# 今年序号k -> 生肖索引 的几种映射
MAPS={
 '马年表(1马2蛇3龙…)': lambda k:(7-k)%12,
 '通用(1鼠2牛3虎4兔5龙6蛇…)': lambda k:(k-1)%12,
 '逆通用(1猪2狗3鸡…)': lambda k:(9-k)%12,
}
def seq_from_sp(sp):
    a,b=divmod(sp,10)
    v=a*b
    if v==0: return 12
    return (v-1)%12+1

def stat(mapping,targets):
    h=0;tot=0
    for t in targets:
        i=t
        zy=year_zy(ao[i-1]['date'])
        k=seq_from_sp(ao[i-1]['sp'])
        z=MAPS[mapping](k)
        hit= zodiac_of_num(ao[i]['sp'],zy)==z
        if hit: h+=1
        tot+=1
    return h,tot

all_t=list(range(2,N))
y26=[i for i in range(N) if ao[i]['date'].startswith('2026')]
print(f"{'映射':<26}{'全样本杀对':>12}{'%':>8}{'2026杀对':>10}{'%':>8}{'z':>7}")
for m in MAPS:
    h,t=stat(m,all_t)
    h2,t2=stat(m,y26)
    p=h/t; base=45/49
    z=(p-base)/math.sqrt(base*(1-base)/t)
    print(f"{m:<26}{t-h:>12}{100*(t-h)/t:>8.2f}{t2-h2:>10}{100*(t2-h2)/t2:>8.2f}{z:>7.2f}")
print(f"\n随机基线：杀对 {100*45/49:.2f}%（该肖4码，特码落其中的概率 {100*4/49:.2f}%）")

# 叠加到 38 池（2026 年）
def pool38(hist):
    c={}
    for x in hist: c[x['sp']]=c.get(x['sp'],0)+1
    return set(sorted(range(1,50), key=lambda n:(-c.get(n,0),n))[:38])
txt=open('mat_tail2.txt',encoding='utf-8').read()
tail={int(a):(int(b),int(c)) for a,b,c in re.findall(r'第(\d+)期[\s\S]*?(\d)[\s\S]*?(\d)',txt)}

def run(name,sel,idxs):
    na=0;h=0;net=0
    for i in idxs:
        s=sel(i);n=len(s);na+=n
        if ao[i]['sp'] in s: h+=1;net+=47-n
        else: net-=n
    t=len(idxs);avg=na/t
    print(f"{name:<34}{avg:>7.2f}{100*h/t:>8.2f}{100*avg/47:>8.2f}{net/t:>+8.2f}{net:>+8d}")

def sel_tail(i):
    pl=pool38(ao[:i]); k=tail.get(ao[i]['period'])
    return pl if k is None else {x for x in pl if x%10 not in k}
def sel_tail_sx(i,m):
    pl=pool38(ao[:i]); k=tail.get(ao[i]['period'])
    s=pl if k is None else {x for x in pl if x%10 not in k}
    zy=year_zy(ao[i-1]['date'])
    z=MAPS[m](seq_from_sp(ao[i-1]['sp']))
    return {x for x in s if zodiac_of_num(x,zy)!=z}

print(f"\n{'方案（2026年348期）':<34}{'均码':>7}{'命中%':>8}{'保本%':>8}{'每期':>8}{'净':>8}")
run("38池 全押", lambda i:pool38(ao[:i]), y26)
run("38池 ∩ 杀2尾", sel_tail, y26)
for m in MAPS: run("38∩杀尾 再杀1肖["+m[:6]+"]", lambda i,m=m:sel_tail_sx(i,m), y26)
# 只杀肖不杀尾
for m in MAPS: run("38池 只杀1肖["+m[:6]+"]", lambda i,m=m: {x for x in pool38(ao[:i]) if zodiac_of_num(x,year_zy(ao[i-1]['date']))!=MAPS[m](seq_from_sp(ao[i-1]['sp']))}, y26)

# 349 期
f_sp=ao[N-1]['sp']; zy26=6
k=seq_from_sp(f_sp)
print(f"\n348期特 {f_sp} → 十位×个位 = {f_sp//10}×{f_sp%10} = {f_sp//10*(f_sp%10)} → 序号 {k}")
for m in MAPS:
    z=MAPS[m](k)
    names='鼠牛虎兔龙蛇马羊猴鸡狗猪'
    print(f"  {m:<26}→ 杀【{names[z]}】  含: "+ ' '.join(f'{x:02d}' for x in range(1,50) if zodiac_of_num(x,zy26)==z))
