import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
N=len(rows); ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
CMc=[codes_map(l) for l in lys]
Pr=np.load('pr_cache.npz')['Pr']; POK=np.load('pr_cache.npz')['ok']
Z=np.array([ORDER.index(z) for z in zods]); NUM=np.array(nums)
def hot(w,t):
    s=np.zeros(12)
    for z in Z[max(0,t-w):t]: s[z]+=1
    return s
def LRZ(t): return list(np.argsort(-Pr[t])[:9])
def BZ(t,w=50):
    r1=np.argsort(hot(w,t)); r2=np.argsort(-Pr[t])
    k1={int(z):i for i,z in enumerate(r1)}; k2={int(z):i for i,z in enumerate(r2)}
    return sorted(range(12),key=lambda z:k1[z]+k2[z])[:9]
def marg(t):
    p=np.sort(Pr[t])[::-1]; return float(p[8]-p[9])
idx=[t for t in range(N) if per[t] in (13,14,15,16,17,18) and dates[t][:7]=='2021-01']
for t in idx:
    if not POK[t]: continue
    p=np.sort(Pr[t])[::-1]; mg=marg(t)
    zA=LRZ(t); zB=BZ(t)
    ca=set(sum([CMc[t][ORDER[i]] for i in zA],[])); cb=set(sum([CMc[t][ORDER[i]] for i in zB],[]))
    print('%s 第%d期 开%02d%s | margin %.4f | LR漏=%s 冷50漏=%s | 换榜后用%s'
          %(dates[t],per[t],NUM[t],zods[t],mg, NUM[t] not in ca, NUM[t] not in cb, '冷50' if mg<0.002 else 'LR'))
