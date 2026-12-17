import json
d=json.load(open('p27b.json'))
def rng(idxs):
    return ' + '.join(d['name'][i] for i in sorted(idxs))
html="""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>半头配比统计</title><style>
:root{--bg:#0d1117;--card:#161b22;--line:#232b36;--tx:#c9d1d9;--dim:#8b949e;--up:#3fb950;--dn:#f85149;--ac:#58a6ff;--warn:#e3b341}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--tx);font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;font-size:14px;line-height:1.6}
.wrap{max-width:960px;margin:0 auto;padding:14px}
h1{font-size:19px;margin:6px 0 4px;color:#fff}
h2{font-size:15px;margin:20px 0 8px;color:var(--ac);border-left:3px solid var(--ac);padding-left:8px}
.note{color:var(--dim);font-size:12px;margin-bottom:10px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px;margin-bottom:12px;overflow-x:auto}
.kpi{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
.k{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 12px}
.k .lb{color:var(--dim);font-size:12px}.k .vl{font-size:19px;font-weight:700;margin-top:2px}
.up{color:var(--up)}.dn{color:var(--dn)}.warn{color:var(--warn)}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{padding:7px 5px;border-bottom:1px solid var(--line);text-align:center;color:var(--tx);white-space:nowrap}
th{color:var(--dim);font-weight:500;font-size:12px}td.l,th.l{text-align:left}
.pager{display:flex;justify-content:space-between;align-items:center;margin-top:10px;gap:8px}
.pager button{background:#21262d;color:var(--tx);border:1px solid var(--line);border-radius:8px;padding:8px 14px;font-size:13px}
.pager button:disabled{opacity:.35}
.tag{display:inline-block;padding:1px 8px;border-radius:6px;font-size:11px}
.ok{background:rgba(63,185,80,.15);color:var(--up);border:1px solid rgba(63,185,80,.4)}
.no{background:rgba(248,81,73,.15);color:var(--dn);border:1px solid rgba(248,81,73,.4)}
.sm{font-size:12px;color:var(--dim)}
.hero{background:linear-gradient(135deg,#16241c,#161b22);border:1px solid rgba(63,185,80,.35)}
.chip{display:inline-block;padding:2px 8px;border-radius:6px;border:1px solid var(--line);margin:2px 3px;font-size:12px}
.chip.on{background:rgba(63,185,80,.18);border-color:rgba(63,185,80,.5);color:var(--up);font-weight:600}
</style></head><body><div class="wrap">
<h1>头数配比优化 · 半头分配</h1>
<div class="note">不加码数：均码 19.67，与原来一模一样。变的只是"这 20 个码落在哪些半边头上"。</div>

<div class="kpi">
<div class="k hero"><div class="lb">半头配比（稳）</div><div class="vl up">46.37%</div><div class="sm">2463 期 · 净 +5219 · 月净 +63.6 · 亏月 22/82 · 验证 +2.20/期</div></div>
<div class="k"><div class="lb">原方案（两个整头）</div><div class="vl">45.47%</div><div class="sm">2463 期 · 净 +4185 · 月净 +51.0 · 亏月 29/82 · 验证 +2.28/期</div></div>
</div>
<div class="note">同码数对比：命中 +0.9pp，总净多 +1034 注，亏损月从 29 个月降到 22 个月，训练/验证两段都为正（+2.06 / +2.20）。</div>

<h2>一、配比表（每期都买，四个半头，号码照抄）</h2>
<div class="card"><table id="mp"><thead><tr><th>港彩后第几期</th><th class="l">四个半头</th><th class="l">号码</th><th>码数</th><th>命中</th></tr></thead><tbody></tbody></table></div>
<div class="note">前三格都是"一整个头 + 三/四个半头"的混合，不是简单的两整头。0 头前半 01-05 在 23 个位置选择里出镜最多，是唯一 7 年全部高于基线的段。</div>

<h2>二、凭什么这么配：逐年稳定性</h2>
<div class="note">每格是该半头的命中率（绿色=7 年中至少 5 年高于随机基线）。只有稳的段才允许进配比，避免只靠某一年运气。</div>
<div class="card"><table id="st"><thead><tr><th>位置</th><th>01-05</th><th>06-09</th><th>10-14</th><th>15-19</th><th>20-24</th><th>25-29</th><th>30-34</th><th>35-39</th><th>40-44</th><th>45-49</th></tr></thead><tbody></tbody></table></div>

<h2>三、连错情况</h2>
<div class="card"><table id="lu"><thead><tr><th>指标</th><th>数值</th></tr></thead><tbody></tbody></table></div>

<h2>四、逐期明细（2463 期，最近在上，10 期一面）</h2>
<div class="card"><table id="dt"><thead><tr><th>日期</th><th>期</th><th>位置</th><th class="l">买哪几段</th><th>码数</th><th>澳特</th><th>结果</th></tr></thead><tbody></tbody></table>
<div class="pager"><button id="pv">上一面</button><span class="sm" id="pg"></span><button id="nx">下一面</button></div></div>
</div><script>
var D=__DATA__;
(function(){var tb=document.querySelector('#mp tbody'),P=D.ps,st=D.stab,sz=D.sz;
 for(var pos=1;pos<=6;pos++){
  var ids=P[''+pos]||[];var k=0;ids.forEach(function(i){k+=sz[i];});
  var hitnum=0,tot=0;D.det.forEach(function(r){if(r.pos===pos){tot++;hitnum+=r.hit;}});
  var tr='<tr><td>第 '+pos+' 期</td><td class="l">'+ids.map(function(i){return D.name[i];}).join(' + ')+'</td>';
  tr+='<td class="l sm">'+ids.map(function(i){return D.name[i];}).join(' + ')+'</td><td>'+k+'</td><td class="up">'+(100*hitnum/Math.max(1,tot)).toFixed(1)+'%</td></tr>';
  tb.innerHTML+=tr;}})();
(function(){var tb=document.querySelector('#st tbody'),S=D.stab;
 for(var pos=1;pos<=6;pos++){var tr='<tr><td>第 '+pos+' 期</td>';
  for(var h=0;h<10;h++){var v=S[pos+','+h];
   if(!v){tr+='<td>—</td>';continue;}
   var good=v.above>=5&&v.rate>v.base;
   tr+='<td class="'+(good?'up':'')+'"'+(good?' style="font-weight:700"':'')+'>'+v.rate.toFixed(1)+'%<br><span class="sm">'+v.above+'/'+v.tot+'</span></td>';}
  tr+='</tr>';tb.innerHTML+=tr;}})();
(function(){var tb=document.querySelector('#lu tbody');
 var rows=[['最长连错',D.lmax[0]+' 期（'+D.lmax[1]+' → '+D.lmax[2]+'）'],
           ['平均连错',D.avg_err.toFixed(2)+' 期'],
           ['最长连中',D.wmax[0]+' 期（'+D.wmax[1]+' → '+D.wmax[2]+'）'],
           ['连错分布','1期 '+D.dist[0][1]+' 段 / 2期 '+D.dist[1][1]+' / 3期 '+D.dist[2][1]+' / 4期 '+D.dist[3][1]+' / 5期 '+D.dist[4][1]+' / 6期 '+D.dist[5][1]+' / 7期 '+D.dist[6][1]+' / 8期 '+D.dist[7][1]+' / 9期 '+D.dist[8][1]+' / 10期 '+D.dist[9][1]]];
 rows.forEach(function(r){tb.innerHTML+='<tr><td class="l">'+r[0]+'</td><td class="l">'+r[1]+'</td></tr>';});})();
(function(){var R=D.det.slice().sort(function(a,b){return a.d<b.d?1:-1;});
 var per=10,pg=0,tb=document.querySelector('#dt tbody');
 function draw(){tb.innerHTML='';var s=pg*per,e=Math.min(s+per,R.length);
  for(var i=s;i<e;i++){var r=R[i];
   var tr='<tr><td class="sm">'+r.d+'</td><td>'+r.p+'</td><td>'+r.pos+'</td><td class="l sm">'+r.S.map(function(i){return D.name[i];}).join('+')+'</td><td>'+r.k+'</td><td>'+r.a+'</td><td>';
   tr+=r.hit?'<span class="tag ok">中</span>':'<span class="tag no">未中</span>';tr+='</td></tr>';tb.innerHTML+=tr;}
  document.getElementById('pg').textContent=(pg+1)+' / '+Math.ceil(R.length/per)+'　共'+R.length+'期';
  document.getElementById('pv').disabled=(pg===0);document.getElementById('nx').disabled=(e>=R.length);}
 document.getElementById('pv').onclick=function(){if(pg>0){pg--;draw();}};
 document.getElementById('nx').onclick=function(){if((pg+1)*per<R.length){pg++;draw();}};
 draw();})();
</script></body></html>"""
html=html.replace('__DATA__',json.dumps(d,ensure_ascii=False,default=int))
open('半头配比统计.html','w').write(html)
print('bytes',len(html))
