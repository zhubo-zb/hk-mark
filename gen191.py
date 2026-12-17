import json,re,math
ao=json.load(open('ao_draws.json'))
N=len(ao)
ZY={2020:0,2021:1,2022:2,2023:3,2024:4,2025:5,2026:6}
def zy(d): return ZY[int(d[:4])]
def zod(n,z): return (z-(n-1)%12)%12

def killcode(n6,zero):
    a,b=divmod(n6,10); v=a*b
    if v==0: return zero  # 0 的处理
    return v

print(f"{'0的处理':<10}{'命中':>6}{'率%':>8}{'杀对%':>8}{'z':>7}{'净(48码)':>10}")
for zname,zero in [('0→49',49),('0→10',10),('0期跳过',None)]:
    h=t=net=0
    for i in range(2,N):
        n6=ao[i-1]['nums'][5]
        k=killcode(n6,zero)
        if k is None and (n6//10)*(n6%10)==0: continue
        t+=1
        if ao[i]['sp']==k: h+=1; net+=47-48
        else: net-=48
    p=h/t; base=1/49
    zz=(p-base)/math.sqrt(base*(1-base)/t)
    print(f"{zname:<10}{h:>6}{100*p:>8.2f}{100*(1-p):>8.2f}{zz:>7.2f}{net:>10d}")

# 杀该码所在肖（4码）
print(f"\n{'杀该码所在肖(4码)':<20}{'命中%':>8}{'杀对%':>8}{'z':>8}{'每期(45码)':>12}")
for zname,zero in [('0→49',49),('0→10',10)]:
    na=h=net=0;t=0
    for i in range(2,N):
        n6=ao[i-1]['nums'][5]
        k=killcode(n6,zero)
        z=zod(k,zy(ao[i-1]['date']))
        s={x for x in range(1,50) if zod(x,zy(ao[i-1]['date']))!=z}
        t+=1; na+=len(s)
        if ao[i]['sp'] in s: h+=1; net+=47-len(s)
        else: net-=len(s)
    p=h/t; base=45/49
    print(f"{zname:<20}{100*(1-p):>8.2f}{100*p:>8.2f}{(p-base)/math.sqrt(base*(1-base)/t):>8.2f}{net/t:>+12.2f}")

# 叠加 30 码（2026年348期）
def pool38(hist):
    c={}
    for x in hist: c[x['sp']]=c.get(x['sp'],0)+1
    return set(sorted(range(1,50), key=lambda n:(-c.get(n,0),n))[:38])
txt=open('mat_tail2.txt',encoding='utf-8').read()
tail={int(a):(int(b),int(c)) for a,b,c in re.findall(r'第(\d+)期[\s\S]*?(\d)[\s\S]*?(\d)',txt)}
y26=[i for i in range(N) if ao[i]['date'].startswith('2026')]
def run(name,sel,idxs):
    na=h=net=0
    for i in idxs:
        s=sel(i);n=len(s);na+=n
        if ao[i]['sp'] in s: h+=1;net+=47-n
        else: net-=n
    t=len(idxs);avg=na/t
    print(f"{name:<32}{avg:>7.2f}{100*h/t:>8.2f}{100*avg/47:>8.2f}{net/t:>+8.2f}{net:>+8d}")
def base30(i,z):
    pl=pool38(ao[:i]); k=tail.get(ao[i]['period'])
    s=pl if k is None else {x for x in pl if x%10 not in k}
    return s
print(f"\n{'方案(2026年348期)':<32}{'均码':>7}{'命中%':>8}{'保本%':>8}{'每期':>8}{'净':>8}")
run("38∩杀尾（30码）", lambda i:base30(i,None), y26)
for zname,zero in [('0→49',49),('0→10',10)]:
    run("30码 再杀该码["+zname+"]", lambda i,z0=zero: base30(i,None)-{killcode(ao[i-1]['nums'][5],z0)}, y26)
    run("30码 再杀该肖["+zname+"]", lambda i,z0=zero: {x for x in base30(i,None) if zod(x,zy(ao[i-1]['date']))!=zod(killcode(ao[i-1]['nums'][5],z0),zy(ao[i-1]['date']))}, y26)

# 349
n6=ao[N-1]['nums'][5]
print(f"\n348期最后平码 {n6} → {n6//10}×{n6%10} = {(n6//10)*(n6%10)}")
k=(n6//10)*(n6%10)
pl=pool38(ao); s30={x for x in pl if x%10 not in (3,9)}
print("30码:",' '.join(f'{x:02d}' for x in sorted(s30)))
print(f"杀单码 {k} → 在30码内: {k in s30} → {len(s30)-int(k in s30)}码")
sp=sorted(s30-{k})
print(' '.join(f'{x:02d}' for x in sp))
z=zod(k,6); nm='鼠牛虎兔龙蛇马羊猴鸡狗猪'[z]
sx=sorted(x for x in s30 if zod(x,6)!=z)
print(f"杀该肖({nm} {[x for x in range(1,50) if zod(x,6)==z]}) → {len(sx)}码")
print(' '.join(f'{x:02d}' for x in sx))
