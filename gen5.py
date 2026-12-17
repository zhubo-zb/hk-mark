import json
from collections import defaultdict
rows=json.load(open('stat_rows.json'))
rows.sort(key=lambda r:(r['d'],int(r['p'])))
Z26=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
def zoff(y): return ((2026-y)%12+12)%12
def zodiac(n,y): return Z26[(n-1+zoff(y))%12]
def road_z(z,y):
    mn=min(n for n in range(1,50) if zodiac(n,y)==z); t=mn%10
    return '147' if t in (1,4,7) else ('258' if t in (2,5,8) else '0369')
def road_x(n,y): return road_z(zodiac(n,y),y)
def road_t(n):
    t=n%10
    return '147' if t in (1,4,7) else ('258' if t in (2,5,8) else '0369')
def hd(n): return 0 if n<10 else n//10
def cs(y,S,T,meth,heads=None):
    xs=set([n for n in range(1,50) if road_x(n,y)==S])
    ts=set([n for n in range(1,50) if road_t(n)==T])
    u=xs&ts if meth=='∩' else xs|ts
    if heads: u=set([x for x in u if hd(x) in heads])
    return u
CFG={'147/147':('∩',(0,4),'0369/0369'),'258/258':('∩',(0,4),'0369/0369'),
 '0369/0369':('∩',(0,4),'147/147'),'147/0369':('∪',(0,4),'258/147'),
 '258/0369':('∪',(2,3),'258/147'),'0369/258':('∪',(0,4),'147/0369'),
 '0369/147':('∪',(0,4),'258/258')}
C={}
for g,(meth,heads,opp) in CFG.items():
    S,T=g.split('/');O=opp.split('/')
    for y in range(2020,2027):
        L1=cs(y,S,T,meth,heads);L2=L1|cs(y,O[0],O[1],'∩',None)
        L3=L2|cs(y,S,T,'∪',None);L4=L3|cs(y,O[0],O[1],'∪',None)
        C[(y,g,0)]=L1;C[(y,g,1)]=L2;C[(y,g,2)]=L3;C[(y,g,3)]=L4
ALL=(0,1,2,3,4)
SCHEMES={
 'A':('少错档  42码全层',{g:(3,ALL) for g in CFG}),
 'C':('平衡档  去1头',{g:(3,(0,2,3,4)) for g in CFG}),
 'B':('当前档  分格选层',{'0369/0369':(3,(0,4)),'0369/147':(3,(0,2,3,4)),'0369/258':(1,(0,4)),
             '147/0369':(1,ALL),'147/147':(3,(0,4)),'258/0369':(1,ALL),'258/258':(2,(0,2,4))}),
 'D':('极简档  9码',{'0369/0369':(1,(0,4)),'0369/147':(1,(0,4)),'0369/258':(0,(0,4)),
             '147/0369':(1,(0,4)),'147/147':(1,(0,4)),'258/0369':(1,(0,4)),'258/258':(1,(0,4))}),
}
def runv(SC):
    out=[]
    for r in rows:
        g=r['g'];y=int(r['d'][:4]);li,hs=SC[g]
        u=set([x for x in C[(y,g,li)] if hd(x) in hs]);k=len(u)
        out.append((r['d'],r['p'],g,li+1,1 if r['sp'] in u else 0,k,sorted(u),r['sp']))
    return out
SCH={}
for key,(nm,SC) in SCHEMES.items():
    o=runv(SC)
    n=len(o);h=sum(x[4] for x in o);t=sum(x[5] for x in o);net=sum(47*x[4]-x[5] for x in o)
    mm=defaultdict(lambda:[0,0,0])
    for d,p,g,L,hit,k,c,sp in o:
        a=mm[d[:7]];a[0]+=1;a[1]+=hit;a[2]+=k
    full=[(k,a[0],a[0]-a[1],47*a[1]-a[2]) for k,a in mm.items() if a[0]>=10]
    miss=sorted(x[2] for x in full)
    nn=sorted(x[3] for x in full)
    SCH[key]=dict(name=nm,n=n,rate=round(h*100.0/n,2),codes=round(t*1.0/n,2),
        net=round(net*1.0/n,2),ev=round(net*100.0/t,2),months=len(full),
        m_miss_med=miss[len(miss)//2],m_miss_max=max(miss),
        m_net_med=nn[len(nn)//2],m_net_min=min(nn),
        monthly=[dict(y=k,n=a[0],miss=a[0]-a[1],net=47*a[1]-a[2]) for k,a in sorted(((k,a) for k,a in mm.items() if a[0]>=10))])
A=SCH['A']
recs=[dict(d=d,p=p,g=g,L=L,k=k,c=c,sp=sp,hit=hit,npt=47*hit-k) for d,p,g,L,hit,k,c,sp in runv(SCHEMES['A'][1])]
recs.sort(key=lambda x:(x['d'],int(x['p'])),reverse=True)
D=dict(summ=dict(n=A['n'],rate=A['rate'],codes=A['codes'],net=A['net'],ev=A['ev'],m_miss_med=A['m_miss_med'],m_miss_max=A['m_miss_max'],m_net_med=A['m_net_med'],months=A['months']),
       sch=[dict(k=k,**{x:SCH[k][x] for x in ('name','rate','codes','net','ev','m_miss_med','m_miss_max','m_net_med','m_net_min')}) for k in ['A','C','B','D']],
       monthly=A['monthly'],recs=recs)
js=json.dumps(D,ensure_ascii=False,separators=(',',':'))

HEAD='''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>月度少错档 · 逐期统计</title>
<link rel="stylesheet" href="https://miaoda.feishu.cn/fonts/css2?family=Noto+Sans+SC:wght@400;500;700&display=swap">
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0e14;color:#c9d1d9;font-family:"Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif;padding:14px 12px 40px;font-size:14px;line-height:1.5}
.wrap{max-width:780px;margin:0 auto}
h1{font-size:19px;font-weight:700;color:#e6edf3;margin-bottom:4px}
.sub{font-size:12px;color:#7d8590;margin-bottom:14px}
.kpi{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin-bottom:16px}
.k{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:10px 12px}
.k b{display:block;font-size:22px;font-weight:700;color:#58a6ff;line-height:1.2}
.k b.g{color:#3fb950}.k b.r{color:#f85149}.k b.y{color:#d29922}
.k span{font-size:11px;color:#8b949e;display:block;margin-top:2px}
h2{font-size:14px;color:#e6edf3;margin:20px 0 8px;padding-left:8px;border-left:3px solid #1f6feb}
table{width:100%;border-collapse:collapse;font-size:12px;background:#161b22;border-radius:10px;overflow:hidden}
th,td{padding:7px 8px;text-align:center;border-bottom:1px solid #21262d;color:#c9d1d9}
th{background:#1c2128;color:#8b949e;font-weight:500;font-size:11px}
th:first-child,td:first-child{text-align:left}
td.pos{color:#3fb950;font-weight:700}
td.neg{color:#f85149;font-weight:700}
td.hi{color:#58a6ff;font-weight:700}
td.zero{color:#3fb950;font-weight:700}
tr.cur td{background:#1c2530}
.pg{background:#10151c;border:1px solid #21262d;border-radius:12px;padding:10px;margin-bottom:12px}
.pgh{display:flex;justify-content:space-between;align-items:center;font-size:11px;color:#7d8590;margin-bottom:8px;padding:0 2px}
.pgh em{font-style:normal;color:#58a6ff;font-weight:700}
.row{background:#161b22;border:1px solid #21262d;border-left:3px solid #30363d;border-radius:8px;padding:8px 9px;margin-bottom:6px}
.row.hit{border-left-color:#f85149;background:#1d1416}
.row .top{display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:11px}
.row .top .dt{color:#8b949e}
.row .top .pd{color:#58a6ff;font-weight:700}
.row .top .gc{background:#21262d;color:#c9d1d9;padding:1px 6px;border-radius:4px}
.row .top .ly{color:#7d8590}
.row .top .st{margin-left:auto;font-weight:700}
.row .top .st.w{color:#f85149}
.row .top .st.l{color:#6e7681}
.row .top .sp{color:#d29922;font-weight:700}
.codes{display:flex;flex-wrap:wrap;gap:4px;margin-top:6px}
.codes i{font-style:normal;background:#21262d;color:#8b949e;font-size:11px;padding:1px 5px;border-radius:4px;min-width:20px;text-align:center}
.codes i.z{background:#f85149;color:#fff;font-weight:700}
.nt{font-size:10px;color:#6e7681;margin-top:6px}
</style></head><body><div class="wrap">
<h1>月度少错档 · 逐期统计</h1>
<div class="sub">目标：一个月内错的期数最少。每期投 42 码全层 · 最近一期在最上 · 每 10 期一面</div>
<div class="kpi" id="kpi"></div>
<h2>四档月度对照（澳彩每月约 15 期）</h2><table id="st"></table>
<h2>月度明细（74 个完整月）</h2><table id="mt"></table>
<h2>逐期明细</h2>
<div id="list"></div>
<div class="nt">月净赚 = 该月 47×命中期数 − 该月总投注码数（注）。命中 = 该期特码在码单内。</div>
</div>
'''
TAIL='''
<script>
const D=__DATA__;
function el(t,c,x){const e=document.createElement(t);if(c)e.className=c;if(x!==undefined)e.textContent=x;return e}
const S=D.summ;
(function(){
  const box=document.getElementById('kpi');
  const items=[['月错期中位',S.m_miss_med+' 期','g'],['最差月错',S.m_miss_max+' 期','y'],
               ['单期命中率',S.rate+'%',''],['每期码数',S.codes+' 码',''],
               ['月净赚中位',S.m_net_med+' 注',S.m_net_med>0?'g':'r'],['覆盖月数',S.months+' 月','']];
  items.forEach(function(it){const d=el('div','k');d.appendChild(el('b',it[2],it[1]));d.appendChild(el('span','',it[0]));box.appendChild(d)});
})();
(function(){
  const t=document.getElementById('st');
  const hr=el('tr');['档','命中率','每期码','月错中位','月错最差','月净赚中位','月净赚最差'].forEach(function(x){hr.appendChild(el('th','',x))});t.appendChild(hr);
  D.sch.forEach(function(v){
    const tr=el('tr');
    tr.appendChild(el('td','',v.name));tr.appendChild(el('td','hi',v.rate+'%'));tr.appendChild(el('td','',v.codes));
    tr.appendChild(el('td','',v.m_miss_med));tr.appendChild(el('td','neg',v.m_miss_max));
    tr.appendChild(el('td',v.m_net_med>0?'pos':'neg',(v.m_net_med>0?'+':'')+v.m_net_med));
    tr.appendChild(el('td',v.m_net_min>0?'pos':'neg',(v.m_net_min>0?'+':'')+v.m_net_min));
    t.appendChild(tr);
  });
  const hd=el('tr');['月','期数','错期','月净赚'].forEach(function(x){hd.appendChild(el('th','',x))});
})();
(function(){
  const t=document.getElementById('mt');
  const hr=el('tr');['月份','期数','错期','正确','月净赚'].forEach(function(x){hr.appendChild(el('th','',x))});t.appendChild(hr);
  const ms=D.monthly.slice().reverse();
  ms.forEach(function(m,i){
    const tr=el('tr',i===0?'cur':'');
    tr.appendChild(el('td','',m.y));tr.appendChild(el('td','',m.n));
    tr.appendChild(el('td',m.miss===0?'zero':'',m.miss===0?'全中':m.miss));
    tr.appendChild(el('td','hi',m.n-m.miss));
    tr.appendChild(el('td',m.net>0?'pos':'neg',(m.net>0?'+':'')+m.net));
    t.appendChild(tr);
  });
})();
(function(){
  const list=document.getElementById('list');const R=D.recs;
  for(let i=0;i<R.length;i+=10){
    const seg=R.slice(i,i+10);
    const pg=el('div','pg');const hd=el('div','pgh');
    hd.appendChild(el('em','','面 '+(i/10+1)));
    hd.appendChild(el('span','',seg[0].d+'  →  '+seg[seg.length-1].d));
    pg.appendChild(hd);
    seg.forEach(function(r){
      const row=el('div','row'+(r.hit?' hit':''));
      const top=el('div','top');
      top.appendChild(el('span','dt',r.d));top.appendChild(el('span','pd',r.p+'期'));
      top.appendChild(el('span','gc',r.g));
      top.appendChild(el('span','ly','L'+r.L+' · '+r.k+'码'));
      top.appendChild(el('span','sp','特 '+r.sp));
      top.appendChild(el('span','st'+(r.hit?' w':' l'),r.hit?'中':'未中'));
      row.appendChild(top);
      const cd=el('div','codes');
      r.c.forEach(function(x){cd.appendChild(el('i',(x==r.sp?'z':''),(x<10?'0':'')+x))});
      row.appendChild(cd);
      row.appendChild(el('div','nt','净赚 '+(r.npt>0?'+':'')+r.npt+' 注'));
      pg.appendChild(row);
    });
    list.appendChild(pg);
  }
})();
</script></body></html>
'''
open('月度少错统计.html','w',encoding='utf-8').write(HEAD+TAIL.replace('__DATA__',js))
print(json.dumps(D['summ'],ensure_ascii=False))
print(json.dumps(D['sch'],ensure_ascii=False)[:600])
