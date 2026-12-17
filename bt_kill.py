import json, collections
Z=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
def off(y): return (2026-y)%12
def ani(n,y):
    n=((n-1)%49+49)%49+1
    return Z[((n-1)%12+off(y))%12]
def mmul(n,y,zero='鸡'):
    r=(n//10)*(n%10)%12
    if r==0:
        return Z[((Z.index(zero)+off(y))%12+12)%12]
    return Z[((r-1)+off(y))%12]
D=json.load(open('ao_draws.json'))
for d in D: d['y']=int(d['date'][:4])

def kills(i):
    d=D[i]; y=d['y']; pm=d['nums']; sp=d['sp']; out={}
    out['M1']=[mmul(max(pm)-min(pm),y)]
    out['M2']=[mmul(sum(pm),y)]
    out['M3']=[mmul(sp,y)]
    out['N5']=[mmul(abs(sp-min(pm)),y)]
    out['N6b']=[ani(min(pm)+2,y)]
    if i>=2:
        out['N7a']=[ani(min(D[i-1]['nums'])+1,D[i-1]['y'])]
        out['N7b']=[ani(min(D[i-1]['nums'])+3,D[i-1]['y'])]
        out['M13']=[ani(min(D[i-2]['nums'])+1,D[i-2]['y']),ani(min(D[i-2]['nums'])+2,D[i-2]['y'])]
    out['TM']=[ani(sp,y)]
    r=(max(pm)-min(pm))%49
    out['SPAN']=[ani(r if r>0 else 49,y)]
    pn=d['period']
    out['PERIOD']=[ani(((pn//10)+(pn%10)+11)%49 or 49,y)]
    # 5期热肖(特码出现最多)
    if i>=4:
        c=collections.Counter(ani(D[j]['sp'],D[j]['y']) for j in range(i-4,i+1))
        top=c.most_common()
        hs=[z for z,_ in top if _==top[0][1]]
        out['HOT1']=[hs[0]]
    # 10期热肖
    if i>=9:
        c=collections.Counter(ani(D[j]['sp'],D[j]['y']) for j in range(i-9,i+1))
        out['HOT10']=[c.most_common(1)[0][0]]
    # 连开
    if i>=2:
        a1=ani(D[i-1]['sp'],D[i-1]['y']); a2=ani(D[i-2]['sp'],D[i-2]['y'])
        if a1==a2: out['CONSEC']=[a1]
    return out

recs=[]
for i in range(len(D)):
    k=kills(i); act=ani(D[i]['sp'],D[i]['y'])
    recs.append((D[i]['period'],D[i]['date'],act,k))
names=sorted({n for _,_,_,k in recs for n in k})
def rate(nm,lo=0,hi=None):
    hi=hi or len(recs); ok=t=0
    for _,_,act,k in recs[lo:hi]:
        if nm in k:
            t+=1; ok+= (act not in k[nm])
    return ok,t,(ok/t*100 if t else 0)
print('全量',len(recs),'期',recs[0][0],recs[0][1],'->',recs[-1][1])
for nm in names:
    a,b,p=rate(nm); a3,b3,p3=rate(nm,len(recs)-300); a6,b6,p6=rate(nm,len(recs)-1000)
    print(f"{nm:8s} 全 {p:5.2f}% ({b})   近1000 {p6:5.2f}%   近300 {p3:5.2f}%")
