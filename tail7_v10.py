# -*- coding: utf-8 -*-
"""7尾 v10：字典序/层权+Borda/动量/走查调权，严格与并列分摊两种口径"""
import json, numpy as np, itertools
dr=json.load(open('ao_draws.json',encoding='utf-8')); dr.sort(key=lambda r:(r['date'],r['period']))
M={k:json.load(open(f,encoding='utf-8')) for k,f in (('38','m38_auto.json'),('28','m28_auto.json'),('24','m24_auto.json'))}
N=len(M['38']['hist']); a=dr[-N:]
tails=np.array([int(M['38']['hist'][i][2])%10 for i in range(N)])
C={k:np.zeros((N,10)) for k in M}
for k in M:
    for i in range(N):
        for v in M[k]['hist'][i][3].split(): C[k][i][int(v)%10]+=1
# 尾模型 P（10 特征）
pms=[[int(n)%10 for n in r['nums']] for r in a]
def feats(i):
    F=np.zeros((10,10)); lt=tails[i-1]; anc=(int(a[i-1]['nums'][0])+int(a[i-1]['nums'][1]))%10
    for t in range(10):
        gap=next((k for k in range(1,60) if i-k<0 or tails[i-k]==t),60)
        F[t]=[np.mean(tails[max(0,i-20):i]==t),np.mean(tails[max(0,i-50):i]==t),np.mean(tails[max(0,i-100):i]==t),
              min(gap,40)/40.0,sum(r.count(t) for r in pms[max(0,i-20):i])/120.0,sum(r.count(t) for r in pms[max(0,i-50):i])/300.0,
              (sum(1 for k in range(1,i) if tails[k-1]==lt and tails[k]==t)+2)/(sum(1 for k in range(1,i) if tails[k-1]==lt)+20)*10,
              float(min(abs(t-lt),10-abs(t-lt))==1), float(t==anc), 0.0]
    return F
def fit(a0,b,l2=0.03,iters=350,lr=0.4):
    X=np.concatenate([feats(k) for k in range(a0,b)])
    Y=np.array([1.0 if tails[k]==t else 0.0 for k in range(a0,b) for t in range(10)])
    w=np.zeros(10)
    for _ in range(iters):
        p=1/(1+np.exp(-X@w)); w-=lr*(X.T@(p-Y)/len(X)+l2*w)
    return w
P=np.zeros((N,10)); w=None
for i in range(300,N):
    if i==300 or i%100==0: w=fit(max(0,i-300),i)
    P[i]=1/(1+np.exp(-(feats(i)@w)))
# 动量：最近 5 期该尾在 24 池的码数均值
M5=np.zeros((N,10))
for i in range(N):
    for j in range(max(0,i-5),i): M5[i]+=C['24'][j]
    M5[i]/=max(1,min(5,i))
BLO=[(300+round(k*(N-300)/6), 300+round((k+1)*(N-300)/6)) for k in range(6)]
def hit_strict(s,i,K=7):
    return 1.0 if tails[i] in set(np.argsort(-s,kind='stable')[:K].tolist()) else 0.0
def hit_soft(s,i,K=7):
    """边界并列按比例折算"""
    v=sorted(s,reverse=True); th=v[K-1]
    eq=[t for t in range(10) if s[t]==th]
    if tails[i]!=th: return 1.0 if s[tails[i]]>th else 0.0
    above=sum(1 for t in range(10) if s[t]>th)
    return (K-above)/float(len(eq))
def ev(f,mode='strict'):
    out=[]
    for b1,b2 in BLO:
        if mode=='strict': h=sum(hit_strict(f(i),i) for i in range(b1,b2))
        else: h=sum(hit_soft(f(i),i) for i in range(b1,b2))
        out.append(h/(b2-b1))
    return out
print('就绪')
print('\n--- 结构候选（严格口径 · 6 块均值/最差）---')
cands={
 '字典序 C24>C28>C38': lambda i: C['24'][i]*1000+C['28'][i]*10+C['38'][i],
 '字典序 +P末位':       lambda i: C['24'][i]*1000+C['28'][i]*10+C['38'][i]+0.5*P[i],
 '层权 3/1/0.3':        lambda i: 3*C['24'][i]+C['28'][i]+0.3*C['38'][i],
 '层权 10/1/0.2':       lambda i: 10*C['24'][i]+C['28'][i]+0.2*C['38'][i],
 'Borda 三池名次':      lambda i: -( (np.argsort(np.argsort(-C['24'][i]))+1)*1.0 + (np.argsort(np.argsort(-C['28'][i]))+1)*0.6 + (np.argsort(np.argsort(-C['38'][i]))+1)*0.3 ),
 '层权+动量0.3':        lambda i: 3*C['24'][i]+C['28'][i]+0.3*C['38'][i]+0.3*M5[i],
 '层权+动量0.1':        lambda i: 3*C['24'][i]+C['28'][i]+0.3*C['38'][i]+0.1*M5[i],
 '层权+P0.3':           lambda i: 3*C['24'][i]+C['28'][i]+0.3*C['38'][i]+0.3*P[i],
}
for name,f in cands.items():
    r=ev(f); print('%-22s 均值 %5.2f%% 最差 %5.2f%% | %s'%(name,np.mean(r)*100,min(r)*100,' '.join('%.1f'%(x*100) for x in r)))
print('\n--- 走查调权（每 200 期在最近 300 期上选层权）---')
GRID=list(itertools.product([3,5,8,12],[0.5,1,2],[0.1,0.3,0.5],[0,0.3]))
S=np.zeros((N,10)); cur=None
for i in range(600,N):
    if i%200==0 or cur is None:
        best=None
        for p in GRID:
            h=sum(1 for k in range(max(300,i-300),i) if hit_strict(p[0]*C['24'][k]+p[1]*C['28'][k]+p[2]*C['38'][k]+p[3]*P[k],k)>0)
            sc=h/float(i-max(300,i-300))
            if best is None or sc>best[0]: best=(sc,p)
        cur=best[1]; print('  第%d期起用权 %s（训内 %.2f%%）'%(i,cur,best[0]*100))
    S[i]=cur[0]*C['24'][i]+cur[1]*C['28'][i]+cur[2]*C['38'][i]+cur[3]*P[i]
r=ev(lambda i: S[i]); print('  走查调权 均值 %.2f%% 最差 %.2f%% | %s'%(np.mean(r)*100,min(r)*100,' '.join('%.1f'%(x*100) for x in r)))
bestf=cands['层权 3/1/0.3']
print('\n--- 最优候选并列分摊口径 ---')
rs=ev(bestf,'soft'); print('  均值 %.2f%% | %s'%(np.mean(rs)*100,' '.join('%.1f'%(x*100) for x in rs)))
h=sum(hit_strict(bestf(i),i) for i in range(300,N)); print('  全窗口严格 %.2f%% (%d/%d)'%(h*100.0/(N-300),h,N-300))
