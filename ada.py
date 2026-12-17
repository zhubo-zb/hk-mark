import json
rows=json.load(open('full_rows.json'))
def hd(n): return 0 if n<10 else n//10
def T(i): return i>0 and hd(rows[i-1]['sp'])==0 and hd(rows[i]['hksp'])==0
idxs=[i for i in range(1,len(rows)) if T(i)]
print('触发次数',len(idxs))
def run(k,minhist):
    hits=0;tot=0;cold=[]
    for pos,i in enumerate(idxs):
        if pos<minhist: continue
        hist=idxs[:pos]
        cnt={x:0 for x in range(1,50)}
        for j in hist: cnt[rows[j]['sp']]+=1
        pool=sorted(range(1,50),key=lambda x:(-cnt[x],x))[:k]
        tot+=1
        ok=rows[i]['sp'] in pool
        hits+=ok
        if not ok: cold.append(rows[i]['d'])
    return tot,hits,cold
for k in (20,25,28,30,33,36,40):
    t,h,c=run(k,15)
    print('k=%d 有效%d次 命中%.2f%% 保本%.1f%% EV%+.1f%%'%(k,t,h*100.0/t,k/47.0*100,(47*h-k*t)/(k*t)*100))
    print('   错期:',' '.join(c))
# 混合：自适应高频 + 147/147 L2 结构
Z26=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
def zoff(y): return ((2026-y)%12+12)%12
def zodiac(n,y): return Z26[(n-1+zoff(y))%12]
def rx(n,y):
    mn=min(m for m in range(1,50) if zodiac(m,y)==zodiac(n,y));t=mn%10
    return '147' if t in (1,4,7) else ('258' if t in (2,5,8) else '0369')
def rt(n):
    t=n%10
    return '147' if t in (1,4,7) else ('258' if t in (2,5,8) else '0369')
def S147(y): return set(m for m in range(1,50) if rx(m,y)=='147')|set(m for m in range(1,50) if rt(m)=='147')|set(m for m in range(1,50) if rx(m,y)=='0369' and rt(m)=='0369')
print('--- 结构池 147/147L2 ---')
t=0;h=0;cc=[]
for i in idxs:
    y=int(rows[i]['hkd'][:4]);p=S147(y);t+=1
    if rows[i]['sp'] in p:h+=1
    else: cc.append(rows[i]['d'])
print('%.2f%% %d码' % (h*100.0/t, len(S147(int(rows[idxs[-1]]['hkd'][:4])))) )
