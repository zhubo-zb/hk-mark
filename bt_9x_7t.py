import json,collections
Z=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
def off(y): return (2026-y)%12
def ani(n,y): n=((n-1)%49+49)%49+1; return Z[((n-1)%12+off(y))%12]
D=json.load(open('ao_draws.json'))
for d in D: d['y']=int(d['date'][:4])
def zsp(d): return ani(d['sp'],d['y'])
def ev(fn,label,n_out):
    ok=t=0;ok3=t3=0;ok6=t6=0
    for i in range(20,len(D)):
        keep=fn(i)
        if keep is None: continue
        if n_out=='z': hit = zsp(D[i]) in keep
        else: hit = (D[i]['sp']%10) in keep
        t+=1;ok+=hit
        if i>=len(D)-300:t3+=1;ok3+=hit
        if i>=len(D)-1000:t6+=1;ok6+=hit
    print(f"{label:36s} 全{ok/t*100:6.2f}%({t:4d}) 近1000 {ok6/t6*100:6.2f}% 近300 {ok3/t3*100:6.2f}%")
# ---- 9肖：排除3肖，保留9
def zs_excl_hot(i,n,k=3):
    c=collections.Counter(zsp(D[j]) for j in range(i-n,i))
    ex=[z for z,_ in c.most_common(k)]
    return [z for z in Z if z not in ex]
def zs_excl_cold(i,n,k=3):
    c=collections.Counter(zsp(D[j]) for j in range(i-n,i))
    m=sorted(Z,key=lambda z:(c.get(z,0), Z.index(z)))[:k]
    return [z for z in Z if z not in m]
ev(lambda i:zs_excl_hot(i,5),'9肖: 排除近5期最热3肖','z')
ev(lambda i:zs_excl_hot(i,10),'9肖: 排除近10期最热3肖','z')
ev(lambda i:zs_excl_cold(i,5),'9肖: 排除近5期最冷3肖','z')
ev(lambda i:zs_excl_cold(i,10),'9肖: 排除近10期最冷3肖','z')
def zs_excl_full(i,n,k=3):
    c=collections.Counter()
    for j in range(i-n,i):
        for x in D[j]['nums']+[D[j]['sp']]: c[ani(x,D[j]['y'])]+=1
    ex=[z for z,_ in c.most_common(k)]
    return [z for z in Z if z not in ex]
ev(lambda i:zs_excl_full(i,5),'9肖: 排除近5期全码最热3肖','z')
ev(lambda i:zs_excl_full(i,10),'9肖: 排除近10期全码最热3肖','z')
ev(lambda i:[z for z in Z if z not in [zsp(D[i-1]),zsp(D[i-2])]],'9肖: 排除上两期特肖(10肖→? 只排2)','z')
# ---- 7尾：排除3尾，保留7
def tl_excl_hot(i,n,k=3):
    c=collections.Counter(D[j]['sp']%10 for j in range(i-n,i))
    ex=[t for t,_ in c.most_common(k)]
    return [t for t in range(10) if t not in ex]
def tl_excl_cold(i,n,k=3):
    c=collections.Counter(D[j]['sp']%10 for j in range(i-n,i))
    ex=sorted(range(10),key=lambda t:c.get(t,0))[:k]
    return [t for t in range(10) if t not in ex]
ev(lambda i:tl_excl_hot(i,5),'7尾: 排除近5期最热3尾','t')
ev(lambda i:tl_excl_hot(i,10),'7尾: 排除近10期最热3尾','t')
ev(lambda i:tl_excl_hot(i,20),'7尾: 排除近20期最热3尾','t')
ev(lambda i:tl_excl_cold(i,5),'7尾: 排除近5期最冷3尾','t')
ev(lambda i:tl_excl_cold(i,10),'7尾: 排除近10期最冷3尾','t')
def tl_excl_full(i,n,k=3):
    c=collections.Counter()
    for j in range(i-n,i):
        for x in D[j]['nums']+[D[j]['sp']]: c[x%10]+=1
    ex=[t for t,_ in c.most_common(k)]
    return [t for t in range(10) if t not in ex]
ev(lambda i:tl_excl_full(i,5),'7尾: 排除近5期全码最热3尾','t')
ev(lambda i:tl_excl_full(i,10),'7尾: 排除近10期全码最热3尾','t')
