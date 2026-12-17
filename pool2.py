# -*- coding: utf-8 -*-
"""用 38 码池的「每肖被排除码数」重排生肖，看能否提升六肖命中率。
含随机池对照，区分「池的 alpha」与「纯噪声」。"""
import json, random
from collections import Counter
exec(open("pool1.py").read().split("# ---- 统计 ----")[0])

IX={z:i for i,z in enumerate(['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪'])}
ALL=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
BM={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}

def cnt_t(t):
    c=Counter()
    for r in recs[:t][-10:]: c[r["sz"]]+=1
    return c
def coldorder(t):
    c=cnt_t(t); return sorted(ALL,key=lambda x:(c[x],IX[x]))
def cold6(t):
    b=BM[recs[t]["y"]]; o=coldorder(t)
    g=[x for x in o if x!=b][:6]
    if b not in g: g=g[:5]+[b]
    return g

def pool_excl(t):
    return build_pool(t)[1]

def zinfo(ex, y):
    """每肖：总码数、被排除码数、比例"""
    tot={z:0 for z in ALL}; exz={z:0 for z in ALL}
    for n in range(1,50):
        z=zod(n,y); tot[z]+=1
        if n in set(ex): exz[z]+=1
    return {z:(tot[z],exz[z],exz[z]/tot[z]) for z in ALL}

random.seed(7)
rows=[]
for t in range(12,N):
    y=recs[t]["y"]
    ex=pool_excl(t)
    zi=zinfo(ex,y)
    exr=[random.sample(range(1,50),11) for _ in range(20)]   # 20 个随机池对照
    rows.append(dict(t=t,sp=recs[t]["sz"],zi=zi,
                     rnd=[zinfo(e,y) for e in exr],
                     cold=cold6(t)))

def rate(sel_fn, key="zi"):
    ok=0
    for r in rows:
        ok += r["sp"] in set(sel_fn(r,r[key]))
    return ok/len(rows)*100

# 方案定义
def s_cold(r,zi): return r["cold"]
def s_pool_low(r,zi):   # 被排除比例最低的 6 肖
    return sorted(ALL,key=lambda z:(zi[z][2],zi[z][1],IX[z]))[:6]
def s_pool_high(r,zi):  # 被排除最多的 6 肖（反向）
    return sorted(ALL,key=lambda z:(-zi[z][2],-zi[z][1],IX[z]))[:6]
def s_cold_adj(r,zi):   # 冷肖 6 肖，把其中被排除比例最高的 2 个换掉
    g=r["cold"][:]
    pool=[z for z in sorted(ALL,key=lambda z:(zi[z][2],zi[z][1],IX[z])) if z not in g]
    for _ in range(2):
        worst=max(g,key=lambda z:zi[z][2])
        if zi[worst][2]>0 and pool:
            g.remove(worst); g.append(pool.pop(0))
    return g
def s_cold_adj_rev(r,zi):  # 反过来：把被排除最少的 2 个换掉
    g=r["cold"][:]
    pool=[z for z in sorted(ALL,key=lambda z:(-zi[z][2],-zi[z][1],IX[z])) if z not in g]
    for _ in range(2):
        best=min(g,key=lambda z:zi[z][2])
        if pool:
            g.remove(best); g.append(pool.pop(0))
    return g

n=len(rows)
print("样本 %d 期（t=%d..%d）"%(n,rows[0]["t"],rows[-1]["t"]))
print()
print("=== 六肖各方案命中率 ===")
base=rate(s_cold); print("  冷肖基准 6 肖        %5.2f%%"%(base))
for name,fn in [("池内排除比例最低 6 肖",s_pool_low),("池内排除比例最高 6 肖",s_pool_high)]:
    print("  %-20s %5.2f%%  (%+.2f)"%(name,rate(fn),rate(fn)-base))
# 随机池对照（20 个随机池的平均）
rnd_low=[]; rnd_high=[]
for k in range(20):
    ok_l=0; ok_h=0
    for r in rows:
        zi=r["rnd"][k]
        ok_l += r["sp"] in set(sorted(ALL,key=lambda z:(zi[z][2],IX[z]))[:6])
        ok_h += r["sp"] in set(sorted(ALL,key=lambda z:(-zi[z][2],IX[z]))[:6])
    rnd_low.append(ok_l/n*100); rnd_high.append(ok_h/n*100)
print("  [随机池] 排除比例最低 6 肖 平均 %5.2f%%  最高 %5.2f%%"%(sum(rnd_low)/20,sum(rnd_high)/20))
print()
print("=== 冷肖 6 肖 + 用池信息换 2 肖 ===")
a=rate(s_cold_adj); b=rate(s_cold_adj_rev)
print("  换掉被排除最多的 2 肖   %5.2f%%  (%+.2f)"%(a,a-base))
print("  换掉被排除最少的 2 肖   %5.2f%%  (%+.2f)"%(b,b-base))
for k in range(3):
    ok1=ok2=0
    for r in rows:
        zi=r["rnd"][k]
        g=r["cold"][:]
        pl=[z for z in sorted(ALL,key=lambda z:(zi[z][2],IX[z])) if z not in g]
        g2=g[:]
        for _ in range(2):
            w=max(g2,key=lambda z:zi[z][2])
            if zi[w][2]>0 and pl: g2.remove(w); g2.append(pl.pop(0))
        ok1 += r["sp"] in set(g2)
        g3=g[:]; pl2=[z for z in sorted(ALL,key=lambda z:(-zi[z][2],IX[z])) if z not in g3]
        for _ in range(2):
            bt=min(g3,key=lambda z:zi[z][2])
            if pl2: g3.remove(bt); g3.append(pl2.pop(0))
        ok2 += r["sp"] in set(g3)
    print("  [随机池#%d] 换最多 %5.2f%% / 换最少 %5.2f%%"%(k+1,ok1/n*100,ok2/n*100))
