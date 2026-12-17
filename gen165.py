import json
ao=[x for x in json.load(open('ao_draws.json')) if x['sp']]
rec=json.load(open('stat13.json'))['rec']
def H(v): return v//10
Z=list(range(1,10))
def evalr(out,label):
    n=len(out); h=sum(r[0] for r in out); K=sum(r[1] for r in out)
    net=h*47-K; cur=0;lng=0
    for r in out:
        if r[0]: cur=0
        else: cur+=1; lng=max(lng,cur)
    print(f'  {label:52s} 均码{K/n:5.2f} 命中{100*h/n:5.2f}% 净{net:+6d} 每期{net/n:+.2f} 月{net/n*30:+.0f} 连错{lng}')

base=[(x['hit'], len(x['cd'])) for x in rec]
print('基线（13码不救援）:'); evalr(base,'原样')
print()

def build(rule, nz=None, add=0):
    out=[]
    for x in rec:
        k=x['k']; prev=H(ao[k-1]['sp']); cd=list(x['cd'])
        if rule(prev):
            if nz is None: final=Z[:]           # 全押 9 个 0头
            else:
                inside=[c for c in cd if c<10]; extra=[c for c in Z if c not in inside]
                zc=(inside+extra)[:nz]
                pool=[c for c in cd if c not in zc][:13-nz]
                final=zc+pool
        else: final=cd
        out.append((ao[k]['sp'] in final, len(final)))
    return out

print('【上期4头 -> 改押 01-09（9码）】')
evalr(build(lambda p: p==4), '上期4头押0头9码')
print()
print('【上期4头 -> 13码里 0头码提到 N 个，其余按原序】')
for nz in (5,6,7,8,9):
    evalr(build(lambda p: p==4, nz), f'上期4头 0头码={nz}')
print()
print('【上期4头 -> 押 0头9码；上期3头 -> 0头码9个；其余原样】')
def build2():
    out=[]
    for x in rec:
        k=x['k']; prev=H(ao[k-1]['sp']); cd=list(x['cd'])
        if prev==4: final=Z[:]
        elif prev==3:
            inside=[c for c in cd if c<10]; extra=[c for c in Z if c not in inside]
            zc=(inside+extra)[:9]; pool=[c for c in cd if c not in zc][:4]
            final=zc+pool
        else: final=cd
        out.append((ao[k]['sp'] in final, len(final)))
    return out
evalr(build2(), '4头押0头 + 3头拉满0头')
print()
print('对照：上期4头那 345 期单独看')
s=[x for x in rec if H(ao[x['k']-1]['sp'])==4]
h=sum(1 for x in s if x['hit']); z=sum(1 for x in s if ao[x['k']]['sp'] in Z)
print(f'  期数{len(s)}  原13码命中{100*h/len(s):.2f}% 每期{(47*h-13*len(s))/len(s):+.2f}  0头9码命中{100*z/len(s):.2f}% 每期{47*z/len(s)-9:+.2f}  当期0头开出率{100*z/len(s):.2f}% 保本19.15%')
