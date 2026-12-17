import json
from collections import Counter, defaultdict
ao=[x for x in json.load(open('ao_draws.json')) if x['sp']]
N=len(ao)
HEAD={0:list(range(1,10)), 1:list(range(10,20)), 2:list(range(20,30)), 3:list(range(30,40)), 4:list(range(40,50))}
def H(v): return v//10

# walk-forward: 用之前全部数据，按上期澳头 a 选本期最热头
lo, hi = 800, 2400
rec=[]
for k in range(lo, hi):
    tr=ao[:k]
    # 上期头 -> 本期头
    M=[[0]*5 for _ in range(5)]
    for i in range(1,len(tr)):
        M[H(tr[i-1]['sp'])][H(tr[i]['sp'])]+=1
    a=H(tr[k-1]['sp'])
    if sum(M[a])<50:   # 样本不足则用全局头分布
        glob=Counter(H(x['sp']) for x in tr)
        pick=[glob.most_common(1)[0][0]]
    else:
        pick=[max(range(5), key=lambda b: M[a][b])]
    codes=set()
    for hh in pick: codes |= set(HEAD[hh])
    hit = ao[k]['sp'] in codes
    rec.append((hit, len(codes), a, pick[0], ao[k]['sp']))

n=len(rec); h=sum(r[0] for r in rec); K=sum(r[1] for r in rec)
net=h*47-K
cur=0;lng=0;streak_list=[]
for r in rec:
    if r[0]: cur=0
    else:
        cur+=1; lng=max(lng,cur); streak_list.append(cur)
print('=== 按“上期澳头”选本期最热头，只押这 1 个头（walk-forward %d 期）==='%n)
print(f'  均码 {K/n:.2f}  命中 {100*h/n:.2f}%  保本 {K/n/47*100:.2f}%  净 {net:+d}  每期 {net/n:+.2f}  月 {net/n*30:+.0f}  最长连错 {lng}')
import statistics
print(f'  连错中位 {statistics.median([x for x in streak_list if x>=2]) if any(x>=2 for x in streak_list) else 0:.0f}')
print(f'  选出的头分布: {dict(Counter(r[3] for r in rec))}')
print(f'  上期头分布:   {dict(Counter(r[2] for r in rec))}')
print()
byprev=defaultdict(list)
for r in rec: byprev[r[2]].append(r)
print('  按上期头拆开:')
for a in range(5):
    s=byprev[a]
    if not s: continue
    hh=sum(x[0] for x in s); kk=sum(x[1] for x in s)
    print(f'    上期{a}头 {len(s):4d}期 押{s[0][3]}头 命中 {100*hh/len(s):5.2f}% 保本 {kk/len(s)/47*100:5.2f}% 每期 {(47*hh-kk)/len(s):+.2f}')
print()

# 固定反例：无条件只押 0 头
print('=== 对照：无条件只押 0 头（01-09，9 码）全库 ===')
c0=set(range(1,10)); h0=sum(1 for x in ao if x['sp'] in c0)
print(f'  {N} 期 命中 {100*h0/N:.2f}% 保本 19.15% 每期 {(47*h0-9*N)/N:+.2f}')
print()
print('=== 全库 上期头 -> 本期头 转移中“最优头”的静态收益（含前视，仅供参考）===')
M=[[0]*5 for _ in range(5)]
for i in range(1,N): M[H(ao[i-1]['sp'])][H(ao[i]['sp'])]+=1
for a in range(5):
    tot=sum(M[a]); best=max(range(5), key=lambda b: M[a][b])
    sz=len(HEAD[best]); be=sz/47
    print(f'  上期{a}头 共{tot:4d}期 最优本期{best}头 {100*M[a][best]/tot:5.1f}%  保本{be*100:5.1f}%  每期 {(47*M[a][best]/tot-sz):+.2f}  次优{100*sorted(M[a])[-2]/tot:5.1f}%')
