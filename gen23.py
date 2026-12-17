import json
d=json.load(open('p21.json'))
def rng(hs):
    out=[]
    for h in sorted(hs):
        if h==0: out.append('01-09')
        else: out.append('%d%d-%d%d'%(h,0,h,9))
    return ' + '.join(out)
data=dict(sch=d['sch'],pos_all=d['pos_all'],gpos=({k.replace('(','').replace(')','').replace(' ',''):v for k,v in d['gpos'].items()}),det=d['det'],
          plan=d['plan'],plan_all=d['plan_all'],mp=d['mp'])
m7=d['sch'][6][1]; m1=d['sch'][0][1]; m5=d['sch'][4][1]
html = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>位置优化统计</title><style>
:root{--bg:#0d1117;--card:#161b22;--line:#232b36;--tx:#c9d1d9;--dim:#8b949e;--up:#3fb950;--dn:#f85149;--ac:#58a6ff}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--tx);font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;font-size:14px;line-height:1.6}
.wrap{max-width:920px;margin:0 auto;padding:14px}
h1{font-size:19px;margin:6px 0 4px;color:#fff}
h2{font-size:15px;margin:20px 0 8px;color:var(--ac);border-left:3px solid var(--ac);padding-left:8px}
.note{color:var(--dim);font-size:12px;margin-bottom:10px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px;margin-bottom:12px;overflow-x:auto}
.kpi{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
.k{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 12px}
.k .lb{color:var(--dim);font-size:12px}.k .vl{font-size:19px;font-weight:700;margin-top:2px}
.up{color:var(--up)}.dn{color:var(--dn)}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{padding:7px 6px;border-bottom:1px solid var(--line);text-align:center;color:var(--tx);white-space:nowrap}
th{color:var(--dim);font-weight:500;font-size:12px}td.l,th.l{text-align:left}
.pager{display:flex;justify-content:space-between;align-items:center;margin-top:10px;gap:8px}
.pager button{background:#21262d;color:var(--tx);border:1px solid var(--line);border-radius:8px;padding:8px 14px;font-size:13px}
.pager button:disabled{opacity:.35}
.tag{display:inline-block;padding:1px 8px;border-radius:6px;font-size:11px}
.ok{background:rgba(63,185,80,.15);color:var(--up);border:1px solid rgba(63,185,80,.4)}
.no{background:rgba(248,81,73,.15);color:var(--dn);border:1px solid rgba(248,81,73,.4)}
.sm{font-size:12px;color:var(--dim)}
.hero{background:linear-gradient(135deg,#16241c,#161b22);border:1px solid rgba(63,185,80,.35)}
</style></head><body><div class="wrap">
<h1>港头方向 · 二段优化（位置级）</h1>
<div class="note">口径：只算特码；一个"窗口"= 港彩开奖日之后到下一个港彩开奖日之前的全部澳彩期。位置=窗口内第几期。保本线=码数/47。</div>

<div class="kpi"><div class="k hero"><div class="lb">主方案 · 命中率</div><div class="vl up">46.02%</div><div class="sm">1230 期 · 净 +2806 · 均码 19.3 · 验证段 +1.19/期</div></div>
<div class="k hero"><div class="lb">主方案 · 每月</div><div class="vl up">月净 +34.2</div><div class="sm">月中 6.90 期 · <b class="up">月错 8.10 期</b>（旧方案 11.3）</div></div></div>

<h2>一、八套方案实测（前四年选参，后三年独立验证）</h2>
<div class="note">训练=2020–2023，验证=2024–2026。命中率越高、验证仍为正才算站得住。</div>
<div class="card"><table id="sc"><thead><tr><th class="l">方案</th><th>出手期</th><th>命中</th><th>均码</th><th>总净</th><th>训练/期</th><th>验证/期</th><th>月出手</th><th>月中</th><th>月错</th><th>月净</th></tr></thead><tbody></tbody></table></div>

<h2>二、窗口位置 与 澳彩头 的关系</h2>
<div class="note">第 1 期 0 头凸起；第 3、4 期 1 头接棒；第 6 期 3 头。绿=超过基准，红=低于基准。</div>
<div class="card"><table id="pa"><thead><tr><th>位置</th><th>澳0头</th><th>澳1头</th><th>澳2头</th><th>澳3头</th><th>澳4头</th><th>样本</th><th class="l">选中</th></tr></thead><tbody></tbody></table></div>

<h2>三、主方案怎么买（位置 → 头 → 号码）</h2>
<div class="card"><table id="pl"><thead><tr><th>窗口内第几期</th><th class="l">买哪两个头</th><th class="l">具体号码</th><th>码数</th></tr></thead><tbody></tbody></table></div>
<div class="note">不在表里的位置（第 2 期、第 5 期及更后）一律不出手 —— 那几格是保本线以下的。</div>

<h2>四、港头 × 位置 的强格（叠加上去还能再精一层）</h2>
<div class="card"><table id="gp"><thead><tr><th class="l">港头</th><th>pos1</th><th>pos2</th><th>pos3</th><th>pos4</th><th>pos6</th></tr></thead><tbody></tbody></table></div>
<div class="note">格子内显示该格最热头与命中%；标绿=≥25%（10 码保本 21.3%，9 码保本 19.1%）。样本小于 30 的格子留空。</div>

<h2>五、主方案逐期明细（最近在上，10 期一面）</h2>
<div class="card"><table id="dt"><thead><tr><th>日期</th><th>期</th><th>港特</th><th>港头</th><th>位置</th><th>买哪两头</th><th>码数</th><th>澳特</th><th>结果</th></tr></thead><tbody></tbody></table>
<div class="pager"><button id="pv">上一面</button><span class="sm" id="pg"></span><button id="nx">下一面</button></div></div>

</div><script>
var D=__DATA__;
function rng(hs){var a=hs.slice().sort(function(x,y){return x-y;}).map(function(h){return h===0?'01-09':(''+h+'0-'+h+'9');});return a.join(' + ');}
(function(){var tb=document.querySelector('#sc tbody'),S=D.sch;
 for(var i=0;i<S.length;i++){var t=S[i][0],x=S[i][1],best=(x.hr>45.5&&x.te_ev>0);
  var tr='<tr'+(best?' style="background:rgba(63,185,80,.08)"':'')+'><td class="l">'+t+'</td><td>'+x.n+'</td><td class="'+(x.hr>45?'up':'')+'">'+x.hr.toFixed(2)+'%</td><td>'+x.k.toFixed(1)+'</td>';
  tr+='<td class="'+(x.net>0?'up':'dn')+'">'+(x.net>0?'+':'')+x.net+'</td>';
  tr+='<td>'+x.tr_ev.toFixed(2)+'</td><td class="'+(x.te_ev>0?'up':'dn')+'">'+x.te_ev.toFixed(2)+'</td>';
  tr+='<td>'+x.per_month.toFixed(1)+'</td><td>'+x.mhit.toFixed(2)+'</td><td>'+x.merr.toFixed(2)+'</td>';
  tr+='<td class="'+(x.mnet>0?'up':'dn')+'">'+(x.mnet>0?'+':'')+x.mnet.toFixed(1)+'</td></tr>';
  tb.innerHTML+=tr;}})();
(function(){var tb=document.querySelector('#pa tbody'),P=D.pos_all;
 for(var i=0;i<P.length;i++){var x=P[i],sel=D.plan[''+x.pos]||[];
  var tr='<tr><td>pos'+x.pos+'</td>';
  for(var k=0;k<5;k++){var base=(k===0?18.37:20.41);
   tr+='<td class="'+(x.pct[k]>base?'up':'dn')+'"'+(sel.indexOf(k)>=0?' style="font-weight:700"':'')+'>'+x.pct[k].toFixed(1)+'%</td>';}
  tr+='<td class="sm">'+x.n+'</td><td class="l sm">'+(sel.length?rng(sel):'不出手')+'</td></tr>';
  tb.innerHTML+=tr;}})();
(function(){var tb=document.querySelector('#pl tbody'),P=D.plan;
 ['1','3','4','6'].forEach(function(p){
   if(!P[p])return;var hs=P[p],k=hs.reduce(function(s,h){return s+(h===0?9:10);},0);
   var tr='<tr><td>第 '+p+' 期</td><td class="l">'+hs.join('头 + ')+'头</td><td class="l sm">'+rng(hs)+'</td><td>'+k+'</td></tr>';
   tb.innerHTML+=tr;});})();
(function(){var tb=document.querySelector('#gp tbody'),G=D.gpos;
 for(var g=0;g<5;g++){var tr='<tr><td class="l">港'+g+'头</td>';
  [1,2,3,4,6].forEach(function(pos){var v=G[g+','+pos];
   if(!v||v.n<30){tr+='<td class="sm">—</td>';return;}
   var bi=0;for(var k=1;k<5;k++){if(v.pct[k]>v.pct[bi])bi=k;}
   var hi=v.pct[bi]>=25;
   tr+='<td class="'+(hi?'up':'')+'">'+bi+'头 '+v.pct[bi].toFixed(1)+'%<br><span class="sm">n='+v.n+'</span></td>';});
  tr+='</tr>';tb.innerHTML+=tr;}})();
(function(){var R=D.det.slice().sort(function(a,b){return a.d<b.d?1:-1;});
 var per=10,pg=0,tb=document.querySelector('#dt tbody');
 function draw(){tb.innerHTML='';var s=pg*per,e=Math.min(s+per,R.length);
  for(var i=s;i<e;i++){var r=R[i];
   var tr='<tr><td class="sm">'+r.d+'</td><td>'+r.p+'</td><td>'+r.hk+'</td><td>'+r.gh+'头</td><td>'+r.pos+'</td><td class="sm">'+r.S.join('+')+'头</td><td>'+r.k+'</td><td>'+r.a+'</td><td>';
   tr+=r.hit?'<span class="tag ok">中</span>':'<span class="tag no">未中</span>';tr+='</td></tr>';tb.innerHTML+=tr;}
  document.getElementById('pg').textContent=(pg+1)+' / '+Math.ceil(R.length/per)+'　共'+R.length+'期';
  document.getElementById('pv').disabled=(pg===0);document.getElementById('nx').disabled=(e>=R.length);}
 document.getElementById('pv').onclick=function(){if(pg>0){pg--;draw();}};
 document.getElementById('nx').onclick=function(){if((pg+1)*per<R.length){pg++;draw();}};
 draw();})();
</script></body></html>"""
html=html.replace('__DATA__',json.dumps(data,ensure_ascii=False,default=int))
open('位置优化统计.html','w').write(html)
print('bytes',len(html))
