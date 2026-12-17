import json
from collections import Counter, defaultdict
rows = json.load(open('ao_draws.json')); N = len(rows)
SEG = [(1,5),(6,9),(10,14),(15,19),(20,24),(25,29),(30,34),(35,39),(40,44),(45,49)]
SZ = [b-a+1 for a,b in SEG]
def sec(c):
    for i,(a,b) in enumerate(SEG):
        if a<=c<=b: return i
    return 9

def run(train_upto, lo, hi, mode='above', topn=3, min_obs=200):
    cnt = Counter(); tot = 0
    for k in range(train_upto):
        cnt[sec(rows[k]['sp'])] += 1; tot += 1
    rate = {i: (cnt[i]/tot if tot else 0) for i in range(10)}
    be = {i: SZ[i]/47 for i in range(10)}
    if mode == 'above':
        pick = [i for i in range(10) if tot>=min_obs and rate[i] > be[i]]
    else:
        pick = sorted(range(10), key=lambda i: -(rate[i]-be[i]))[:topn]
    if not pick: pick = sorted(range(10), key=lambda i: -(rate[i]-be[i]))[:1]
    codes = set()
    for i in pick: codes |= set(range(SEG[i][0], SEG[i][1]+1))
    rec = []
    for k in range(lo, hi):
        rec.append(1 if rows[k]['sp'] in codes else 0)
    h = sum(rec); K = len(codes); n = len(rec)
    net = h*47 - K*n
    cur = 0; lng = 0
    for x in rec:
        cur = 0 if x else cur+1; lng = max(lng, cur)
    return dict(pick=pick, K=K, n=n, h=h, hr=100*h/n, be=K/47*100, net=net, per=net/n, lng=lng, rec=rec)

print('=== 只押“历史开出率超过保本线”的段（walk-forward）===')
print(' 训练到  测区           选的段                     码数 命中   保本   每期   最长连错')
tot_net = 0; tot_n = 0; tot_h = 0; tot_k = 0
allrec = []
for start in (800,1000,1200,1400,1600,1800,2000,2200):
    end = min(start+200,N)
    r = run(start, start, end, mode='above')
    segs = ','.join(f'{SEG[i][0]}-{SEG[i][1]}' for i in r['pick'])
    print(f'  {start:4d}  {rows[start]["date"]}~{rows[end-1]["date"]}  {segs:26s} {r["K"]:2d}  {r["hr"]:5.2f}% {r["be"]:5.2f}%  {r["per"]:+5.2f}  {r["lng"]:3d}')
    tot_net += r['net']; tot_n += r['n']; tot_h += r['h']; tot_k += r['K']*r['n']
    allrec += r['rec']
print()
print(f'合计 {tot_n} 期  均码 {tot_k/tot_n:.2f}  命中 {100*tot_h/tot_n:.2f}%  保本 {tot_k/tot_n/47*100:.2f}%  净 {tot_net:+d}  每期 {tot_net/tot_n:+.2f}  月 {(tot_net/tot_n)*30:+.0f}')
cur = 0; lng = 0
for x in allrec:
    cur = 0 if x else cur+1; lng = max(lng, cur)
print(f'最长连错 {lng} 期')
print()
print('=== 对照：固定押 top3 热段（walk-forward）===')
tn = 0; th = 0; tk = 0; tnet = 0
for start in (800,1000,1200,1400,1600,1800,2000,2200):
    end = min(start+200,N)
    r = run(start, start, end, mode='top', topn=3)
    segs = ','.join(f'{SEG[i][0]}-{SEG[i][1]}' for i in r['pick'])
    print(f'  {start:4d}  {segs:26s} {r["K"]:2d}码  命中{r["hr"]:5.2f}%  保本{r["be"]:5.2f}%  每期{r["per"]:+5.2f}  最长{r["lng"]}')
    tn += r['n']; th += r['h']; tk += r['K']*r['n']; tnet += r['net']
print(f'  合计 {tn} 期 均码{tk/tn:.2f} 命中{100*th/tn:.2f}% 净{tnet:+d} 每期{tnet/tn:+.2f}')
