import json
from bisect import bisect_left
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    for j in range(lo,hi):
        r=ao[j]; rows.append(dict(a=r['sp'],pos=min(j-lo+1,6)))
N=len(rows); cut=int(N*.6); tr=rows[:cut]; va=rows[cut:]
print('训练%d 验证%d'%(len(tr),len(va)))
# 49码 × 6位置 格，看训练/验证
for K in (19,20,24):
    print('\n--- 每期选 %d 码（按 码×位置 训练命中率）'%K)
    tot_tr=tot_va=0; ntr=nva=0; codes_used=set()
    for p in range(1,7):
        ctr={c:sum(1 for r in tr if r['pos']==p and r['a']==c) for c in range(1,50)}
        cva={c:sum(1 for r in va if r['pos']==p and r['a']==c) for c in range(1,50)}
        ntr_p=sum(1 for r in tr if r['pos']==p); nva_p=sum(1 for r in va if r['pos']==p)
        top=sorted(range(1,50),key=lambda c:-ctr[c])[:K]
        h_tr=sum(ctr[c] for c in top); h_va=sum(cva[c] for c in top)
        tot_tr+=h_tr; ntr+=ntr_p*K; tot_va+=h_va; nva+=nva_p*K
        codes_used|=set(top)
        print('  pos%d n=%3d/%3d 训练%.1f%% 验证%.1f%%'%(p,ntr_p,nva_p,100.0*h_tr/(ntr_p*K),100.0*h_va/(nva_p*K)))
    print('  合计 训练%.2f%% 验证%.2f%%  验证每期%+.2f注 (保本%.1f%%)'%(
        100.0*tot_tr/ntr,100.0*tot_va/nva,(tot_va-0)/nva*0+ (tot_va*47-nva)/nva, 100.0*K/47))
    print('  用到不同码数:%d'%len(codes_used))
