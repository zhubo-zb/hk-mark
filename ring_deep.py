# -*- coding: utf-8 -*-
# 环位纵深：把 49 码拆成 (环位 r, 层 q) 二维；看同环不同层、联合跳跃、对径、环级池漏
import json, numpy as np
from scipy.stats import chisquare, chi2_contingency
H = json.load(open('mo_hist.json'))['draws']
ORDER = ['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
n = np.array([r['special'] for r in H], dtype=int)
N = len(n)
r = (n - 1) % 12 + 1
q = (n - 1) // 12 + 1
mp = {}
for x in H[-100:]:
    for a, b in zip(list(x['numbers']) + [x['special']], x['zodiac']): mp[a] = b

dr = (r[1:] - r[:-1]) % 12
dq = q[1:] - q[:-1]
same_num = n[1:] == n[:-1]
same_ring = dr == 0

print(f"期数 {N}")
print("\n=== A. 环位与层：49 码的二维拆解 ===")
print(f"层 q 分布 {np.bincount(q, minlength=6)[1:]}")
print(f"环 1 有 5 层（含 49），其余 4 层")

print(f"\n=== A2. Δr=0（同环）的 {int(same_ring.sum())} 次里，到底发生了什么 ===")
sr_same = int((same_ring & same_num).sum())
sr_diff = int((same_ring & ~same_num).sum())
print(f"  同环同层（号码完全一样）: {sr_same} 次  {sr_same/same_ring.sum()*100:.1f}%  随机期望 {1/49*100:.2f}%  （次数期望 {same_ring.sum()/49:.0f}）")
print(f"  同环不同层（同肖换号）  : {sr_diff} 次  {sr_diff/same_ring.sum()*100:.1f}%")
tot = len(dr)
print(f"  占全部跳跃: 同号 {sr_same/tot*100:.2f}%   同肖换号 {sr_diff/tot*100:.2f}%")
# 随机期望：同肖 = 该肖码数/49，平均 4/49 附近；同号 1/49
print(f"  随机期望（按均值 4/49 估）: 同号 2.04%  同肖换号 6.12%（合 8.16%）")

print(f"\n=== A3. 层跳 Δq 分布 ===")
vals = sorted(set(dq.tolist()))
print(f"{'Δq':>4}{'次':>6}{'占比':>8}")
for v in vals:
    print(f"{v:>4}{int((dq==v).sum()):>6}{(dq==v).sum()/len(dq)*100:>7.2f}%")
print(f"  层跳为 0 的比例 {(dq==0).sum()/len(dq)*100:.2f}%   （4 层纯随机应为 25%，环1 有 5 层略低）")

print(f"\n=== A4. 联合：Δr × Δq 是否独立 ===")
tab = np.zeros((12, 9))
for a, b in zip(dr, dq): tab[a, b+4] += 1
chi_rq = chi2_contingency(tab, correction=False)
print(f"  12×9 列联表 卡方 p = {chi_rq[1]:.4f}")
print(f"  （独立=环位怎么变与层怎么变互不提供信息）")

print(f"\n=== A5. 二维跳跃整体：Δn 的 mod12 与 //12 分解 ===")
print(f"  同环同层 {sr_same} | 同环换层 {sr_diff} | 换环同层 {int(((dr!=0)&(dq==0)).sum())} | 换环换层 {int(((dr!=0)&(dq!=0)).sum())}")

# B. 环级池漏
print("\n=== B. 池对每个环的漏率（=该环任一码在池里就算覆盖）===")
R9 = [x for x in json.load(open('final9.json'))['recs'] if 'c' in x and 'sn' in x]
sn = np.array([x['sn'] for x in R9], dtype=int)
cc = [set(x['c']) for x in R9]
M = len(R9)
rings_of = {k: [x for x in range(1, 50) if (x-1) % 12 + 1 == k] for k in range(1, 13)}
covr = []
for i, s in enumerate(sn):
    k = (s-1) % 12 + 1
    covr.append(int(any(x in cc[i] for x in rings_of[k])))
covr = np.array(covr)
print(f"  整体环覆盖 {covr.mean()*100:.2f}%  （号码覆盖 {np.mean([int(x['sn'] in x['c']) for x in R9])*100:.2f}%）")
rowsB = []
for k in range(1, 13):
    s = (sn-1) % 12 + 1 == k
    cnt = int(s.sum()); miss = int((s & (covr == 0)).sum())
    rowsB.append((k, mp.get(k, ''), cnt, miss, miss/cnt*100 if cnt else 0))
print(f"{'环':>3}{'肖':>4}{'期数':>6}{'漏':>5}{'漏率':>8}")
for x in rowsB:
    print(f"{x[0]:>3}{x[1]:>4}{x[2]:>6}{x[3]:>5}{x[4]:>7.1f}%")
print(f"  卡方 vs 统一 21.4%: p = {chisquare([x[3] for x in rowsB], [x[2]*0.2143 for x in rowsB]).pvalue:.4f}")

# C. 对径
print("\n=== C. 对径（相隔 6 环，几何上的正对面）===")
opp = (r + 5) % 12 + 1
hit_opp = int((r[1:] == opp[:-1]).sum())
print(f"  上期环位的对径 = 本期: {hit_opp} 次  {hit_opp/len(dr)*100:.2f}%  随机 {100/12:.2f}%")
print(f"  上期环位本身（停环）: {int((r[1:]==r[:-1]).sum())} 次")
print(f"  相邻环（±1）: {int((((dr==1)|(dr==11)).sum()))} 次  {((dr==1)|(dr==11)).sum()/len(dr)*100:.2f}%  随机 {200/12:.2f}%")

json.dump(dict(sr_same=sr_same, sr_diff=sr_diff, tot=int(tot),
               dq=[int((dq==v).sum()) for v in vals], dqvals=vals,
               p_rq=float(chi_rq[1]), p_ring_cov=float(chisquare([x[3] for x in rowsB], [x[2]*0.2143 for x in rowsB]).pvalue),
               rowsB=[[int(a), b, int(c), int(d), float(e)] for a, b, c, d, e in rowsB],
               cov_rate=float(covr.mean()), opp=hit_opp, opp_rate=float(hit_opp/len(dr)),
               adj=int((dr==1).sum() + (dr==11).sum()),
               map13={str(k): mp.get(k) for k in range(1, 13)}), open('ring_deep.json','w'), ensure_ascii=False)
print("\nsaved ring_deep.json")
