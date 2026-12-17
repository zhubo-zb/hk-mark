import json
from collections import Counter
al=[x for x in json.load(open('ao_draws.json')) if x['sp']]
rec={r['k']:r['cd'] for r in json.load(open('stat13.json'))['rec']}
M={int(k):v for k,v in json.load(open('mat365.json')).items()}
# 该站 2026 马年五行表（已确认 40 个号 + 按成对规律补齐 9 个）
SITE={1:'水',2:'火',3:'火',4:'金',5:'金',6:'土',7:'水',8:'水',9:'木',10:'火',11:'水',
      12:'金',13:'金',14:'水',15:'水',16:'木',17:'木',18:'火',19:'火',20:'土',21:'土',
      22:'木',23:'水',24:'木',25:'木',26:'金',27:'金',28:'土',29:'火',30:'水',31:'水',
      32:'火',33:'土',34:'金',35:'金',36:'土',37:'土',38:'木',39:'木',40:'火',41:'火',
      42:'金',43:'金',44:'木',45:'水',46:'木',47:'木',48:'土',49:'火'}
print('五行表大小', dict(Counter(SITE.values())), '总计', len(SITE))
RED={1,2,7,8,12,13,18,19,23,24,29,30,34,35,40,45,46}
BLU={3,4,9,10,14,15,20,25,26,31,36,37,41,42,47,48}
GRN={5,6,11,16,17,21,22,27,28,32,33,38,39,43,44,49}
def col(n): return '红' if n in RED else ('蓝' if n in BLU else '绿')
ao={int(x['period']):x['sp'] for x in al if x['date'].startswith('2026')}
ks=[k for k in range(1,349) if k in M and k in ao]
print('期数', len(ks))
n=len(ks)
print()
print('=== 直接“押它给的那一项”（把它的杀当方向）===')
for name,f in (('押它给的波(16-17码)', lambda h,co: [x for x in range(1,50) if col(x)==co]),
               ('押它给的行(9-10码)',  lambda h,co: [x for x in range(1,50) if SITE[x]==h]),
               ('押 行∩波(2-3码)',    lambda h,co: [x for x in range(1,50) if SITE[x]==h and col(x)==co]),
               ('押 行∪波 的补集',     lambda h,co: [x for x in range(1,50) if SITE[x]!=h and col(x)!=co])):
    tot=0; hit=0
    for k in ks:
        h,co=M[k]; g=f(h,co); tot+=len(g); hit+=(ao[k] in g)
    K=tot/n
    print(f'  {name:18s} 均{K:5.2f}码 命中{100*hit/n:5.2f}% 保本{K/47*100:5.2f}% 每期{47*hit/n-K:+.2f} 净{47*hit-tot:+.0f}')
print()
print('=== 从它剩下的池子(行∪波之外)里选 13 码：三种选法 ===')
def pool_of(k):
    h,co=M[k]
    return [x for x in range(1,50) if SITE[x]!=h and col(x)!=co]
# walk-forward：只用此前数据排名
for name,rule in (('按历史热度取13', 'hot'), ('取0头优先+热度补足', 'zero')):
    tot=0; hit=0; cnt=0; cur=0; lng=0
    hist=Counter()
    k0=ks[0]
    for k in ks:
        p=pool_of(k)
        if name=='按历史热度取13':
            g=sorted(p, key=lambda x:(-hist[x], x))[:13]
        else:
            z=[x for x in p if x<=9]
            rest=sorted([x for x in p if x>9], key=lambda x:(-hist[x], x))
            g=(z+rest)[:13]
        tot+=len(g); cnt+=1
        if ao[k] in g:
            hit+=1; cur=0
        else:
            cur+=1; lng=max(lng,cur)
        hist[ao[k]]+=1
    K=tot/cnt
    print(f'  {name:16s} 均{K:5.2f}码 命中{100*hit/cnt:5.2f}% 保本{K/47*100:5.2f}% 每期{47*hit/cnt-K:+.2f} 连错{lng}')
print()
print('=== 参照法：它杀的行/波 -> 决定“往哪几个行/波里押”，13 码 ===')
for name,f in (
  ('排除它杀的行+波后取热度(13)', lambda k,p: p),
  ('在它杀的行∩波附近取(选了它杀的)', None),
):
    pass
# 第三种：13 码里保留“不在它杀的行波里”的，再从池外补到13
tot=0;hit=0;cnt=0
for k in ks:
    i=[i for i,x in enumerate(al) if int(x['period'])==k and x['date'].startswith('2026')][0]
    c=rec.get(i)
    if not c: continue
    h,co=M[k]; p=pool_of(k)
    g=[x for x in c if x in p]
    extra=[x for x in p if x not in g]
    g=g+extra[:13-len(g)]
    tot+=len(g); cnt+=1; hit+=(ao[k] in g)
K=tot/cnt
print(f'  原13码∩池 + 补足到13   均{K:.2f}码 命中{100*hit/cnt:.2f}% 保本{K/47*100:.2f}% 每期{47*hit/cnt-K:+.2f}')
print()
print('=== 参照法：把它杀的行波“反着用”——只押它杀的行∩波 3 码，加上原13码里0头 ===')
tot=0;hit=0;cnt=0
for k in ks:
    h,co=M[k]
    g=[x for x in range(1,50) if SITE[x]==h and col(x)==co]+[x for x in range(1,10)]
    g=list(dict.fromkeys(g))
    tot+=len(g); cnt+=1; hit+=(ao[k] in g)
K=tot/cnt
print(f'  0头9码 + 行∩波  均{K:.2f}码 命中{100*hit/cnt:.2f}% 保本{K/47*100:.2f}% 每期{47*hit/cnt-K:+.2f}')
