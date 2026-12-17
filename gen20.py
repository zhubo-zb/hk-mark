import json,bisect
from collections import defaultdict
ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))
def hd(n): return 0 if n<10 else n//10
aod=[a['date'] for a in ao]
W=[]
for i in range(len(hk)-1):
    lo=bisect.bisect_right(aod,hk[i]['date']); hi=bisect.bisect_left(aod,hk[i+1]['date'])
    if hi>lo: W.append((i,lo,hi))
def nsz(h): return 9 if h==0 else 10
P=json.load(open('p19_data.json'))
UNI={0:{0,1},1:{0,3},2:{0,2},3:{0,4},4:{0,4}}
det=[]
for i,lo,hi in W:
    h=hd(hk[i]['sp']); S=UNI[h]; k=sum(nsz(x) for x in S)
    for j in range(lo,hi):
        det.append(dict(d=ao[j]['date'],p=ao[j]['period'],hh=h,hk=hk[i]['sp'],pos=j-lo+1,a=ao[j]['sp'],k=k,hit=1 if hd(ao[j]['sp']) in S else 0))
data=dict(rank=P['rank'],fm=P['fm'],sch=P['sch'],mat=P['mat'],posd=P['posd'],det=det)

html = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>港头对应澳彩头频统计</title><style>
:root{--bg:#0d1117;--card:#161b22;--line:#232b36;--tx:#c9d1d9;--dim:#8b949e;--up:#3fb950;--dn:#f85149;--hi:#e3b341;--ac:#58a6ff}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--tx);font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;font-size:14px;line-height:1.6}
.wrap{max-width:900px;margin:0 auto;padding:14px}
h1{font-size:19px;margin:6px 0 4px;color:#fff}
h2{font-size:15px;margin:22px 0 8px;color:var(--ac);border-left:3px solid var(--ac);padding-left:8px}
.note{color:var(--dim);font-size:12px;margin-bottom:10px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px;margin-bottom:12px;overflow-x:auto}
.kpi{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin-bottom:6px}
.k{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 12px}
.k .lb{color:var(--dim);font-size:12px}
.k .vl{font-size:19px;font-weight:700;margin-top:2px}
.up{color:var(--up)}.dn{color:var(--dn)}.hi{color:var(--hi)}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{padding:7px 6px;border-bottom:1px solid var(--line);text-align:center;color:var(--tx);white-space:nowrap}
th{color:var(--dim);font-weight:500;font-size:12px}
td.l,th.l{text-align:left}
.pager{display:flex;justify-content:space-between;align-items:center;margin-top:10px;gap:8px}
.pager button{background:#21262d;color:var(--tx);border:1px solid var(--line);border-radius:8px;padding:8px 14px;font-size:13px}
.pager button:disabled{opacity:.35}
.tag{display:inline-block;padding:1px 7px;border-radius:6px;font-size:11px;border:1px solid var(--line)}
.ok{background:rgba(63,185,80,.15);color:var(--up);border-color:rgba(63,185,80,.4)}
.no{background:rgba(248,81,73,.15);color:var(--dn);border-color:rgba(248,81,73,.4)}
.sm{font-size:12px;color:var(--dim)}
.bar{height:6px;border-radius:3px;background:#21262d;display:block;margin-top:3px}
.bar i{display:block;height:6px;border-radius:3px;background:var(--ac)}
</style></head><body><div class="wrap">

<h1>港彩头 → 澳彩头 频次统计</h1>
<div class="note">口径：从港彩开奖日之后、到下一个港彩开奖日之前，中间所有澳彩期（全窗口 1657 期）。判定用特码 47 倍，保本线 = 码数/47。</div>

<div class="kpi">
  <div class="k"><div class="lb">全窗口每期都买 · 月净</div><div class="vl up">+33.3 注</div><div class="sm">1657 期 · 命中 43.93% · 月错 11.3 期</div></div>
  <div class="k"><div class="lb">只买窗口首期 · 月净</div><div class="vl up">+18.9 注</div><div class="sm">804 期 · 命中 44.28% · 月错 5.8 期</div></div>
</div>

<h2>一、每个港头，窗口内澳彩开哪个头最多</h2>
<div class="note">按出现频率排序（含百分比与条形）。基准：澳0头 18.37%，澳1–4头各 20.41%</div>
<div class="card"><table id="rk"><thead><tr><th class="l">港彩头</th><th>第1名</th><th>第2名</th><th>第3名</th><th>第4名</th><th>第5名</th><th>样本</th></tr></thead><tbody></tbody></table></div>

<h2>二、每个港头买几个头最划算（全窗口逐期）</h2>
<div class="card"><table id="fm"><thead><tr><th class="l">港头</th><th>买法</th><th>码数</th><th>命中</th><th>每期净</th><th>训练每期</th><th>验证每期</th></tr></thead><tbody></tbody></table></div>

<h2>三、四种出手节奏对比</h2>
<div class="card"><table id="sc"><thead><tr><th class="l">方案</th><th>出手</th><th>命中</th><th>均码</th><th>总净</th><th>月出手</th><th>月中</th><th>月错</th><th>月净</th></tr></thead><tbody></tbody></table></div>

<h2>四、按窗口位置的澳彩头分布</h2>
<div class="note">第 1 期 0 头凸起；往后 0 头衰减、4 头上升</div>
<div class="card"><table id="pd"><thead><tr><th>位置</th><th>澳0头</th><th>澳1头</th><th>澳2头</th><th>澳3头</th><th>澳4头</th><th>样本</th></tr></thead><tbody></tbody></table></div>

<h2>五、逐期明细（B 方案 · 全窗口，最近在上，10 期一面）</h2>
<div class="card"><table id="dt"><thead><tr><th>日期</th><th>期</th><th>港特</th><th>港头</th><th>窗内第几期</th><th>码数</th><th>澳特</th><th>结果</th></tr></thead><tbody></tbody></table>
<div class="pager"><button id="pv">上一面</button><span class="sm" id="pg"></span><button id="nx">下一面</button></div></div>

</div><script>
var D=__DATA__;
(function(){
  var tb=document.querySelector('#rk tbody'),R=D.rank;
  for(var h=0;h<5;h++){
    var r=R[''+h],ord=r.order,pct=r.pct;
    var tr='<tr><td class="l">港'+h+'头</td>';
    for(var i=0;i<5;i++){var k=ord[i];tr+='<td><span class="big">'+k+'头</span><br><span class="sm">'+pct[k].toFixed(1)+'%</span><span class="bar"><i style="width:'+(pct[k]*2.4)+'px"></i></span></td>';}
    tr+='<td class="sm">'+r.n+'</td></tr>';
    tb.innerHTML+=tr;
  }
})();
(function(){
  var tb=document.querySelector('#fm tbody'),F=D.fm;
  for(var i=0;i<F.length;i++){
    var x=F[i];
    var tr='<tr><td class="l">港'+x.h+'头</td><td>'+x.heads.map(function(v){return v+'头';}).join('+')+'</td><td>'+x.k+'</td>';
    tr+='<td>'+x.hr.toFixed(2)+'%</td><td class="'+(x.ev>0?'up':'dn')+'">'+(x.ev>0?'+':'')+x.ev.toFixed(2)+'</td>';
    tr+='<td class="'+(x.tr_ev>0?'up':'dn')+'">'+(x.tr_ev>0?'+':'')+x.tr_ev.toFixed(2)+'</td>';
    tr+='<td class="'+(x.te_ev>0?'up':'dn')+'">'+(x.te_ev>0?'+':'')+x.te_ev.toFixed(2)+'</td></tr>';
    tb.innerHTML+=tr;
  }
})();
(function(){
  var tb=document.querySelector('#sc tbody'),S=D.sch;
  for(var i=0;i<S.length;i++){
    var t=S[i][0],x=S[i][1];
    var tr='<tr><td class="l">'+t+'</td><td>'+x.n+'</td><td>'+x.hr.toFixed(2)+'%</td><td>'+x.k.toFixed(1)+'</td>';
    tr+='<td class="'+(x.net>0?'up':'dn')+'">'+(x.net>0?'+':'')+x.net+'</td>';
    tr+='<td>'+x.per_month.toFixed(2)+'</td><td>'+x.mhit.toFixed(2)+'</td><td>'+x.merr.toFixed(2)+'</td>';
    tr+='<td class="'+(x.mnet>0?'up':'dn')+'">'+(x.mnet>0?'+':'')+x.mnet.toFixed(1)+'</td></tr>';
    tb.innerHTML+=tr;
  }
})();
(function(){
  var tb=document.querySelector('#pd tbody'),P=D.posd;
  for(var i=0;i<P.length;i++){
    var x=P[i];
    var tr='<tr><td>第 '+x.pos+' 期</td>';
    for(var k=0;k<5;k++){
      var base=(k===0)?18.37:20.41;
      tr+='<td class="'+(x.pct[k]>base?'up':'dn')+'">'+x.pct[k].toFixed(1)+'%</td>';
    }
    tr+='<td class="sm">'+x.n+'</td></tr>';
    tb.innerHTML+=tr;
  }
})();
(function(){
  var R=D.det.slice().sort(function(a,b){return a.d<b.d?1:-1;});
  var per=10,pg=0,tb=document.querySelector('#dt tbody');
  function draw(){
    tb.innerHTML='';
    var s=pg*per,e=Math.min(s+per,R.length);
    for(var i=s;i<e;i++){
      var r=R[i];
      var tr='<tr><td class="sm">'+r.d+'</td><td>'+r.p+'</td><td>'+r.hk+'</td><td>'+r.hh+'头</td><td>'+r.pos+'</td><td>'+r.k+'</td><td>'+r.a+'</td><td>';
      tr+=r.hit?'<span class="tag ok">中</span>':'<span class="tag no">未中</span>';tr+='</td></tr>';
      tb.innerHTML+=tr;
    }
    document.getElementById('pg').textContent=(pg+1)+' / '+Math.ceil(R.length/per)+'　共'+R.length+'期';
    document.getElementById('pv').disabled=(pg===0);
    document.getElementById('nx').disabled=(e>=R.length);
  }
  document.getElementById('pv').onclick=function(){if(pg>0){pg--;draw();}};
  document.getElementById('nx').onclick=function(){if((pg+1)*per<R.length){pg++;draw();}};
  draw();
})();
</script></body></html>"""
html=html.replace('__DATA__',json.dumps(data,ensure_ascii=False,default=int))
open('港头对应澳头统计.html','w').write(html)
print('bytes',len(html))
