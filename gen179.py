import json
from collections import Counter
from bisect import bisect_left
ao=[x for x in json.load(open('ao_draws.json')) if x['sp']]
hk=[x for x in json.load(open('hk_draws.json')) if x['sp']]
aod=[a['date'] for a in ao]; hkd=[h['date'] for h in hk]
pairs=[]
for i,x in enumerate(hk):
    lo=bisect_left(aod,x['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    if hi<=lo: continue
    for j in range(lo,hi): pairs.append((x['sp']%10, ao[j]['sp']%10, ao[j]['sp'], ao[j]['date']))
n=len(pairs)
print('总 %d 期'%n)
print()
print('=== 港彩尾 -> 澳彩下期尾：全 10x10 矩阵（行=港尾，列的百分比）===')
M=[[0]*10 for _ in range(10)]
for a,b,s,d in pairs: M[a][b]+=1
print('       ' + '  '.join(f'{t}尾  ' for t in range(10)))
for a in range(10):
    tot=sum(M[a])
    print(f'港尾{a}({tot:4d}): ' + ' '.join(f'{100*M[a][b]/tot:4.1f}' for b in range(10)))
print()
mx=[]
for a in range(10):
    for b in range(10):
        tot=sum(M[a]); p=M[a][b]/tot
        z=(p-0.1)/ (0.3/ (tot**0.5))
        mx.append((abs(z),a,b,p,tot))
mx.sort(reverse=True)
print('偏差最大的 6 格:')
for z,a,b,p,tot in mx[:6]:
    ev=47*p-5
    print(f'  港尾{a} -> 澳尾{b}: {100*p:5.1f}% (样本{tot})  z={z:4.1f}  押该尾5码 每期{ev:+.2f}')
print()
print('=== walk-forward：押“港尾对应的历史最热澳尾”（每期只用此前数据）===')
lo_=800
rec=[]
for idx in range(lo_,n):
    tr=pairs[:idx]
    Mt=[[0]*10 for _ in range(10)]
    for a,b,s,d in tr: Mt[a][b]+=1
    a=tr[-1][0]
    tot=sum(Mt[a])
    if tot<60:
        glob=Counter(b for x in tr for b in [x[1]])
        best=glob.most_common(1)[0][0]
    else:
        best=max(range(10), key=lambda b:Mt[a][b])
    s=pairs[idx][2]
    rec.append((s%10==best, 5))
m=len(rec); h=sum(1 for x in rec if x[0]); K=sum(x[1] for x in rec)
cur=0;lng=0;runs=[]
for x in rec:
    if x[0]:
        if cur: runs.append(cur)
        cur=0
    else: cur+=1; lng=max(lng,cur)
if cur: runs.append(cur)
print(f'  {m}期 命中{100*h/m:.2f}% 保本10.64% 每期{47*h/m-5:+.2f} 月{(47*h/m-5)*30:+.0f} 连错{lng} ≥8:{sum(1 for r in runs if r>=8)}')
print()
print('=== 固定“港尾6 -> 押澳尾6（5码）”全期 ===')
sub=[x for x in pairs if x[0]==6]
hh=sum(1 for x in sub if x[1]==6)
print(f'  港尾6 {len(sub)}期 澳尾6 {hh}次 = {100*hh/len(sub):.2f}%  每期{47*hh/len(sub)-5:+.2f}  净{47*hh-5*len(sub):+d}')
cur=0;lng=0
for x in sub:
    if x[1]==6: cur=0
    else: cur+=1; lng=max(lng,cur)
print(f'  该子集连错 {lng}')
print()
print('=== 对照：无条件押尾6（全库 2463 期）===')
h6=sum(1 for x in ao if x['sp']%10==6)
print(f'  命中 {100*h6/len(ao):.2f}%  保本10.64%  每期{47*h6/len(ao)-5:+.2f}')
print()
print('=== 澳彩上期尾 -> 下期尾 同尾率（自相关）===')
same=sum(1 for i in range(1,len(ao)) if ao[i]['sp']%10==ao[i-1]['sp']%10)
print(f'  {len(ao)-1} 次相邻  同尾 {same} = {100*same/(len(ao)-1):.2f}%  随机 10.06%')
Mt2=[[0]*10 for _ in range(10)]
for i in range(1,len(ao)): Mt2[ao[i-1]['sp']%10][ao[i]['sp']%10]+=1
best=[]
for a in range(10):
    tot=sum(Mt2[a]); p=max(Mt2[a])/tot; b=max(range(10),key=lambda x:Mt2[a][x])
    best.append((a,b,p,tot))
print('  澳上期尾 -> 下期最热尾:')
for a,b,p,tot in best:
    print(f'    澳尾{a}({tot:4d}) -> 最热 {b}尾 {100*p:5.1f}%  押该尾 每期{47*p-5:+.2f}')
