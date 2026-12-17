import json
from bisect import bisect_left
from collections import defaultdict,Counter
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
aod=[r['date'] for r in ao]
SEG=[(1,5),(6,9),(10,14),(15,19),(20,24),(25,29),(30,34),(35,39),(40,44),(45,49)]
PJ={1:[0,2,3,9],2:[0,1,7,9],3:[0,4,5,7],4:[1,2,3,8],5:[2,3,4,9],6:[0,4,6,7]}
R={0:[12.4,7.6,9.3,12.8,11.7,7.2,8.6,11.4,9.0,10.0],1:[11.8,10.0,10.0,10.7,10.9,9.7,10.9,10.4,6.2,9.5],
   2:[10.2,9.1,9.9,8.8,10.6,9.1,10.9,12.0,6.9,12.4],3:[9.5,11.4,10.0,7.3,6.8,9.5,9.1,11.8,11.8,12.7],
   4:[13.3,11.4,9.2,8.1,7.4,8.1,9.6,10.7,10.3,11.8]}
POSPOOL={1:[1,9,7,6],2:[0,1,7,9],3:[0,4,1,5],4:[3,2,0,6],5:[2,8,9,3],6:[7,4,0,6]}
rows=[]
for i in range(len(hk)):
    lo=bisect_left(aod,hk[i]['date']); hi=bisect_left(aod,hk[i+1]['date']) if i+1<len(hk) else len(ao)
    h=hk[i]['sp']
    for j in range(lo,hi): rows.append(dict(d=ao[j]['date'],p=ao[j]['period'],a=ao[j]['sp'],gh=h//10,gw=h%10,pos=min(j-lo+1,6)))
N=len(rows); cut=int(N*.6); tr=rows[:cut]
CELLN=Counter((r['gh'],r['pos']) for r in tr)
CR={p:{c:sum(1 for r in tr if r['pos']==p and r['a']==c)/max(sum(1 for r in tr if r['pos']==p),1) for c in range(1,50)} for p in range(1,7)}
def cd(sel): return sorted(sum([list(range(SEG[i][0],SEG[i][1]+1)) for i in sel],[]))
def base(r):
    if r['pos']<=3 and r['gh']>=3 and r['gw']<=4: return set(range(1,10))|set(range(40,50))
    if r['pos']>=5: return set(cd(POSPOOL[r['pos']]))
    if CELLN[(r['gh'],r['pos'])]>=20:
        b=list(PJ[r['pos']]); low=min(b,key=lambda i:R[r['gh']][i]); t=max(range(10),key=lambda i:R[r['gh']][i])
        return set(cd(b if t in b else [t if i==low else i for i in b]))
    return set(cd(POSPOOL[r['pos']]))
out=[]
for r in rows:
    pool=sorted(sorted(base(r),key=lambda c:-CR[r['pos']][c])[:13])
    out.append(dict(d=r['d'],p=r['p'],pos=r['pos'],g=r['gh'],a=r['a'],codes=pool,hit=r['a'] in pool))
n=len(out); h=sum(1 for o in out if o['hit']); cost=sum(len(o['codes']) for o in out)
m=defaultdict(lambda:[0,0,0])
for o in out:
    k=o['d'][:7]; m[k][1]+=1; m[k][2]+=len(o['codes'])
    if o['hit']: m[k][0]+=1
nets=[v[0]*47-v[2] for v in m.values()]
mx=0;cur=0
for o in out:
    if not o['hit']: cur+=1; mx=max(mx,cur)
    else: cur=0
KPI=dict(n=n,h=h,hr=100.0*h/n,cost=cost/ n,be=100.0*cost/n/47,per=(h*47-cost)/n,
         mn=sum(nets)/len(nets),win=sum(1 for x in nets if x>0),months=len(nets),mx=mx,last=out[-1])
tbl=''.join('<tr><td>%s</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td class="%s">%+d</td></tr>'%(
    k,v[1],v[0],v[1]-v[0],v[2],v[0]*47,v[0]*47-v[2],'p' if v[0]*47-v[2]>0 else 'n') for k,v in sorted(m.items()))
det=[]
for o in reversed(out):
    det.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%d头</td><td class="cb">%s</td><td>%02d</td><td class="%s">%s</td></tr>'%(
        o['d'],o['p'],'第%d期'%o['pos'],o['g'],' '.join('%02d'%c for c in o['codes']),o['a'],
        'h' if o['hit'] else 'm','中' if o['hit'] else '未中'))
tpl=open('tpl13.html').read() if __import__('os').path.exists('tpl13.html') else None
html='''<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>13码逐期统计</title><style>
body{margin:0;background:#0d1117;color:#c9d1d9;font:14px/1.5 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif}
.wrap{max-width:1000px;margin:0 auto;padding:16px}
h1{font-size:19px;margin:6px 0 2px;color:#e6edf3}
.sub{color:#8b949e;font-size:12.5px;margin-bottom:14px}
.k{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-bottom:16px}
.kc{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:11px 13px}
.kc b{display:block;font-size:21px;color:#e6edf3;font-weight:600}
.kc span{color:#8b949e;font-size:12px}
.g{color:#3fb950!important}.r{color:#f85149!important}
h2{font-size:14px;color:#8b949e;margin:20px 0 8px;font-weight:500}
table{width:100%;border-collapse:collapse;font-size:12.5px}
th,td{color:#c9d1d9;padding:6px 8px;border-bottom:1px solid #21262d;text-align:right;white-space:nowrap}
th{color:#8b949e;font-weight:500;text-align:right;position:sticky;top:0;background:#0d1117}
td:first-child,th:first-child{text-align:left}
.cb{font-family:ui-monospace,Consolas,monospace;font-size:11.5px;text-align:left;white-space:normal;max-width:340px}
td.h,td.m{text-align:center;font-size:11px}
td.h{color:#f85149}td.m{color:#8b949e}
p.p,td.p{color:#3fb950}p.n,td.n{color:#f85149}
.scroll{max-height:520px;overflow:auto;border:1px solid #21262d;border-radius:10px;background:#0f141b}
.note{color:#8b949e;font-size:12px;margin-top:14px;line-height:1.7}
</style></head><body><div class="wrap">
<h1>13 码逐期统计</h1>
<div class="sub">按位置骨架 + 港头插段 + 小尾大头特例出池，再按「码×位置」训练命中率剪到 13 码；每期都出手</div>
<div class="k">
<div class="kc"><b>'''+('%.2f%%'%KPI['hr'])+'''</b><span>命中率（'''+str(n)+''' 期）</span></div>
<div class="kc"><b>''''''+'%.2f'%KPI['cost']+'''</b><span>平均码数 / 保本 ''"+'%.1f%%'%KPI['be']+'''</span></div>
<div class="kc"><b class="g">'''+('%+d'%KPI['mn'])+'''</b><span>月净均值（注）</span></div>
<div class="kc"><b class="g">'''+('%+.2f'%KPI['per'])+'''</b><span>每期净（注）</span></div>
<div class="kc"><b>'''+str(KPI['mx'])+'''</b><span>最长连错（期）</span></div>
<div class="kc"><b>'''+('%d/%d'%(KPI['win'],KPI['months']))+'''</b><span>盈利月 / 总月</span></div>
</div>
<h2>按月汇总</h2>
<table><tr><th>月份</th><th>期数</th><th>中</th><th>错</th><th>投入</th><th>回收</th><th>净</th></tr>'''+tbl+'''</table>
<h2>逐期明细（最新在上）</h2>
<div class="scroll"><table><tr><th>日期</th><th>期号</th><th>位置</th><th>港头</th><th>13 码</th><th>开奖</th><th>结果</th></tr>'''+''.join(det)+'''</table></div>
<div class="note">口径：命中按特码是否落在 13 码内；回收按特码 47 倍只赔命中 1 码计算；保本线 = 码数 / 47；月净 = 当月回收 − 当月投入。样本 '''+str(n)+''' 期，覆盖 '''+out[0]['d']+''' 至 '''+out[-1]['d']+'''。</div>
</div></body></html>'''
open('13码统计.html','w').write(html)
print('生成 13码统计.html  期数%d 命中%.2f%% 月净%+.0f 连错%d 赚月%d/%d 大小%dKB'%(
    n,100.0*h/n,sum(nets)/len(nets),mx,sum(1 for x in nets if x>0),len(nets),len(html)//1024))
