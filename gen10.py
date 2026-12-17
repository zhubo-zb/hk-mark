import json
from collections import defaultdict
rows=json.load(open('full_rows.json'))
Z26=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
def zoff(y): return ((2026-y)%12+12)%12
def zodiac(n,y): return Z26[(n-1+zoff(y))%12]
def road_z(z,y):
    mn=min(n for n in range(1,50) if zodiac(n,y)==z); t=mn%10
    return '147' if t in (1,4,7) else ('258' if t in (2,5,8) else '0369')
def rx(n,y): return road_z(zodiac(n,y),y)
def rt(n):
    t=n%10
    return '147' if t in (1,4,7) else ('258' if t in (2,5,8) else '0369')
def hd(n): return 0 if n<10 else n//10
def cs(y,S,T,meth):
    if meth=='∩': return {n for n in range(1,50) if rx(n,y)==S and rt(n)==T}
    return {n for n in range(1,50) if rx(n,y)==S or rt(n,y)==T} if False else {n for n in range(1,50) if rx(n,y)==S or rt(n)==T}
METH={'0369/147':'∪','147/0369':'∪','258/0369':'∪','0369/258':'∪'}
OPP={'0369/147':'258/258','147/0369':'258/147','258/0369':'258/147','0369/258':'147/0369'}
CONF={'0369/147':(4,(0,2,3,4)),'147/0369':(2,(0,1,2,3,4)),'258/0369':(2,(0,1,2,3,4)),'0369/258':(2,(0,1,2,3,4))}
def build(y,g):
    S,T=g.split('/'); O=OPP[g].split('/'); li,hs=CONF[g]
    u=set(cs(y,S,T,METH[g]))
    if li>=2: u|=cs(y,O[0],O[1],'∩')
    if li>=3: u|=cs(y,S,T,'∪')
    if li>=4: u|=cs(y,O[0],O[1],'∪')
    return sorted(x for x in u if hd(x) in hs)
recs=[];mm=defaultdict(lambda:[0,0,0])
for r in rows:
    g=r['g']
    if g not in CONF: continue
    y=int(r['hkd'][:4]); c=build(y,g); k=len(c)
    hit=1 if r['sp'] in c else 0
    recs.append(dict(d=r['d'],p=r['p'],g=g,k=k,c=c,sp=r['sp'],hit=hit,npt=47*hit-k,L=CONF[g][0]))
    a=mm[r['d'][:7]];a[0]+=1;a[1]+=hit;a[2]+=k
recs.sort(key=lambda x:(x['d'],int(x['p'])),reverse=True)
n=len(recs);h=sum(x['hit'] for x in recs);t=sum(x['k'] for x in recs);net=sum(x['npt'] for x in recs)
monthly=[dict(y=k,v=a[0],miss=a[0]-a[1],bet=a[2],ret=47*a[1],net=47*a[1]-a[2]) for k,a in sorted(mm.items()) if a[0]>=3]
S=dict(n=n,rate=round(h*100.0/n,2),codes=round(t*1.0/n,2),net=round(net*1.0/n,2),
  months=len(monthly),per_month=round(n/82.0,1),hit_month=round(h/82.0,1),
  miss_month=round((n-h)/82.0,1),bet_month=round(t/82.0,0),ret_month=round(47*h/82.0,0),
  net_month=round(net/82.0,0))
print(json.dumps(S,ensure_ascii=False))
D=dict(summ=S,monthly=monthly,recs=recs,conf=CONF)
js=json.dumps(D,ensure_ascii=False,separators=(',',':'))
HEAD="""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>稳定档 · 月错 3.6 期</title>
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
.k b.g{color:#3fb950}
.k b.r{color:#f85149}
.k b.y{color:#d29922}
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
<h1>稳定档 · 月错 3.6 期</h1>
<div class="sub">四个混合格择时买入 · 0369/147 用 L4 去 1 头，其余 L2 全头 · 空仓期不计错 · 最近一期在最上</div>
<div class="kpi" id="kpi"></div>
<h2>月度明细</h2><table id="mt"></table>
<h2>逐期明细</h2>
<div id="list"></div>
<div class="nt">净赚 = 47 × 命中 − 当期码数（注）。空仓的日子不买，也就不算错。</div>
</div>
"""
TAIL = """
<script>
const D=__DATA__;
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!==undefined)e.textContent=x;return e}
var S=D.summ;
(function(){
  var box=document.getElementById('kpi');
  var items=[['命中率',S.rate+'%','g'],['每月买',S.per_month+' 期',''],
             ['每月中',S.hit_month+' 期','g'],['每月错',S.miss_month+' 期','r'],
             ['每月投',S.bet_month+' 注',''],['每月净赚',(S.net_month>0?'+':'')+S.net_month+' 注',S.net_month>0?'g':'r']];
  items.forEach(function(it){
    var d=el('div','k');
    d.appendChild(el('b',it[2],it[1]));
    d.appendChild(el('span','',it[0]));
    box.appendChild(d);
  });
})();
(function(){
  var t=document.getElementById('mt');
  var hr=el('tr');
  ['月份','买','中','错','投注','回报','净赚'].forEach(function(x){hr.appendChild(el('th','',x))});
  t.appendChild(hr);
  var ms=D.monthly.slice().reverse();
  ms.forEach(function(m,i){
    var tr=el('tr',i===0?'cur':'');
    tr.appendChild(el('td','',m.y));
    tr.appendChild(el('td','',m.v));
    tr.appendChild(el('td','hi',m.v-m.miss));
    tr.appendChild(el('td',m.miss===0?'zero':'',m.miss===0?'全中':m.miss));
    tr.appendChild(el('td','',m.bet));
    tr.appendChild(el('td','',m.ret));
    tr.appendChild(el('td',m.net>0?'pos':'neg',(m.net>0?'+':'')+m.net));
    t.appendChild(tr);
  });
})();
(function(){
  var list=document.getElementById('list'), R=D.recs;
  for(var i=0;i<R.length;i+=10){
    var seg=R.slice(i,i+10);
    var pg=el('div','pg'), hd=el('div','pgh');
    hd.appendChild(el('em','','面 '+(i/10+1)));
    hd.appendChild(el('span','',seg[0].d+'  →  '+seg[seg.length-1].d));
    pg.appendChild(hd);
    seg.forEach(function(r){
      var row=el('div','row'+(r.hit?' hit':''));
      var top=el('div','top');
      top.appendChild(el('span','dt',r.d));
      top.appendChild(el('span','pd',r.p+'期'));
      top.appendChild(el('span','gc',r.g));
      top.appendChild(el('span','ly','L'+r.L+' · '+r.k+'码'));
      top.appendChild(el('span','sp','特 '+r.sp));
      top.appendChild(el('span','st'+(r.hit?' w':' l'),r.hit?'中':'未中'));
      row.appendChild(top);
      var cd=el('div','codes');
      r.c.forEach(function(x){ cd.appendChild(el('i',(x==r.sp?'z':''),(x<10?'0':'')+x)) });
      row.appendChild(cd);
      row.appendChild(el('div','nt','净赚 '+(r.npt>0?'+':'')+r.npt+' 注'));
      pg.appendChild(row);
    });
    list.appendChild(pg);
  }
})();
</script></body></html>
"""
open('稳定档统计.html','w',encoding='utf-8').write(HEAD+TAIL.replace('__DATA__',js))
print('html ok')
