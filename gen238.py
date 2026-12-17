import json
exec(open('gen228.py').read().split("if __name__")[0])

# 每期：13码 的“内部强度” = 池内 CR 前11 的平均 CR，以及 第1/第11 的差距
recs2=[]
cur_s=0
for r in recs:
    pool=sorted(b13(r))
    srt=sorted(pool, key=lambda c:-CR[r['pos']][c])
    m=sum(CR[r['pos']][c] for c in srt[:11])/11
    gap=CR[r['pos']][srt[0]]-CR[r['pos']][srt[10]] if len(srt)>10 else 0
    cd=sorted(out_k(r,11))
    if cur_s>=2: cd=rescue_v(r, pool, 3+cur_s)
    h=r['a'] in cd
    recs2.append((m,gap,h,len(cd)<=13))
    cur_s=0 if h else cur_s+1

for name,idx in (('平均CR',0),('首末差',1)):
    vals=sorted(x[idx] for x in recs2)
    qs=[vals[int(len(vals)*q)] for q in (0.2,0.4,0.6,0.8)]
    groups=[[],[],[],[],[]]
    for x in recs2:
        v=x[idx]
        gi=sum(1 for q in qs if v>q)
        groups[gi].append(x)
    print(name,'分组命中率:', '  '.join('Q%d %.1f%%(%d)'%(i+1,100*sum(g[2] for g in gr)/len(gr),len(gr)) for i,gr in enumerate(groups)))
    # 13码档命中率
    print('   13码档:', '  '.join('Q%d %.1f%%'%(i+1,100*sum(g[2] for g in gr if g[3])/max(1,sum(1 for g in gr if g[3]))) for i,gr in enumerate(groups)))
