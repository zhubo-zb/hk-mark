import json
from collections import Counter
ao=[x for x in json.load(open('ao_draws.json')) if x['sp']]
rec=json.load(open('stat13.json'))['rec']
HD={0:list(range(1,10)),1:list(range(10,20)),2:list(range(20,30)),3:list(range(30,40)),4:list(range(40,50))}
def H(v): return v//10
SZ={h:len(HD[h]) for h in range(5)}
lo,hi=800,2400

def stat(seq,label):
    n=len(seq); h=sum(1 for v in seq if v[0]); KK=sum(v[1] for v in seq); net=h*47-KK
    cur=0;lng=0;runs=[]
    for v in seq:
        if v[0]:
            if cur: runs.append(cur)
            cur=0
        else: cur+=1; lng=max(lng,cur)
    if cur: runs.append(cur)
    print(f'  {label:32s} {n:4d}期 均码{KK/n:5.2f} 命中{100*h/n:5.2f}% 净{net:+6d} 每期{net/n:+.2f} 月{net/n*30:+.0f} 连错{lng:2d} ≥8:{sum(1 for r in runs if r>=8):2d} ≥12:{sum(1 for r in runs if r>=12)}')
    return net

def seq_focus(K=13, mode='top1+2'):
    out=[]
    for k in range(lo,hi):
        tr=ao[:k]
        M=[[0]*5 for _ in range(5)]
        for i in range(1,len(tr)): M[H(tr[i-1]['sp'])][H(tr[i]['sp'])]+=1
        a=H(tr[k-1]['sp']); tot=sum(M[a]) or 1
        p=[M[a][b]/tot for b in range(5)]
        order=sorted(range(5), key=lambda b:-p[b])
        h1=order[0]; h2=order[1]
        pool=list(HD[h1])                      # 最热头全押
        rest=K-len(pool)
        c=Counter(x['sp'] for x in tr)
        if rest>0:
            pool += sorted(HD[h2], key=lambda v:(-c[v], v))[:rest]
        out.append((ao[k]['sp'] in set(pool), len(pool)))
    return out

print('=== 同样 13 码：最热头全押 + 次热头补足（每期只用此前数据）===')
for K in (13,12,11,10):
    s=seq_focus(K)
    stat(s, f'{K}码 全档(热头满押+补)')
    stat(s[:800],f'  前800')
    stat(s[800:],f'  后800(样本外)')
print()
print('=== 基线 ===')
b=[(x['hit'],len(x['cd'])) for x in rec]
stat(b,'原13码 1600期')
stat(b[:800],'  前800'); stat(b[800:],'  后800')
print()
print('=== 只在上期4头档换成“热头满押+补到13”，其余原13码 ===')
mk8={}
for k in range(lo,hi):
    tr=ao[:k]; M=[[0]*5 for _ in range(5)]
    for i in range(1,len(tr)): M[H(tr[i-1]['sp'])][H(tr[i]['sp'])]+=1
    a=H(tr[k-1]['sp']); tot=sum(M[a]) or 1
    p=[M[a][b]/tot for b in range(5)]
    order=sorted(range(5), key=lambda b:-p[b])
    pool=list(HD[order[0]]); rest=13-len(pool)
    c=Counter(x['sp'] for x in tr)
    pool += sorted(HD[order[1]], key=lambda v:(-c[v], v))[:rest]
    mk8[k]=set(pool)
seq=[]
for k in range(lo,hi):
    if H(ao[k-1]['sp'])==4: seq.append((ao[k]['sp'] in mk8[k], len(mk8[k])))
    else: seq.append((ao[k]['sp'] in set(rec[k-lo]['cd']), len(rec[k-lo]['cd'])))
stat(seq,'只改4头档')
print()
print('=== 每档具体会押哪些头（末尾 20 期的实际决策）===')
for k in range(hi-20,hi):
    tr=ao[:k]; M=[[0]*5 for _ in range(5)]
    for i in range(1,len(tr)): M[H(tr[i-1]['sp'])][H(tr[i]['sp'])]+=1
    a=H(tr[k-1]['sp']); tot=sum(M[a]) or 1
    p=[M[a][b]/tot for b in range(5)]
    order=sorted(range(5), key=lambda b:-p[b])
    print(f'  {ao[k]["date"]} 上期{a}头 -> 押 {order[0]}头满+{order[1]}头补{13-len(HD[order[0]])} | 开{ao[k]["sp"]:02d}({H(ao[k]["sp"])}头) {"中" if ao[k]["sp"] in mk8[k] else "错"}')
