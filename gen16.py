import json
from collections import defaultdict
rows=json.load(open('full_rows.json'))
def rt(n):
    t=n%10
    return '147' if t in (1,4,7) else ('258' if t in (2,5,8) else '0369')
def hd(n): return 0 if n<10 else n//10
win={};order=[]
for i in range(len(rows)):
    d=rows[i]['hkd']
    if d not in win: win[d]=[];order.append(d)
    win[d].append(i)
order.sort()
A=[];B=[]
for d in order:
    i0=win[d][0]
    hk=rows[i0]['hksp']
    if hd(hk)!=1: continue
    i=i0;sp=rows[i]['sp'];hit=1 if sp<10 else 0
    r=dict(d=rows[i]['d'],p=str(rows[i]['p']),sp=sp,hit=hit,hk=d,hksp=hk,hkr=rt(hk),
           npt9=47*hit-9,hit5=(1 if sp in (1,2,5,7,9) else 0))
    r['npt5']=47*r['hit5']-5
    A.append(r)
    if rt(hk) in ('147','258'): B.append(r)
def summ(rs,key):
    n=len(rs);h=sum(x['hit'] for x in rs);h5=sum(x['hit5'] for x in rs)
    return dict(n=n,rate=round(h*100.0/n,2),rate5=round(h5*100.0/n,2),
      per_month=round(n/82.0,2),net9=round((47*h-9*n)*1.0/n,2),net9m=round((47*h-9*n)/82.0,0),
      net5=round((47*h5-5*n)*1.0/n,2),net5m=round((47*h5-5*n)/82.0,0),miss_month=round((n-h)/82.0,2))
SA=summ(A,'9');SB=summ(B,'9')
def yearly(rs):
    y=defaultdict(lambda:[0,0,0,0])
    for x in rs:
        k=x['d'][:4];y[k][0]+=1;y[k][1]+=x['hit'];y[k][2]+=x['npt9'];y[k][3]+=x['hit5']
    return [dict(y=k,v=v[0],hit=v[1],miss=v[0]-v[1],rate=round(v[1]*100.0/v[0],1),net=v[2]) for k,v in sorted(y.items())]
ml=defaultdict(lambda:[0,0])
for x in A: ml[x['d'][:7]][0]+=1;ml[x['d'][:7]][1]+=x['hit']
A.sort(key=lambda x:(x['d'],int(x['p'])),reverse=True)
B.sort(key=lambda x:(x['d'],int(x['p'])),reverse=True)
print(json.dumps(dict(all9=SA,core=SB),ensure_ascii=False))
D=dict(sa=SA,sb=SB,ya=yearly(A),yb=yearly(B),recs=A,ml=[dict(y=k,v=v[0],hit=v[1],miss=v[0]-v[1],net=47*v[1]-9*v[0]) for k,v in sorted(ml.items())])
js=json.dumps(D,ensure_ascii=False,separators=(',',':'))
HEAD="""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>港1头档 · 优化版</title>
<link rel="stylesheet" href="https://miaoda.feishu.cn/fonts/css2?family=Noto+Sans+SC:wght@400;500;700&display=swap">
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0e14;color:#c9d1d9;font-family:"Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif;padding:14px 12px 40px;font-size:14px;line-height:1.5}
.wrap{max-width:780px;margin:0 auto}
h1{font-size:19px;font-weight:700;color:#e6edf3;margin-bottom:4px}
.sub{font-size:12px;color:#7d8590;margin-bottom:14px}
h2{font-size:14px;color:#e6edf3;margin:20px 0 8px;padding-left:8px;border-left:3px solid #1f6feb}
.big{background:#141b26;border:1px solid #1f6feb;border-radius:12px;padding:12px;margin-bottom:12px}
.big .t{font-size:11px;color:#58a6ff;font-weight:700;margin-bottom:6px}
.big .n{font-size:26px;font-weight:700;color:#3fb950;line-height:1.25}
.big .c{font-size:11.5px;color:#8b949e;margin-top:4px;line-height:1.7}
.kpi{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin-bottom:12px}
.k{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:9px 11px}
.k b{display:block;font-size:19px;font-weight:700;color:#58a6ff;line-height:1.2}
.k b.g{color:#3fb950}.k b.y{color:#d29922}
.k span{font-size:11px;color:#8b949e;display:block;margin-top:2px}
.note{background:#161b22;border:1px solid #21262d;border-left:3px solid #d29922;border-radius:8px;padding:9px 11px;font-size:11.5px;color:#9aa5b1;line-height:1.85;margin-bottom:6px}
.note b{color:#d29922}.note em{font-style:normal;color:#3fb950}
table{width:100%;border-collapse:collapse;font-size:12px;background:#161b22;border-radius:10px;overflow:hidden}
th,td{padding:6px 7px;text-align:center;border-bottom:1px solid #21262d;color:#c9d1d9}
th{background:#1c2128;color:#8b949e;font-weight:500;font-size:11px}
th:first-child,td:first-child{text-align:left}
td.pos{color:#3fb950;font-weight:700}td.neg{color:#f85149;font-weight:700}
td.zero{color:#3fb950;font-weight:700}
tr.cur td{background:#1c2530}
.pg{background:#10151c;border:1px solid #21262d;border-radius:12px;padding:10px;margin-bottom:12px}
.pgh{display:flex;justify-content:space-between;font-size:11px;color:#7d8590;margin-bottom:8px;padding:0 2px}
.pgh em{font-style:normal;color:#58a6ff;font-weight:700}
.row{background:#161b22;border:1px solid #21262d;border-left:3px solid #30363d;border-radius:8px;padding:8px 9px;margin-bottom:6px}
.row.hit{border-left-color:#f85149;background:#1d1416}
.row.dim{opacity:.55}
.row .top{display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:11px}
.row .top .dt{color:#8b949e}.row .top .pd{color:#58a6ff;font-weight:700}
.row .top .tag{background:#238636;color:#fff;padding:1px 6px;border-radius:4px;font-weight:700}
.row .top .tag.w{background:#6e7681}
.row .top .sp{color:#d29922;font-weight:700}
.row .top .st{margin-left:auto;font-weight:700}
.row .top .st.w{color:#f85149}.row .top .st.l{color:#6e7681}
.nt{font-size:10px;color:#6e7681;margin-top:6px}
</style></head><body><div class="wrap">
<h1>港 1 头 → 澳彩 0 头 · 优化版</h1>
<div class="sub">同一个触发，做两层优化：① 按港彩尾过滤 ② 码数从 9 压到 5</div>
<div class="big" id="big"></div>
<div class="kpi" id="kpi"></div>
<div class="note" id="note"></div>
<h2>逐年（9 码全档）</h2><table id="yt"></table>
<h2>按月</h2><table id="mt"></table>
<h2>逐期明细（灰的是被过滤掉不买的那四期）</h2><div id="list"></div>
<div class="nt">净赚 = 47 × 命中 − 码数。</div>
</div>
"""
TAIL="""
<script>
const D=__DATA__;
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!==undefined)e.textContent=x;return e}
var A=D.sa,B=D.sb;
(function(){
  var b=document.getElementById('big');
  b.appendChild(el('div','t','核心档：港彩开 1 头 且 港特尾是 147 或 258（即 11 12 14 15 17 18）'));
  b.appendChild(el('div','n',B.rate+'% 命中'));
  b.appendChild(el('div','c',B.n+' 次 / 月 '+B.per_month+' 期 ｜ 9 码 ｜ 每期净 +'+B.net9+' 注 ｜ 月净 +'+B.net9m+' 注'));
  b.appendChild(el('div','c','压到 5 码（01 02 05 07 09）：'+B.rate5+'% 命中，每期净 +'+B.net5+' 注，投入从 9 注降到 5 注'));
})();
(function(){
  var box=document.getElementById('kpi'), items=[
   ['全档命中',A.rate+'%',''],['全档月出手',A.per_month+' 期',''],
   ['全档每期净','+'+A.net9+' 注','g'],['全档月净','+'+A.net9m+' 注','g'],
   ['过滤器砍掉','62 / 154 次','y'],['砍掉那批命中','25.8%','y']];
  items.forEach(function(it){var d=el('div','k');d.appendChild(el('b',it[2],it[1]));d.appendChild(el('span','',it[0]));box.appendChild(d)});
})();
(function(){
  document.getElementById('note').innerHTML='<b>为什么这样改：</b>原来不分港彩具体开哪个 1 头号，154 次 32.5%。拆开看，港特尾 147/258（11 12 14 15 17 18）这批 92 次能到 <em>37.0%</em>，而港特尾 0369（10 13 16 19）那批 62 次只有 25.8%。把这批不买，等于把拖后腿的砍掉，命中从 32.5 提到 37。<br><b>码数压缩：</b>01–09 里挑出最常出的 5 个（01 02 05 07 09），命中 24.0%，但投入只有 5 注，每期净赚和 9 码一样是 +6.3 注 —— 钱一样赚，注码减半。前后 77 次分别是 24.7% 和 23.4%，没有靠某一段。';
})();
(function(){
  var t=document.getElementById('yt'),hr=el('tr');
  ['年份','出手','中','错','命中率','净赚'].forEach(function(x){hr.appendChild(el('th','',x))});
  t.appendChild(hr);
  D.ya.forEach(function(m){
    var tr=el('tr');tr.appendChild(el('td','',m.y));tr.appendChild(el('td','',m.v));
    tr.appendChild(el('td','pos',m.hit));tr.appendChild(el('td',m.miss?'neg':'zero',m.miss?m.miss:'全中'));
    tr.appendChild(el('td','',m.rate+'%'));
    tr.appendChild(el('td',m.net>0?'pos':'neg',(m.net>0?'+':'')+m.net));
    t.appendChild(tr);
  });
})();
(function(){
  var t=document.getElementById('mt'),hr=el('tr');
  ['月份','出手','中','错','净赚'].forEach(function(x){hr.appendChild(el('th','',x))});
  t.appendChild(hr);
  D.ml.slice().reverse().filter(function(m){return m.y>='2025-06'}).forEach(function(m,i){
    var tr=el('tr',i===0?'cur':'');
    tr.appendChild(el('td','',m.y));tr.appendChild(el('td','',m.v));
    tr.appendChild(el('td','pos',m.hit));tr.appendChild(el('td',m.miss?'neg':'zero',m.miss?m.miss:'全中'));
    tr.appendChild(el('td',m.net>0?'pos':'neg',(m.net>0?'+':'')+m.net));
    t.appendChild(tr);
  });
})();
(function(){
  var list=document.getElementById('list'),R=D.recs;
  for(var i=0;i<R.length;i+=10){
    var seg=R.slice(i,i+10),pg=el('div','pg'),hh=el('div','pgh');
    hh.appendChild(el('em','','面 '+(i/10+1)));
    hh.appendChild(el('span','',seg[0].d+' → '+seg[seg.length-1].d));
    pg.appendChild(hh);
    seg.forEach(function(r){
      var core=(r.hkr==='147'||r.hkr==='258');
      var row=el('div','row'+(r.hit?' hit':'')+(core?'':' dim'));
      var top=el('div','top');
      top.appendChild(el('span','dt',r.d));top.appendChild(el('span','pd','第'+r.p+'期'));
      top.appendChild(el('span','tag'+(core?'':' w'),core?'买':'跳'));
      top.appendChild(el('span','',' 港特 '+r.hksp));
      top.appendChild(el('span','sp','开 '+r.sp));
      top.appendChild(el('span','st'+(r.hit?' w':' l'),r.hit?'中':'未中'));
      row.appendChild(top);
      pg.appendChild(row);
    });
    list.appendChild(pg);
  }
})();
</script></body></html>
"""
open('港1头优化统计.html','w',encoding='utf-8').write(HEAD+TAIL.replace('__DATA__',js))
print('ok')
