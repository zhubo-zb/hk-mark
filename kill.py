# -*- coding: utf-8 -*-
"""杀肖公式：枚举一批单肖杀手，统计杀错率，并做训练/测试分段检验"""
import json, math
from collections import Counter
CNY={2019:'2019-02-05',2020:'2020-01-25',2021:'2021-02-12',2022:'2022-02-01',
     2023:'2023-01-22',2024:'2024-02-10',2025:'2025-01-29',2026:'2026-02-17',2027:'2027-02-06'}
def zy(d):
    y=int(d[:4]); c=CNY.get(y)
    return y-1 if (c and d<c) else y
Z26=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
def off(y): return ((2026-y)%12+12)%12
def zod(n,y): return Z26[((n-1)%12+off(y))%12]
BM={2019:'猪',2020:'鼠',2021:'牛',2022:'虎',2023:'兔',2024:'龙',2025:'蛇',2026:'马'}
IX={z:i for i,z in enumerate(['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪'])}
ALL=list(IX)
CHONG={'鼠':'马','马':'鼠','牛':'羊','羊':'牛','虎':'猴','猴':'虎',
       '兔':'鸡','鸡':'兔','龙':'狗','狗':'龙','蛇':'猪','猪':'蛇'}
SANHE={'鼠':['猴','龙'],'猴':['鼠','龙'],'龙':['鼠','猴'],
       '牛':['蛇','鸡'],'蛇':['牛','鸡'],'鸡':['牛','蛇'],
       '虎':['马','狗'],'马':['虎','狗'],'狗':['虎','马'],
       '兔':['猪','羊'],'猪':['兔','羊'],'羊':['兔','猪']}
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[dict(d=r["lotteryDate"],p=int(r["period"]),num=int(r["numberList"][6]["number"])) for r in ao]
for r in recs: r["zy"]=zy(r["d"]); r["z"]=zod(r["num"],r["zy"])
N=len(recs)
def fq(t,w):
    c=Counter(r["z"] for r in recs[max(0,t-w):t]); return {z:c[z] for z in ALL}
def hottest(t,w,rev=False):
    c=fq(t,w)
    return sorted(ALL,key=lambda z:(-c[z] if rev else c[z],IX[z]))[0]
def cur(t): return recs[t]["z"]
def prev(t,k=1): return recs[t-k]["z"] if t>=k else None
def step(z,k):
    return ALL[(IX[z]+k)%12]

FORM={}
FORM["杀上期"]=lambda t: prev(t,1)
FORM["杀上上期"]=lambda t: prev(t,2)
FORM["杀上上上期"]=lambda t: prev(t,3)
FORM["杀近3期最热"]=lambda t: hottest(t,3,True)
FORM["杀近5期最热"]=lambda t: hottest(t,5,True)
FORM["杀近10期最热"]=lambda t: hottest(t,10,True)
FORM["杀近20期最热"]=lambda t: hottest(t,20,True)
FORM["杀近5期最冷"]=lambda t: hottest(t,5)
FORM["杀近10期最冷"]=lambda t: hottest(t,10)
FORM["杀本命肖"]=lambda t: BM[recs[t]["zy"]]
FORM["杀上期+1"]=lambda t: step(prev(t,1),1)
FORM["杀上期-1"]=lambda t: step(prev(t,1),-1)
FORM["杀上期+2"]=lambda t: step(prev(t,1),2)
FORM["杀上期-2"]=lambda t: step(prev(t,1),-2)
FORM["杀上期六冲"]=lambda t: CHONG[prev(t,1)]
FORM["杀上期三合1"]=lambda t: SANHE[prev(t,1)][0]
FORM["杀上期三合2"]=lambda t: SANHE[prev(t,1)][1]
FORM["杀上期尾肖"]=lambda t: zod(recs[t-1]["num"]%10 or 10, recs[t]["zy"])
FORM["杀上期号+12"]=lambda t: zod((recs[t-1]["num"]+11)%49+1, recs[t]["zy"])
FORM["杀期数%12"]=lambda t: ALL[recs[t]["p"]%12]
FORM["杀上期+6"]=lambda t: step(prev(t,1),6)
FORM["杀上期+3"]=lambda t: step(prev(t,1),3)

print("=== 一、每个杀肖公式的杀错率（全样本，越低越好）===")
print("  基线（无信息）= 8.33%\n")
print("  公式                 样本   杀错   杀错率     z值")
res=[]
for name,fn in FORM.items():
    n=0;bad=0
    for t in range(20,N):
        try: k=fn(t)
        except Exception: continue
        if k is None: continue
        n+=1; bad+= (recs[t]["z"]==k)
    p=bad/n; z=(p-1/12)/math.sqrt((1/12)*(11/12)/n)
    res.append((name,n,bad,p,z))
for name,n,bad,p,z in sorted(res,key=lambda x:x[3]):
    print("  %-18s %5d  %4d  %5.2f%%  %+5.2f"%(name,n,bad,p*100,z))
best=min(res,key=lambda x:x[3])
print("\n  最佳单杀：%s，杀错 %.2f%%（z=%+.2f）"%(best[0],best[3]*100,best[4]))

print()
print("=== 二、样本外检验：2020-2023 选公式 → 2024-2026 验证 ===")
def seg(t):
    d=recs[t]["d"]
    return "tr" if d<"2024-01-01" else "te"
print("  公式                  训练杀错  测试杀错   测试z")
out=[]
for name,fn in FORM.items():
    st={"tr":[0,0],"te":[0,0]}
    for t in range(20,N):
        try: k=fn(t)
        except Exception: continue
        if k is None: continue
        g=seg(t); st[g][0]+=1; st[g][1]+= (recs[t]["z"]==k)
    ptr=st["tr"][1]/st["tr"][0]; pte=st["te"][1]/st["te"][0]
    z=(pte-1/12)/math.sqrt((1/12)*(11/12)/st["te"][0])
    out.append((name,ptr,pte,z))
for name,a,b,z in sorted(out,key=lambda x:x[2]):
    print("  %-18s  %6.2f%%  %6.2f%%  %+5.2f"%(name,a*100,b*100,z))

print()
print("=== 三、把最好的几个联合起来杀，押剩下的肖 ===")
def numof(g,y):
    b=BM[y]; return sum(5 if z==b else 4 for z in g)
def testset(names):
    ok=0;nc=0.0;n=0; kills=[]
    for t in range(20,N):
        ks=set()
        for nm in names:
            try: k=FORM[nm](t)
            except Exception: k=None
            if k: ks.add(k)
        rest=[z for z in ALL if z not in ks]
        y=recs[t]["zy"]
        ok+= (recs[t]["z"] in set(rest)); nc+=numof(rest,y); n+=1
        kills.append(len(ks))
    return ok/n*100, nc/n, sum(kills)/len(kills), n

sets=[("单个：杀上期-1",["杀上期-1"]),
      ("单个：杀近5期最热",["杀近5期最热"]),
      ("两个：杀上期-1 + 近5期最热",["杀上期-1","杀近5期最热"]),
      ("三个：+ 杀上上上期",["杀上期-1","杀近5期最热","杀上上上期"]),
      ("四个：+ 杀近10期最热",["杀上期-1","杀近5期最热","杀上上上期","杀近10期最热"]),
      ("五个：+ 杀上期-2",["杀上期-1","杀近5期最热","杀上上上期","杀近10期最热","杀上期-2"]),
      ("六个：+ 杀近3期最热",["杀上期-1","杀近5期最热","杀上上上期","杀近10期最热","杀上期-2","杀近3期最热"]),
      ("全部低错率6个（去杀本命等）",["杀上期-1","杀近5期最热","杀上上上期","杀近10期最热","杀上期-2","杀近3期最热"])]
print("  组合                          命中     均码   打平线   余量    平均杀肖")
for tag,ns in sets:
    p,av,ak,n=testset(ns)
    print("  %-28s %6.2f%%  %5.2f  %5.2f%%  %+6.2f   %.2f"%(
        tag,p,av,av/48*100,p-av/48*100,ak))
print("  %-28s %6.2f%%  %5.2f  %5.2f%%  %+6.2f   %.2f"%("对照：全押 12 肖（49码）",100.0,49.0,49/48*100,100-49/48*100,0))

print()
print("=== 四、杀完用冷肖选 6（对比 cold6）===")
def cold6(t):
    c=fq(t,10); b=BM[recs[t]["zy"]]
    o=sorted(ALL,key=lambda x:(c[x],IX[x]))
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    return g
for tag,ns in [("无杀（基准 cold6）",[]),
               ("杀上期-1 后取冷6",["杀上期-1"]),
               ("杀2个后取冷6",["杀上期-1","杀近5期最热"]),
               ("杀3个后取冷6",["杀上期-1","杀近5期最热","杀上上上期"])]:
    ok=0;nc=0.0;n=0
    for t in range(20,N):
        ks=set()
        for nm in ns:
            try: k=FORM[nm](t)
            except Exception: k=None
            if k: ks.add(k)
        c=fq(t,10); b=BM[recs[t]["zy"]]
        cand=[z for z in sorted(ALL,key=lambda x:(c[x],IX[x])) if z not in ks]
        g=cand[:6]
        if b not in g and b not in ks: g=g[:5]+[b]
        y=recs[t]["zy"]
        ok+= (recs[t]["z"] in set(g)); nc+=numof(g,y); n+=1
    print("  %-24s 命中 %5.2f%%  均码 %5.2f  余量 %+5.3f"%(tag,ok/n*100,nc/n,ok/n*100-nc/n/48*100))
