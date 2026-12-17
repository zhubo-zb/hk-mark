import json,math,datetime
from collections import Counter
import numpy as np
from scipy.stats import chi2 as chi2d
ao=json.load(open('ao_draws.json'));N=len(ao)
def D(s): return datetime.date(int(s[:4]),int(s[5:7]),int(s[8:10]))
ord_=[D(x['date']).toordinal() for x in ao]
sp=[x['sp'] for x in ao]

print("=== 跳出号码：日序相位（纯历法变量，与号码无关的独立时间轴）===")
print("检验：相位 vs 号码(模12/模10/头) 的独立性卡方")
print(f"{'相位周期':<10}{'分类':<8}{'df':>6}{'chi2':>10}{'临界(0.05)':>12}{'结论':>8}")
for P,label in [(28,'28宿相位'),(60,'60甲子相位'),(24,'24节气相位'),(7,'星期'),(30,'30日相位'),(12,'12'),(10,'10'),(5,'5')]:
    ph=[o%P for o in ord_]
    for name,f in [('肖(mod12)',lambda n:(n-1)%12),('尾(mod10)',lambda n:n%10),('头',lambda n:n//10)]:
        K=(12 if '12' in name else (10 if '10' in name else 5))
        tab=np.zeros((P,K))
        for i in range(1,N):
            tab[ph[i],f(sp[i])]+=1
        tab=tab[tab.sum(1)>0]
        exp=tab.sum(1,keepdims=True)*tab.sum(0,keepdims=True)/tab.sum()
        ok=exp>0
        c=((tab-exp)**2)[ok].sum()/1
        c=float(((tab-exp)[ok]**2/exp[ok]).sum())
        df=(tab.shape[0]-1)*(tab.shape[1]-1)
        crit=chi2d.ppf(0.95,df)
        print(f"{label:<10}{name:<9}{df:>6}{c:>10.1f}{crit:>12.1f}{'超临界!' if c>crit else '不显著':>8}")

print("\n=== 开奖顺序（摇出顺序是真实机械信息，不是号码值）===")
print("nums 是摇奖机依次摇出的顺序，检验顺序特征对下期是否有约束")
feats={
 '第一球→下期特':lambda i,nums: nums[0]==ao[i]['sp'],
 '第一球同头':lambda i,nums: nums[0]//10==ao[i]['sp']//10,
 '第一球同尾':lambda i,nums: nums[0]%10==ao[i]['sp']%10,
 '首末球差=特':lambda i,nums: abs(nums[5]-nums[0])==ao[i]['sp'],
 '和值mod49=特':lambda i,nums: (sum(nums)-1)%49+1==ao[i]['sp'],
}
for k,f in feats.items():
    h=sum(1 for i in range(1,N) if f(i,ao[i-1]['nums']))
    t=N-1;p=h/t
    base=1/49 if '同' not in k and '头' not in k and '尾' not in k else (0.2 if '头' in k else 0.1)
    print(f"  {k:<16}命中{100*p:>6.2f}%  z={(p-base)/math.sqrt(base*(1-base)/t):+6.2f}")

print("\n=== 升降序形态 ===")
up=dn=mix=0
for i in range(1,N):
    nu=ao[i-1]['nums']
    pairs=sum(1 for j in range(5) if nu[j+1]>nu[j])
    if pairs==5: up+=1
    elif pairs==0: dn+=1
    else: mix+=1
print(f"  上期6球严格递增{up}次({100*up/(N-1):.2f}%) 严格递减{dn}次({100*dn/(N-1):.2f}%) 混合{mix}次")
for i in range(1,N):
    nu=ao[i-1]['nums']
    pairs=sum(1 for j in range(5) if nu[j+1]>nu[j])
    print(f"  形态={pairs}升 → 下期特头分布:", end=' ')
    break
cnt={}
for i in range(1,N):
    nu=ao[i-1]['nums']
    p2=sum(1 for j in range(5) if nu[j+1]>nu[j])
    cnt.setdefault(p2,[]).append(ao[i]['sp']//10)
print()
for k in sorted(cnt):
    v=cnt[k];c=Counter(v)
    print(f"  升序对数={k} ({len(v)}期): 下期头 0:{c[0]/len(v)*100:4.1f}% 1:{c[1]/len(v)*100:4.1f}% 2:{c[2]/len(v)*100:4.1f}% 3:{c[3]/len(v)*100:4.1f}% 4:{c[4]/len(v)*100:4.1f}%")
