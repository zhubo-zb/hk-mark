import json, collections, itertools
Z=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
def off(y): return (2026-y)%12
def ani(n,y):
    n=((n-1)%49+49)%49+1
    return Z[((n-1)%12+off(y))%12]
def mmul(n,y,zero='鸡'):
    r=(n//10)*(n%10)%12
    if r==0: return Z[((Z.index(zero)+off(y))%12+12)%12]
    return Z[((r-1)+off(y))%12]
D=json.load(open('ao_draws.json'))
for d in D: d['y']=int(d['date'][:4])

def kills_for(i):   # 用第 i-1 期(及更早)数据预测第 i 期
    p=D[i-1]; y=p['y']; pm=p['nums']; sp=p['sp']; out={}
    out['M1']=[mmul(max(pm)-min(pm),y)]
    out['M2']=[mmul(sum(pm),y)]
    out['M3']=[mmul(sp,y)]
    out['N5']=[mmul(abs(sp-min(pm)),y)]
    out['N6b']=[ani(min(pm)+2,y)]
    out['TM']=[ani(sp,y)]
    if i>=3:
        out['N7a']=[ani(min(D[i-2]['nums'])+1,D[i-2]['y'])]
        out['N7b']=[ani(min(D[i-2]['nums'])+3,D[i-2]['y'])]
    if i>=4:
        out['M13']=[ani(min(D[i-3]['nums'])+1,D[i-3]['y']),ani(min(D[i-3]['nums'])+2,D[i-3]['y'])]
    r=(max(pm)-min(pm))%49
    out['SPAN']=[ani(r if r>0 else 49,y)]
    out['PERIOD']=[ani((((p['period']//10)+(p['period']%10)+11)%49) or 49,y)]
    if i>=5:
        c=collections.Counter(ani(D[j]['sp'],D[j]['y']) for j in range(i-5,i))
        hs=[z for z,_ in c.most_common() if _==c.most_common()[0][1]]
        out['HOT5']=[hs[0]]
        c2=collections.Counter(ani(D[j]['sp'],D[j]['y']) for j in range(i-10,i))
        out['HOT10']=[c2.most_common(1)[0][0]]
        a1=ani(D[i-1]['sp'],D[i-1]['y']); a2=ani(D[i-2]['sp'],D[i-2]['y'])
        if a1==a2: out['CONSEC']=[a1]
    return out

recs=[]
for i in range(1,len(D)):
    k=kills_for(i); act=ani(D[i]['sp'],D[i]['y'])
    recs.append((D[i]['date'],act,k))
names=sorted({n for _,_,k in recs for n in k})
def rate(nm,lo=0,hi=None):
    hi=hi or len(recs); ok=t=0
    for _,act,k in recs[lo:hi]:
        if nm in k:
            t+=1; ok+=(act not in k[nm])
    return ok,t,(ok/t*100 if t else 0)
print('样本 %d 期 -> %s'%(len(recs),recs[-1][0]))
for nm in names:
    a,b,p=rate(nm); a6,b6,p6=rate(nm,len(recs)-1000); a3,b3,p3=rate(nm,len(recs)-300)
    print(f"{nm:8s} 全{p:5.2f}%({b:4d})  近1000 {p6:5.2f}%  近300 {p3:5.2f}%")

print('\n=== 两法同肖交集 (覆盖>=200) ===')
pairs=[]
for a,b in itertools.combinations(names,2):
    ok=t=0; ok3=t3=0
    for idx,(_,act,k) in enumerate(recs):
        if a in k and b in k:
            za=k[a]; zb=k[b]
            if za==zb:
                t+=1; ok+=(act!=za)
                if idx>=len(recs)-300: t3+=1; ok3+=(act!=za)
    if t>=200:
        pairs.append((ok/t*100,t,ok3/t3*100 if t3 else 0,t3,a,b))
pairs.sort(reverse=True)
for p in pairs[:15]:
    print(f"{p[4]}+{p[5]:6s} 全{p[0]:5.2f}% ({p[1]:4d})  近300 {p[2]:5.2f}% ({p[3]:3d})")

print('\n=== 投票>=2 (任意两法同肖,取票数最高肖) ===')
ok=t=0; ok3=t3=0
for idx,(_,act,k) in enumerate(recs):
    v=collections.Counter()
    for nm in k:
        for z in k[nm]: v[z]+=1
    if not v: continue
    top=v.most_common(1)[0]
    if top[1]>=2:
        t+=1; ok+=(act!=top[0])
        if idx>=len(recs)-300: t3+=1; ok3+=(act!=top[0])
print(f"全{ok/t*100:5.2f}% ({t})  近300 {ok3/t3*100:5.2f}% ({t3})")
