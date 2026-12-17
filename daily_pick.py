import json,subprocess,os,sys,time
from bisect import bisect_left,bisect_right
UA='Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120.0 Mobile Safari/537.36'
API='https://cdnravac.99900cc.app:5222/api/record/list?lotteryType=%s&pageSize=100&pageNum=1'
def fetch(lt):
    try:
        raw=subprocess.run(['curl','-k','-s','-m','25','-H','User-Agent: '+UA,API%lt],capture_output=True,text=True).stdout
        return json.loads(raw).get('rows') or []
    except Exception as e:
        return []
def upd(fn,lt):
    old=json.load(open(fn)); have={(r['date'],r['period']) for r in old}
    hi={id(r):r for r in old}
    rows=fetch(lt); new=[]
    for r in rows:
        d=r['lotteryDate'];p=int(r['period'])
        if (d,p) in have: continue
        new.append(dict(period=p,date=d,sp=int(r['ns']),nums=[int(r['n%d'%i]) for i in range(1,7)]))
    if new:
        old.extend(new); old.sort(key=lambda x:(x['date'],x['period']))
        json.dump(old,open(fn,'w'),ensure_ascii=False)
    return old,len(new)
ao,na=upd('ao_draws.json','2'); hk,nh=upd('hk_draws.json','1')
SEG=[(1,5),(6,9),(10,14),(15,19),(20,24),(25,29),(30,34),(35,39),(40,44),(45,49)]
SZ=[5,4,5,5,5,5,5,5,5,5]
NM=['01-05','06-09','10-14','15-19','20-24','25-29','30-34','35-39','40-44','45-49']
PJ={1:[0,2,3,9],2:[0,1,7,9],3:[0,4,5,7],4:[1,2,3,8],5:[2,3,4,9],6:[0,4,6,7]}
R={0:[12.4,7.6,9.3,12.8,11.7,7.2,8.6,11.4,9.0,10.0],
   1:[11.8,10.0,10.0,10.7,10.9,9.7,10.9,10.4,6.2,9.5],
   2:[10.2,9.1,9.9,8.8,10.6,9.1,10.9,12.0,6.9,12.4],
   3:[9.5,11.4,10.0,7.3,6.8,9.5,9.1,11.8,11.8,12.7],
   4:[13.3,11.4,9.2,8.1,7.4,8.1,9.6,10.7,10.3,11.8]}
POSPOOL={1:[1,9,7,6],2:[0,1,7,9],3:[0,4,1,5],4:[3,2,0,6],5:[2,8,9,3],6:[7,4,0,6]}
def pick(pos,g,gw=None):
    if pos<=3 and gw is not None and g>=3 and gw<=4:
        return [0,1,8,9],[0,1,8,9],['SPECIAL']
    if pos>=5:
        pp=list(POSPOOL[pos]); return pp,pp,['POOL']
    base=list(PJ.get(pos,6)); low=min(base,key=lambda i:R[g][i]); top1=max(range(10),key=lambda i:R[g][i])
    if top1 in base: return base,base,[]
    return base,[top1 if i==low else i for i in base],[[NM[top1],NM[low]]]
def codes(sel): return sorted(sum([list(range(SEG[i][0],SEG[i][1]+1)) for i in sel],[]))
CR={int(k):{int(c):v for c,v in d.items()} for k,d in json.load(open('p_cr.json')).items()}
KEEP=13
def trim(pos,cd):
    if len(cd)<=KEEP: return cd
    return sorted(cd,key=lambda c:-CR[pos][c])[:KEEP]

# ---------- 生肖 ----------
CNY={'2020':'2020-01-25','2021':'2021-02-12','2022':'2022-02-01','2023':'2023-01-22',
     '2024':'2024-02-10','2025':'2025-01-29','2026':'2026-02-17','2027':'2027-02-06'}
ZY={'2020':'鼠','2021':'牛','2022':'虎','2023':'兔','2024':'龙','2025':'蛇','2026':'马','2027':'羊'}
ZX=['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
def zhi(c,d):
    y=str(int(d[:4]))
    if not (y in CNY and d>=CNY[y]): y=str(int(y)-1)
    return ZX[(ZX.index(ZY.get(y,'马'))-(c-1)%12)%12]
def SGIDX(c):
    for i,(s,e) in enumerate(SEG):
        if s<=c<=e: return i
    return 9

# ---------- 全量行 ----------
aod=[r['date'] for r in ao]; hkd=[r['date'] for r in hk]
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]
    for j in range(lo,hi):
        r=ao[j]
        rows.append(dict(d=r['date'],a=r['sp'],pos=min(j-lo+1,6),hs=h['sp'],sg=SGIDX(r['sp']),pa=None))
for k in range(1,len(rows)): rows[k]['pa']=rows[k-1]['a']
N=len(rows); cut=int(N*.6)
TOPS={'Z':{},'HK':{},'TX':{}}
for kind,keyfn in (('Z',lambda r:(zhi(r['pa'],r['d']) if r['pa'] else '-',r['pos'])),
                   ('HK',lambda r:r['hs']),
                   ('TX',lambda r:(r['hs']//10,r['hs']%10))):
    from collections import Counter,defaultdict
    tab=defaultdict(Counter)
    for r in rows[:cut]: tab[keyfn(r)][r['sg']]+=1
    TOPS[kind]={v:[s for s,_ in c.most_common()] for v,c in tab.items() if c.total()>=30}
RSL={'Z':5,'HK':2}   # 生肖×位置取5段、港特取2段（港头×尾实测增量为0，已去掉）

def base13(r):
    bs,sel,_=pick(r['pos'],r['hs']//10,r['hs']%10)
    return trim(r['pos'],codes(sel))
def out13(r):
    # 11 个主段最优码 + 2 个跨段保险码（池外 CR 最高），防段漂移
    pool=sorted(base13(r))
    cd=sorted(pool,key=lambda c:-CR[r['pos']][c])[:11]
    out=sorted([c for c in range(1,50) if c not in pool],key=lambda c:-CR[r['pos']][c])
    return sorted(cd+out[:2])
def rescue(r,cd,nz=None):
    # 连错越深补段越多：nz = 3 + 当前连错期数
    p=set(cd)
    keys={'Z':(zhi(r['pa'],r['d']) if r['pa'] else '-',r['pos']),'HK':r['hs']}
    for kind in ('Z','HK'):
        nk=RSL['HK'] if kind=='HK' else (nz if nz is not None else RSL['Z'])
        for s in TOPS[kind].get(keys[kind],[])[:nk]:
            seg=set(range(SEG[s][0],SEG[s][1]+1))
            if not (seg & p): p|=seg
    return sorted(p)

# ---------- 全量回测（含救援） ----------
hits=[]
streak=0; mx=0; c6=0; cur=0
for r in rows:
    cd=rescue(r,base13(r),3+streak) if streak>=2 else out13(r)
    hit=r['a'] in cd
    hits.append((hit,len(cd)))
    if not hit:
        cur+=1; mx=max(mx,cur)
    else:
        if cur>=6: c6+=1
        cur=0
    streak=streak+1 if not hit else 0
if cur>=6: c6+=1
amount=sum(c for _,c in hits); ok=sum(1 for h,_ in hits if h)
def month_net(seq):
    from collections import defaultdict
    m=defaultdict(lambda:[0,0])
    for k,(h,c) in enumerate(seq):
        key=rows[k]['d'][:7]; m[key][1]+=c
        if h: m[key][0]+=1
    return [v[0]*47-v[1] for v in m.values()]
nets=month_net(hits)
net_all=ok*47-amount
cur_streak=streak

# ---------- 当期 ----------
lastpos=len(ao)-bisect_left(aod,hk[-1]['date'])
lastpos=min(max(lastpos,1),6)
g=hk[-1]['sp']//10; gw0=hk[-1]['sp']%10
nxt=min(len(ao)-bisect_left(aod,hk[-1]['date'])+1,6)
today=ao[-1]['date']
def currow(k):
    r=dict(d=today,pos=k,hs=hk[-1]['sp'],pa=ao[-1]['sp'])
    used = cur_streak>=2
    cd=rescue(r,base13(r),3+cur_streak) if used else out13(r)
    return r,cd,used
rowsn=[]
for k in range(nxt,7):
    r,cd,used=currow(k)
    bs,sel,rep=pick(k,g,gw0)
    rowsn.append(dict(pos=k,base=[NM[i] for i in bs],sel=[NM[i] for i in sel],k=len(cd),
                      codes=' '.join('%02d'%c for c in cd),rep=rep,rescue=used))
B=[]
for j in range(len(ao)-1,max(len(ao)-1-12,-1),-1):
    r=ao[j]; i=bisect_right(hkd,r['date'])-1
    if i<0: continue
    lo=bisect_left(aod,hkd[i]); pos=min(j-lo+1,6); gg=hk[i]['sp']//10
    bs,sel,_=pick(pos,gg,hk[i]['sp']%10); cd=trim(pos,codes(sel))
    B.append(dict(d=r['date'],p=r['period'],pos=pos,g=gg,sel=[NM[k] for k in sel],k=len(cd),a=r['sp'],hit=r['sp'] in cd))
print('澳彩新增%d 港彩新增%d'%(na,nh))
print('最新 澳',ao[-1]['date'],ao[-1]['period'],'特',ao[-1]['sp'],'| 港',hk[-1]['date'],hk[-1]['period'],'特',hk[-1]['sp'])
print('港头',g,'下一期 pos',nxt,'当前连错',cur_streak,'救援',cur_streak>=2)
for r in rowsn:
    reap=r['rep'][0] if r['rep'] else None
    tag='小尾+大头特例' if reap=='SPECIAL' else ('插%s换%s'%(reap[0],reap[1]) if reap else '-')
    print('  pos%d %d码 %s   %s%s'%(r['pos'],r['k'],r['codes'],tag,'  [连错救援]' if r['rescue'] else ''))
print('全量 %d期 中%d 命中%.2f%% 均码%.2f 净%+d 月净%+.0f 月赚%d/%d 最长连错%d 连错≥6共%d次'%(
    N,ok,100.0*ok/N,amount/N,net_all,sum(nets)/len(nets),sum(1 for x in nets if x>0),len(nets),mx,c6))
json.dump(dict(ao_len=len(ao),hk_len=len(hk),ao_last=ao[-1],hk_last=hk[-1],g=g,pos=nxt,rows=rowsn,back=B,
               stat=dict(n=N,ok=ok,hit=100.0*ok/N,avg=amount/N,net=net_all,mn=sum(nets)/len(nets),
                         mwin=sum(1 for x in nets if x>0),mtot=len(nets),mx=mx,c6=c6,streak=cur_streak)),
          open('p_pick.json','w'),ensure_ascii=False,default=int)
