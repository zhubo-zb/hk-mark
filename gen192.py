import json,re,math,datetime
ao=json.load(open('ao_draws.json'))
N=len(ao)
ZY={2020:0,2021:1,2022:2,2023:3,2024:4,2025:5,2026:6}
def zy(d): return ZY[int(d[:4])]
def zod(n,z): return (z-(n-1)%12)%12
MAPS={'马年表':lambda k:(7-k)%12,'通用':lambda k:(k-1)%12}
def dt(d): return datetime.date(int(d[:4]),int(d[5:7]),int(d[8:10]))

FORMS={
 '日×特(本期日)':lambda i: dt(ao[i]['date']).day*ao[i-1]['sp'],
 '日×特(上期日)':lambda i: dt(ao[i-1]['date']).day*ao[i-1]['sp'],
 '月日×特':lambda i: dt(ao[i]['date']).month*dt(ao[i]['date']).day*ao[i-1]['sp'],
 '(月+日)×特':lambda i: (dt(ao[i]['date']).month+dt(ao[i]['date']).day)*ao[i-1]['sp'],
 '日期串×特':lambda i: int(ao[i]['date'].replace('-',''))*ao[i-1]['sp'],
 '序日×特(自年初)':lambda i: (dt(ao[i]['date'])-datetime.date(dt(ao[i]['date']).year,1,1)).days*ao[i-1]['sp'],
}

def seq(v):
    return (v-1)%12+1

print(f"{'形式':<18}{'映射':<8}{'杀对%':>8}{'该肖命中%':>10}{'z':>7}{'每期(45码)':>12}")
for fn,f in FORMS.items():
    for mn,m in MAPS.items():
        h=t=net=na=0
        for i in range(2,N):
            v=f(i)
            k=m(seq(v))
            z=zy(ao[i-1]['date'])
            s={x for x in range(1,50) if zod(x,z)!=k}
            t+=1; na+=len(s)
            if ao[i]['sp'] in s: h+=1; net+=47-len(s)
            else: net-=len(s)
        p=h/t; base=45/49
        zz=(p-base)/math.sqrt(base*(1-base)/t)
        print(f"{fn:<18}{mn:<8}{100*(1-p):>8.2f}{100*p:>10.2f}{zz:>7.2f}{net/t:>+12.2f}")

# 池内关键检验（马年表）
print("\n=== 38池内：被杀肖码 vs 其他码 真实命中率（马年表）===")
def pool38(hist):
    c={}
    for x in hist: c[x['sp']]=c.get(x['sp'],0)+1
    return set(sorted(range(1,50), key=lambda n:(-c.get(n,0),n))[:38])
for fn,f in FORMS.items():
    inp=inh=outp=outh=0
    for i in range(800,N):
        pl=pool38(ao[:i]); z=zy(ao[i-1]['date']); k=MAPS['马年表'](seq(f(i))); sp=ao[i]['sp']
        for x in pl:
            if zod(x,z)==k:
                inp+=1
                if x==sp: inh+=1
            else:
                outp+=1
                if x==sp: outh+=1
    p1=inh/inp;p2=outh/outp;p=(inh+outh)/(inp+outp)
    zz=(p1-p2)/math.sqrt(p*(1-p)*(1/inp+1/outp))
    print(f"{fn:<18}杀肖码 {100*p1:.2f}%  其他 {100*p2:.2f}%  z={zz:.2f}")

# 叠加 30 码（2026）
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
    print(f"{name:<38}{avg:>7.2f}{100*h/t:>8.2f}{100*avg/47:>8.2f}{net/t:>+8.2f}{net:>+8d}")
def s30(i):
    pl=pool38(ao[:i]); k=tail.get(ao[i]['period'])
    return pl if k is None else {x for x in pl if x%10 not in k}
print(f"\n{'方案(2026年348期)':<38}{'均码':>7}{'命中%':>8}{'保本%':>8}{'每期':>8}{'净':>8}")
run("38∩杀尾（30码）", s30, y26)
for fn in ['日×特(本期日)','日×特(上期日)','月日×特']:
    f=FORMS[fn]
    for mn,m in MAPS.items():
        run(f"30码再杀肖[{fn[:6]}|{mn}]", lambda i,f=f,m=m: {x for x in s30(i) if zod(x,zy(ao[i-1]['date']))!=m(seq(f(i)))}, y26)

# 349
print("\n349期：本期日期 2026-12-15")
d=datetime.date(2026,12,15); sp=ao[N-1]['sp']
for fn in FORMS:
    v=FORMS[fn](N) if fn!='序日×特(自年初)' else (d-datetime.date(2026,1,1)).days*sp
    print(f"  {fn}: {v} → 序号{seq(v)} → 马年表杀{('鼠牛虎兔龙蛇马羊猴鸡狗猪')[MAPS['马年表'](seq(v))]} {[x for x in range(1,50) if zod(x,6)==MAPS['马年表'](seq(v))]}")
