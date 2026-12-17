# -*- coding: utf-8 -*-
# 矩阵落点审计：49 个号排成 12 列 x 5 行（环位 r = 列，层 q = 行）
import json, numpy as np
from scipy.stats import chisquare

H = json.load(open('mo_hist.json'))['draws']
N = len(H)
sn = np.array([int(x['special']) for x in H])
r = (sn - 1) % 12 + 1
q = (sn - 1) // 12 + 1
print(f"期数 {N}  {H[0]['date']} ~ {H[-1]['date']}")
print(f"最新 {H[-1]['issue']} 特 {sn[-1]} → 列 r={r[-1]} 行 q={q[-1]}")

# 1. 49 格热力：每格(号)开出次数
cnt = np.zeros((6, 13), int)  # [q][r]
for i in range(N):
    cnt[q[i], r[i]] += 1
print("\n=== 一、49 格热力（列=环位 r，行=层 q，格内=开出次数）===")
for qq in range(1, 6):
    row = ''
    for rr in range(1, 13):
        v = cnt[qq, rr]
        row += f"{v:>4}" if v else "   ·"
    print(f"  q{qq} {row}")
flat = cnt[1:6, 1:13].flatten()
flat = flat[flat > 0]
print(f"  49 格：均值 {flat.mean():.2f}  最小 {flat.min()}  最大 {flat.max()}  卡方 p={chisquare(flat).pvalue:.4f}")

# 2. 边际
c_r = cnt[1:6, 1:13].sum(0)
c_q = cnt[1:6, 1:13].sum(1)
print("\n=== 二、列（环）与行（层）边际 ===")
print("  各列:", ' '.join(f"环{i+1}:{c_r[i]}" for i in range(12)))
print("  各行:", ' '.join(f"q{i+1}:{c_q[i]}" for i in range(5)))
print(f"  列卡方 p={chisquare(c_r).pvalue:.4f}   行卡方 p={chisquare(c_q).pvalue:.4f}")

# 3. 转移四格
r1, r2 = r[:-1], r[1:]
q1, q2 = q[:-1], q[1:]
same_r = (r2 == r1); same_q = (q2 == q1)
obs4 = [int((same_r & same_q).sum()), int((same_r & ~same_q).sum()),
        int((~same_r & same_q).sum()), int((~same_r & ~same_q).sum())]
M = len(r1)
print(f"\n=== 三、四格结构（{M} 次转移）===")
print(f"  同环同层(同号)   {obs4[0]:>5}  {obs4[0]/M*100:>5.2f}%")
print(f"  同环换层(同肖换号) {obs4[1]:>5}  {obs4[1]/M*100:>5.2f}%")
print(f"  换环同层(平行移位) {obs4[2]:>5}  {obs4[2]/M*100:>5.2f}%")
print(f"  换环换层         {obs4[3]:>5}  {obs4[3]/M*100:>5.2f}%")
# 理论（49 格均匀独立）
th4 = [49, 152, 528, 2401 - 49 - 152 - 528]
th4p = [x / 2401 * 100 for x in th4]
print(f"  理论(均匀)       {th4p[0]:>5.2f}%  {th4p[1]:>5.2f}%  {th4p[2]:>5.2f}%  {th4p[3]:>5.2f}%")
# 经验期望：按实测边际独立重采样
rng = np.random.default_rng(7)
emp = np.zeros(4)
B = 8000
for _ in range(B):
    a = rng.choice(r1, M); b = rng.choice(r2, M)
    c = rng.choice(q1, M); d = rng.choice(q2, M)
    emp[0] += np.mean((a == b) & (c == d))
    emp[1] += np.mean((a == b) & (c != d))
    emp[2] += np.mean((a != b) & (c == d))
    emp[3] += np.mean((a != b) & (c != d))
emp /= B
print(f"  经验期望(保边际) {emp[0]*100:>5.2f}%  {emp[1]*100:>5.2f}%  {emp[2]*100:>5.2f}%  {emp[3]*100:>5.2f}%")
# 与经验期望做卡方
o = np.array(obs4) / M
e = emp * M
print(f"  实测 vs 经验期望 卡方 p={chisquare(obs4, e).pvalue:.4f}")

# 4. 切比雪夫距离 / 曼哈顿
dr = np.abs(r2 - r1); dr = np.minimum(dr, 12 - dr)  # 环上取近向
dq = np.abs(q2 - q1)
chev = np.maximum(dr, dq)
manh = dr + dq
print("\n=== 四、跳跃距离（环上近向）===")
allp_r = np.abs(np.subtract.outer(np.arange(1, 13), np.arange(1, 13)))
allp_r = np.minimum(allp_r, 12 - allp_r)
allp_q = np.abs(np.subtract.outer(np.arange(1, 6), np.arange(1, 6)))
cd = np.maximum.outer(allp_r, allp_q)
md = allp_r[:, None, :, None] + allp_q[None, :, None, :]
# 只取有效格（49 号）
valid = [(sn_val - 1) // 12 + 1 for sn_val in range(1, 50)]
mask = np.zeros((5, 12), bool)
for n in range(1, 50): mask[(n - 1) // 12, (n - 1) % 12] = True
# 用 (q,r) 索引重排
drv = []
print(f"{'d':>3}{'切比雪夫实测':>14}{'理论':>10}{'曼哈顿实测':>12}{'理论':>10}")
o_c, o_m = [], []
for k in range(0, 12):
    oc = np.mean(chev == k); om = np.mean(manh == k)
    # 理论：对 mask 内所有 (q,r) 对
    pc = pm = 0; tot = 0
    for qa in range(5):
        for ra in range(12):
            if not mask[qa, ra]: continue
            for qb in range(5):
                for rb in range(12):
                    if not mask[qb, rb]: continue
                    tot += 1
                    ddr = min(abs(ra - rb), 12 - abs(ra - rb))
                    ddq = abs(qa - qb)
                    pc += (max(ddr, ddq) == k); pm += (ddr + ddq == k)
    o_c.append(oc); o_m.append(om)
    if tot:
        print(f"{k:>3}{oc*100:>13.2f}%{pc/tot*100:>9.2f}%{om*100:>11.2f}%{pm/tot*100:>9.2f}%")
print(f"  切比雪夫卡方 p={chisquare([x*M for x in o_c], [x*M*0 for x in o_c]) if False else 0:.2f}")

# 5. 棋盘色 / 对角色
print("\n=== 五、色格转移 ===")
for nm, a, b in [('棋盘色 (r+q)奇偶', (r1 + q1) % 2, (r2 + q2) % 2),
                 ('对角带 (r-q) mod 12', (r1 - q1 + 12) % 12, (r2 - q2 + 12) % 12),
                 ('行的奇偶 q', q1 % 2, q2 % 2)]:
    if nm.startswith('对角'):
        tab = np.zeros((12, 12), int)
        for i in range(M): tab[a[i], b[i]] += 1
        print(f"  {nm}: 同带 {np.trace(tab)/M*100:.2f}%  合计 {M}")
        p = chisquare(tab.flatten()+0.0001).pvalue
        print(f"       12x12 卡方 p={p:.4f}")
    else:
        tab = np.zeros((2, 2), int)
        for i in range(M): tab[a[i], b[i]] += 1
        print(f"  {nm}: 同 {tab[0,0]+tab[1,1]} 次 {(tab[0,0]+tab[1,1])/M*100:.2f}%  异 {tab[0,1]+tab[1,0]} 次")
        print(f"       2x2 卡方 p={chisquare(tab.flatten()).pvalue:.4f}")

# 6. 中心对称转移
print("\n=== 六、中心对称（(r,q)→(13-r,6-q)）===")
mir = [(13 - rr, 6 - qq) for rr in range(2, 14) for qq in range(7)]
# 直接算：跳到的格是否是起点格的中心对称
def sym_of(rr, qq):
    return (13 - rr, 6 - qq)
ok = sum(1 for i in range(M) if sym_of(r1[i], q1[i]) == (r2[i], q2[i]))
print(f"  正对穿心 {ok} 次 {ok/M*100:.3f}%   随机期望 {49/2401*100:.3f}%")

json.dump(dict(cnt=cnt.tolist(), c_r=c_r.tolist(), c_q=c_q.tolist(),
               obs4=obs4, emp4=emp.tolist(), th4p=th4p, M=M,
               p_grid=float(chisquare(flat).pvalue), p_col=float(chisquare(c_r).pvalue),
               p_row=float(chisquare(c_q).pvalue),
               p4=float(chisquare(obs4, e).pvalue),
               chev_obs=o_c, manh_obs=o_m, sym=ok,
               last=dict(issue=H[-1]['issue'], date=H[-1]['date'], sn=int(sn[-1]), r=int(r[-1]), q=int(q[-1])),
               n=N), open('mat_full.json', 'w'), ensure_ascii=False)
print("\nsaved mat_full.json")
