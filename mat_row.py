import json, numpy as np
from scipy.stats import chisquare
D=json.load(open('mat_full.json')); c_q=D['c_q']; c_r=D['c_r']; N=D['n']
# 行：q1-q4 各 12 码，q5 1 码
exp=[N*12/49]*4+[N*1/49]
print("行实际",c_q)
print("行期望",[round(e,1) for e in exp])
print("每码次数 q1..q5:",[round(c_q[i]/(12 if i<4 else 1),1) for i in range(5)])
print(f"行卡方(码数归一) p={chisquare(c_q,exp).pvalue:.4f}")
print(f"行卡方(均匀)     p={chisquare(c_q).pvalue:.4f}")
print("列每码次数:",[round(c_r[i]/(5 if i==0 else 4),1) for i in range(12)])
json.dump(dict(p_q=float(chisquare(c_q,exp).pvalue),exp_q=[round(e,1) for e in exp],
               per_q=[round(c_q[i]/(12 if i<4 else 1),1) for i in range(5)],
               per_r=[round(c_r[i]/(5 if i==0 else 4),1) for i in range(12)]),
          open('mat_row.json','w'),ensure_ascii=False)
