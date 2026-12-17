import json
rows=json.load(open('full_rows.json'))
def hd(n): return 0 if n<10 else n//10
def rt(n):
    t=n%10
    return 147 if t in (1,4,7) else (258 if t in (2,5,8) else 369)
win={};order=[]
for i in range(len(rows)):
    d=rows[i]['hkd']
    if d not in win: win[d]=[];order.append(d)
    win[d].append(i)
order.sort()
P={'A9 01-09':list(range(1,10)),
   'B6 去147尾 02 03 05 06 08 09':[2,3,5,6,8,9],
   'C10 0+4头补集':[2,3,5,6,8,9,42,45,46,48],
   'D19 0+4头全':list(range(1,10))+list(range(41,50))}
for k,p in P.items():
    rs=[]
    for d in order:
        i=win[d][0];hk=rows[i]['hksp']
        if hd(hk)!=1: continue
        rs.append((rows[i]['sp'],rows[i]['hkr'] if 'hkr' in rows[i] else rt(hk)))
    n=len(rs);h=sum(1 for s,_ in rs if s in p)
    print('%-32s n=%d 中=%d 命中%.2f%% 保本%.2f%% 每期净%+.2f 月净%+.0f'%(k,n,h,h*100.0/n,len(p)*100.0/47,(47*h/n-len(p)),(47*h-len(p)*n)/82.0))
    # 分港特尾 147/258 vs 369
    for lab,f in [('港尾147/258',lambda r:r[1] in (147,258)),('港尾0369',lambda r:r[1]==369)]:
        sub=[s for s,_ in rs if f((0,_))]
        sub=[s for s,r in rs if f((0,r))]
        if sub:
            nn=len(sub);hh=sum(1 for s in sub if s in p)
            print('    %-14s n=%d 命中%.2f%%'%(lab,nn,hh*100.0/nn))
