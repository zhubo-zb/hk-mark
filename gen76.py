import json
from bisect import bisect_left
from collections import defaultdict,Counter
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
SEG=[(1,5),(6,9),(10,14),(15,19),(20,24),(25,29),(30,34),(35,39),(40,44),(45,49)]
def si(c):
    for i,(s,e) in enumerate(SEG):
        if s<=c<=e: return i
    return 9
CNY={'2020':'2020-01-25','2021':'2021-02-12','2022':'2022-02-01','2023':'2023-01-22',
     '2024':'2024-02-10','2025':'2025-01-29','2026':'2026-02-17','2027':'2027-02-06'}
# 农历年生肖（该年 index0 生肖）
ZY={'2020':'鼠','2021':'牛','2022':'虎','2023':'兔','2024':'龙','2025':'蛇','2026':'马','2027':'羊'}
ZX=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']  # 顺
WX={'鼠':'水','牛':'土','虎':'木','兔':'木','龙':'土','蛇':'火','马':'火','羊':'土','猴':'金','鸡':'金','狗':'土','猪':'水'}
def lunar_year(d):
    y=str(int(d[:4]))
    if y in CNY and d>=CNY[y]: return y
    return str(int(y)-1)
def zhi(c,d):
    y=lunar_year(d); base=ZX.index(ZY.get(y,'马'))
    idx=(c-1)%12
    return ZX[(base-idx)%12]
def wx(c,d): return WX[zhi(c,d)]
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]
    for j in range(lo,hi):
        r=ao[j]; rows.append(dict(d=r['date'],p=r['period'],a=r['sp'],sg=si(r['sp']),
            nums=r['nums'],pos=min(j-lo+1,6),hs=h['sp'],hnums=h['nums']))
for k,r in enumerate(rows):
    r['pa']=rows[k-1]['a'] if k>=1 else None
N=len(rows);cut=int(N*.6)
SIG={}
SIG['上期澳生肖']=lambda r:zhi(r['pa'],r['d'])
SIG['上期澳五行']=lambda r:wx(r['pa'],r['d'])
SIG['港彩生肖']=lambda r:zhi(r['hs'],r['d'])
SIG['港彩五行']=lambda r:wx(r['hs'],r['d'])
SIG['上期澳+港生肖']=lambda r:(zhi(r['pa'],r['d']),zhi(r['hs'],r['d']))
SIG['上期澳+港五行']=lambda r:(wx(r['pa'],r['d']),wx(r['hs'],r['d']))
SIG['上期澳头+生肖']=lambda r:(r['pa']//10,zhi(r['pa'],r['d']))
def evaluate(name,fn):
    tab=defaultdict(Counter); tab_v=defaultdict(Counter)
    for k in range(30,N):
        v=fn(rows[k]); (tab if k<cut else tab_v)[v][rows[k]['sg']]+=1
    good=tot=0; grp=0
    for v,cnt in tab.items():
        if cnt.total()<25 or tab_v[v].total()<10: continue
        cold=min(range(10),key=lambda s:cnt[s]); tv=tab_v[v]
        good+=tv.total()-tv[cold]; tot+=tv.total(); grp+=1
    if tot<300: return None
    return (name,grp,100.0*good/tot)
res=[r for r in (evaluate(n,f) for n,f in SIG.items()) if r]
print('生肖/五行信号 → 最冷段排除准确率（基线90%）')
for n,g,acc in sorted(res,key=lambda x:-x[2]): print('%-18s 格%2d  %6.2f%%'%(n,g,acc))
# 生肖层面：下期生肖预测
print('\n生肖层面：下期特码生肖 vs 上期澳/港生肖 同肖率 vs 基线8.33%(1/12)')
def same_rate(key):
    c=t=0
    for k in range(30,N):
        r=rows[k]
        a=zhi(r['a'],r['d']); b=zhi(key(r),r['d'])
        c+= (a==b); t+=1
    return 100.0*c/t
print(' 上期澳同肖 %.2f%%'%same_rate(lambda r:r['pa']))
print(' 港彩同肖  %.2f%%'%same_rate(lambda r:r['hs']))
# 冲肖（相隔6）
def clash_rate(key):
    c=t=0
    for k in range(30,N):
        r=rows[k]; a=ZX.index(zhi(r['a'],r['d'])); b=ZX.index(zhi(key(r),r['d']))
        c+=((a-b)%12==6); t+=1
    return 100.0*c/t
print(' 上期澳冲肖 %.2f%%（随机8.33）'%clash_rate(lambda r:r['pa']))
print(' 港彩冲肖  %.2f%%'%clash_rate(lambda r:r['hs']))
