import json, math, datetime
from collections import defaultdict
exec(open('gen228.py').read().split("if __name__")[0])

def seg_of(c):
    for i,(a,b) in enumerate(SEG):
        if a<=c<=b: return i

def chi_test(vals, labels):
    M=defaultdict(int)
    for v,s in zip(vals,labels): M[(v,s)]+=1
    rows=defaultdict(int); cols=defaultdict(int)
    for (v,s),c in M.items(): rows[v]+=c; cols[s]+=c
    n=len(labels); k=len(rows)
    chi=0; used=0
    for v in rows:
        for s in range(10):
            e=rows[v]*cols.get(s,0)/n
            if e>=1: chi+=(M.get((v,s),0)-e)**2/e; used+=1
    df=(k-1)*9
    return chi, df, n

V={
 '港尾': [r['hs']%10 for r in recs],
 '星期': [datetime.date.fromisoformat(r['d']).weekday() for r in recs],
 '公历月': [int(r['d'][5:7]) for r in recs],
 '期号个位': [r['p']%10 for r in recs],
 '期号十位': [(r['p']//10)%10 for r in recs],
 '港特生肖': [ns['zhi'](r['hs'], r['d']) for r in recs],
}
segs=[seg_of(r['a']) for r in recs]
for name,vals in V.items():
    chi,df,n=chi_test(vals,segs)
    crit=df+2.2*math.sqrt(2*df)
    print('%-8s 卡方 %.1f  df %d  临界(≈5%%) %.1f  %s'%(name,chi,df,crit,'显著' if chi>crit else '不显著'))
