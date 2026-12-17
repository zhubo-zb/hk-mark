import json
import numpy as np
exec(open('num_model.py').read().split("# ---------------- 切分")[0])
N=len(rows); ORDER=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
CMc=[codes_map(l) for l in lys]; Pr=np.load('pr_cache.npz')['Pr']; POK=np.load('pr_cache.npz')['ok']
Z=np.array([ORDER.index(z) for z in zods]); NUM=np.array(nums)
def hot(w,t):
    s=np.zeros(12)
    for z in Z[max(0,t-w):t]: s[z]+=1
    return s
d=json.load(open('vote9d.json'))
recs=d['recs']
LRy={}
for yy in range(2020,2027):
    sub=[t for t in range(100,N) if POK[t] and int(dates[t][:4])==yy]
    h=0
    for t in sub:
        codes=sorted(sum([CMc[t][ORDER[i]] for i in np.argsort(-Pr[t])[:9]],[]))
        if NUM[t] in set(codes): h+=1
    LRy[yy]=(h/len(sub),len(sub))
Bi={r['t']:r for r in recs}
print('年  期   LR九肖    冷50+LR')
for yy in range(2020,2027):
    sub=[t for t in Bi if int(Bi[t]['d'][:4])==yy]
    b=sum(1 for t in sub if Bi[t]['hit'])/len(sub)
    print('%d %4d  %6.2f%%   %6.2f%%'%(yy,len(sub),100*LRy[yy][0],100*b))
