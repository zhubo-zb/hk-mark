# -*- coding: utf-8 -*-
import json, numpy as np
R = [x for x in json.load(open('final9.json'))['recs'] if 'c' in x and 'sn' in x]
N=len(R); sn=np.array([x['sn'] for x in R],int)
cov=np.array([int(sn[i] in R[i]['c']) for i in range(N)])
ZO26=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
print(f"{'环':>3}{'2026肖':>7}{'码数':>5}{'落环期':>7}{'覆盖':>8}{'漏率':>8}")
rows=[]
for r in range(1,13):
    c=[n for n in range(1,50) if (n-1)%12+1==r]
    idx=[i for i in range(N) if sn[i] in c]
    h=np.mean([1 if (sn[i] in R[i]['c']) else 0 for i in idx]) if idx else float('nan')
    rows.append((r,ZO26[r-1],len(c),len(idx),round(float(h),4),round(1-float(h),4)))
    print(f"{r:>3}{ZO26[r-1]:>7}{len(c):>5}{len(idx):>7}{h*100:>7.1f}%{(1-h)*100:>7.1f}%")
json.dump(rows,open('ring12.json','w'),ensure_ascii=False)
print("\nsaved ring12.json")
