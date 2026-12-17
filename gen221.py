import json
from collections import Counter, defaultdict
exec(open('gen219.py').read().split("recs.reverse()")[0])
recs.reverse()

def seg_of(c):
    for i,(a,b) in enumerate(SEG):
        if a<=c<=b: return i

def calc_full(v):
    out=[];cur_s=0
    for r in recs:
        bs,sel,_=pick_v(r['pos'], r['hs']//10, r['hs']%10, v)
        pool=set(codes(sel))
        cd = rescue_v(r, base13_v(r,v), 3+cur_s) if cur_s>=2 else out13_v(r,v)
        hit = r['a'] in cd
        out.append(dict(r=r,sel=sel,pool=pool,cd=set(cd),hit=hit,rescue=cur_s>=2))
        cur_s=0 if hit else cur_s+1
    return out

R_=calc_full('swap')
type_lab={}
cnt=Counter(); pos_c=defaultdict(Counter); res_c=defaultdict(Counter)
rank_in_R=Counter(); rank_in_CR=Counter()
segmiss=Counter()
for x in R_:
    if x['hit']: cnt['中']+=1; continue
    r=x['r']; a=r['a']
    if a in x['pool']: k='段内被剪'
    else: k='段外'
    cnt[k]+=1
    tag=('救援' if x['rescue'] else '13码')
    res_c[tag][k]+=1
    pos_c[r['pos']][k]+=1
    if k=='段外':
        s=seg_of(a); order=sorted(range(10),key=lambda i:-R[r['hs']//10][i])
        rank_in_R[order.index(s)+1]+=1
        segmiss[s]+=1
    else:
        pl=sorted(x['pool'],key=lambda c:-CR[r['pos']][c])
        rank_in_CR[pl.index(a)+1]+=1
print('总体',dict(cnt),'总%',len(R_))
print()
for t in ('13码','救援'): print(t, dict(res_c[t]))
print()
for p in range(1,7): print('pos%d'%p, dict(pos_c[p]))
print()
print('段外时 该段在R[g]的排名:', dict(sorted(rank_in_R.items())))
print('段外时 命中码所属段分布:', {NM[k]:v for k,v in sorted(segmiss.items())})
print('段内被剪时 在CR排名:', dict(sorted(rank_in_CR.items())))
