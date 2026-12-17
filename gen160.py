import json
from collections import Counter, defaultdict
ao = json.load(open('ao_draws.json')); N = len(ao)
SZ = {0:4,1:5,2:5,3:5,4:5,5:5,6:5,7:5,8:5,9:5}

def wf_tail(mode='above', topn=2, lo=800, hi=2400):
    rec = []
    for k in range(max(200,lo-1), hi):
        if k < lo:
            continue
        tr = ao[:k]
        c = Counter(x['sp']%10 for x in tr)
        n = len(tr)
        rate = {t: c[t]/n for t in range(10)}
        be = {t: SZ[t]/47 for t in range(10)}
        if mode == 'above':
            pick = [t for t in range(10) if rate[t] > be[t]]
        else:
            pick = sorted(range(10), key=lambda t: -(rate[t]-be[t]))[:topn]
        if not pick: pick = sorted(range(10), key=lambda t: -(rate[t]-be[t]))[:1]
        codes = set()
        for t in pick:
            for c0 in range(1,50):
                if c0%10 == t: codes.add(c0)
        rec.append((1 if ao[k]['sp'] in codes else 0, len(codes), pick))
    return rec

print('=== 押“历史开出率高于保本线”的尾（walk-forward，逐期用之前全部数据）===')
rec = wf_tail('above')
n=len(rec); h=sum(r[0] for r in rec); K=sum(r[1] for r in rec)
net = h*47 - K
cur=0;lng=0
for r in rec:
    cur = 0 if r[0] else cur+1; lng=max(lng,cur)
print(f'  {n} 期  均码 {K/n:.2f}  命中 {100*h/n:.2f}%  保本 {K/n/47*100:.2f}%  净 {net:+d}  每期 {net/n:+.2f}  月 {net/n*30:+.0f}  最长连错 {lng}')
pickdist = Counter(tuple(r[2]) for r in rec)
print('  选的尾组合出现次数:', {k:v for k,v in pickdist.most_common(6)})
print()
print('=== 押历史最热 2 个尾（walk-forward）===')
rec2 = wf_tail('top', topn=2)
n2=len(rec2); h2=sum(r[0] for r in rec2); K2=sum(r[1] for r in rec2); net2=h2*47-K2
cur=0;lng2=0
for r in rec2:
    cur=0 if r[0] else cur+1; lng2=max(lng2,cur)
print(f'  {n2} 期  均码 {K2/n2:.2f}  命中 {100*h2/n2:.2f}%  保本 {K2/n2/47*100:.2f}%  净 {net2:+d}  每期 {net2/n2:+.2f}  最长连错 {lng2}')
print()
print('=== 固定押尾 9 + 尾 6（10 码，全库 2463 期，含前视，仅参考）===')
codes = set(c for c in range(1,50) if c%10 in (9,6))
h3 = sum(1 for x in ao if x['sp'] in codes)
print(f'  {N} 期  命中 {100*h3/N:.2f}%  保本 {len(codes)/47*100:.2f}%  每期 {(47*h3-len(codes)*N)/N:+.2f}')
print()
print('=== 每 400 期滚动：尾热度是否延续 ===')
for i in range(0, N-400, 400):
    tr = ao[max(0,i-400):i]; te = ao[i:i+400]
    if len(tr)<200: continue
    c = Counter(x['sp']%10 for x in tr); n=len(tr)
    hot = sorted(range(10), key=lambda t: -c[t]/n)[:2]
    codes = set(x for x in range(1,50) if x%10 in hot)
    hh = sum(1 for x in te if x['sp'] in codes)
    print(f'  训练 {tr[0]["date"]}~{tr[-1]["date"]} 热尾 {hot}  -> 测试 {te[0]["date"]}~{te[-1]["date"]} 命中 {100*hh/len(te):.2f}% (保本 {len(codes)/47*100:.2f}%)')
