import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
N=len(rows); ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
CMc=[codes_map(l) for l in lys]; Pr=np.load('pr_cache.npz')['Pr']; POK=np.load('pr_cache.npz')['ok']
Z=np.array([ORDER.index(z) for z in zods]); NUM=np.array(nums)
def hot(w,t):
    s=np.zeros(12)
    for z in Z[max(0,t-w):t]: s[z]+=1
    return s
for w in (20,25,30,40,50,60,80,100):
    hits=0;n=0;nc=0;ret=0.0;mx=0;cur=0
    for t in range(100,N):
        if not POK[t]: continue
        r1=np.argsort(hot(w,t)); r2=np.argsort(-Pr[t])
        k1={int(z):i for i,z in enumerate(r1)}; k2={int(z):i for i,z in enumerate(r2)}
        z=sorted(range(12),key=lambda z:k1[z]+k2[z])[:9]
        codes=sorted(sum([CMc[t][ORDER[i]] for i in z],[]))
        hit=NUM[t] in set(codes); nc+=len(codes);n+=1
        if hit: hits+=1;ret+=46.0/len(codes)-1.0;cur=0
        else: ret-=1.0;cur+=1;mx=max(mx,cur)
    print('w=%3d 中%5.2f%% 均%4.1f码 每元%+6.2f%% 最长连错%d'%(w,100*hits/n,nc/n,100*ret/n,mx))
