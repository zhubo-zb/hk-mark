# -*- coding: utf-8 -*-
import json, numpy as np
from scipy.stats import chisquare, binomtest
D = json.load(open('mat_full.json'))
c_r = D['c_r']; N = D['n']
# 列卡方按码数归一
cs = [5]+[4]*11
exp = [N*x/49 for x in cs]
p_col = chisquare(c_r, exp).pvalue
print(f"列实际 {c_r}")
print(f"列期望(按码数) {[round(e,1) for e in exp]}")
print(f"列卡方(码数归一) p={p_col:.4f}   ← 之前用均匀期望的 p={D['p_col']:.4f} 是码数效应造成的假显著")
# 中心对称
sym = D['sym']; M = D['M']
print(f"\n中心对称 {sym}/{M} = {sym/M*100:.3f}%  期望 {49/2401*100:.3f}%  p={binomtest(sym, M, 49/2401).pvalue:.4f}")
# 切比雪夫 d=1 单独
o = D['chev_obs']
print(f"\n切比雪夫 d=1 {o[1]*100:.2f}%  vs 理论 13.24%  差 {(o[1]-0.1324)*M:.0f} 次")
print(f"  d<=1 合计 {o[0]+o[1]:.4f}  vs 理论 {(0.0204+0.1324):.4f}")
print(f"  d>=4 合计 {sum(o[4:])*100:.2f}%  vs 理论 {sum([0.1724,0.1666,0.0833])*100:.2f}%")
json.dump(dict(p_col_fixed=float(p_col), p_sym=float(binomtest(sym,M,49/2401).pvalue),
               exp_col=[round(e,1) for e in exp]), open('mat_fix.json','w'), ensure_ascii=False)
