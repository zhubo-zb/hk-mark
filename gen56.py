import json,math
ao=json.load(open('ao_draws.json'))
# 澳彩每期：nums=6个平码, sp=特码。测「各位置码的头数 → 下一期特码头数」
pos={0:'平1',1:'平2',2:'平3',3:'平4',4:'平5',5:'平6',6:'特码'}
def hd(n): return n//10
T={p:[[0]*5 for _ in range(5)] for p in pos}   # 4x... 用5个头(0-4)
for i in range(len(ao)-1):
    cur=ao[i]; nxt=hd(ao[i+1]['sp'])
    ns=list(cur['nums'])[:6]+[cur['sp']]
    for p in pos:
        T[p][hd(ns[p])][nxt]+=1
def chi2(tab):
    r=[sum(row) for row in tab]; c=[sum(tab[i][j] for i in range(5)) for j in range(5)]; n=sum(r)
    x=0
    for i in range(5):
        for j in range(5):
            e=r[i]*c[j]/n
            if e>0: x+=(tab[i][j]-e)**2/e
    return x,16
# 基线：无条件下期头分布
base=[0]*5
for i in range(1,len(ao)): base[hd(ao[i]['sp'])]+=1
bn=sum(base); bp=[b/bn for b in base]
print('下期特码头 基线分布:',['%.1f%%'%(100*p) for p in bp])
print('|±1覆盖| 无条件命中 = %.2f%%'%(100*sum(bp[h-1] if h>0 else 0 for h in [0])+0))
tot=0
for h in range(5):
    tot+=bp[h]*sum(bp[max(0,h-1):min(5,h+2)])
print('无条件 |下期头-本期头|<=1 命中 = %.2f%%（含边界收缩）'%(100*tot))
print('\n各位置：头数×下期头 卡方(df16, 1%%临界32.0) 与 该位置头=h 时 ±1 覆盖率')
for p in pos:
    x,df=chi2(T[p])
    # ±1 覆盖：给定 h，下期落在 {h-1,h,h+1}
    covs=[]
    for h in range(5):
        row=T[p][h]; s=sum(row)
        if s<30: covs.append((h,None,None)); continue
        cov=sum(row[max(0,h-1):min(5,h+2)])/s
        base_h=bp[h]*0+bp[h]  # 单点
        covs.append((h,cov,s))
    print('%s 卡方%.1f %s'%(pos[p],x,'***显著' if x>32.0 else ''))
    for h,cov,s in covs:
        if cov is not None:
            print('   头=%d n=%4d ±1覆盖%.1f%% (基线%.1f%%) 增益%+.1fpt'%(h,s,100*cov,100*tot,100*(cov-tot)))
