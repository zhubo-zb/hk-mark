import json
from collections import Counter
ao=[x for x in json.load(open('ao_draws.json')) if x['sp']]
rec=json.load(open('stat13.json'))['rec']
def H(v): return v//10
Z=list(range(1,10))
print('原方案 13 码，按上期澳头拆开的 1600 期表现：')
for p in range(5):
    sub=[x for x in rec if H(ao[x['k']-1]['sp'])==p]
    hh=sum(1 for x in sub if x['hit']); net=47*hh-13*len(sub)
    print(f'  上期{p}头 {len(sub):4d}期 命中 {100*hh/len(sub):5.2f}% 净{net:+6d} 每期{net/len(sub):+.2f} 0头码均值 {sum(1 for x in sub for c in x["cd"] if c<10)/len(sub):.2f}')
print()
# 只在上期3头时调 0头码数量
def run3(nz):
    out=[]
    for x in rec:
        k=x['k']; prev=H(ao[k-1]['sp']); cd=list(x['cd'])
        if prev==3:
            inside=[c for c in cd if c<10]; other=[c for c in cd if c>=10]
            extra=[c for c in Z if c not in inside]
            zc=(inside+extra)[:nz]
            pool=[c for c in cd if c not in zc][:13-nz]
            final=zc+pool
        else: final=cd
        out.append((ao[k]['sp'] in final,))
    h=sum(r[0] for r in out); n=len(out)
    net=47*h-13*n; cur=0;lng=0
    for r in out:
        if r[0]: cur=0
        else: cur+=1; lng=max(lng,cur)
    # 只看 3头段
    s3=[x for x in rec if H(ao[x['k']-1]['sp'])==3]
    h3=sum(1 for i,x in enumerate(rec) if H(ao[x['k']-1]['sp'])==3 and out[i][0])
    print(f'  上期3头 -> 0头码={nz}  全1600期 命中{100*h/n:5.2f}% 净{net:+6d} 每期{net/n:+.2f} 连错{lng}   | 3头段{len(s3)}期 命中{100*h3/len(s3):5.2f}% 每期{(47*h3-13*len(s3))/len(s3):+.2f}')
print('只改上期3头那 289 期:')
for nz in (6,7,8,9):
    run3(nz)
