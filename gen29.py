import json
d=json.load(open('p25.json'))
def rng(hs):
    o=[]
    for h in sorted(hs): o.append('01-09' if h==0 else ('%d0-%d9'%(h,h)))
    return ' + '.join(o)
html="""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>全量每期统计</title><style>
:root{--bg:#0d1117;--card:#161b22;--line:#232b36;--tx:#c9d1d9;--dim:#8b949e;--up:#3fb950;--dn:#f85149;--ac:#58a6ff;--warn:#e3b341}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--tx);font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;font-size:14px;line-height:1.6}
.wrap{max-width:940px;margin:0 auto;padding:14px}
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
.fix{background:rgba(227,179,65,.08);border:1px solid rgba(227,179,65,.35);border-radius:10px;padding:10px 12px;margin-bottom:12px;font-size:13px;color:#e3b341}
</style></head><body><div class="wrap">
<h1>全量每期统计（已补回港彩当天的澳彩期）</h1>
<div class="fix"><b>口径修正：</b>原统计只取"港彩日之后"，把港彩开奖当天（每周二、四、六）的澳彩期整段漏掉，共 806 期。现在改成"港彩当天起、到下一个港彩日之前"，澳彩每期都进样本：805 个窗口、<b>2463 期</b>。</div>
<div class="note">只看特码；保本线=码数/47；训练 2020–2023、验证 2024–2026。</div>
<div class="kpi">
<div class="k hero"><div class="lb">每期都买 2 头 · 全样本选参</div><div class="vl up">45.41%</div><div class="sm">2463 期 · 均码 19.7 · 净 +4185 · 训练+1.24 / 验证+2.28</div></div>
<div class="k"><div class="lb">每月（30 期都买）</div><div class="vl">月净 +51.0</div><div class="sm">月中 13.66 · 月错 16.38 · 亏损月 29/82</div></div></div>

<h2>一、六个方案实测（每期都出手）</h2>
<div class="card"><table id="sc"><thead><tr><th class="l">方案</th><th>命中</th><th>均码</th><th>净(注)</th><th>训练/期</th><th>验证/期</th><th>月出手</th><th>月中</th><th>月错</th><th>月净</th><th>亏月</th></tr></thead><tbody></tbody></table></div>
<div class="note">月出手 30 期是因为澳彩每天都开；月错 16.38 对应每期错 54.6%，和月出手 20 时的 11.1（55%）是同一水平，不是变差。</div>

<h2>二、每个位置（从港彩当天算起）开什么头最多</h2>
<div class="card"><table id="pa"><thead><tr><th>位置</th><th>澳0头</th><th>澳1头</th><th>澳2头</th><th>澳3头</th><th>澳4头</th><th>样本</th><th class="l">买2头</th></tr></thead><tbody></tbody></table></div>
<div class="note">关键翻转：0 头凸起的不是"港彩当天"，而是<b>港彩次日</b>（24.7%）；港彩当天反而是 4 头 22.3%、1 头 21.8% 领先，0 头最低 18.8%。</div>

<h2>三、每个位置买 1 / 2 / 3 头 的真实数据</h2>
<div class="card"><table id="ps"><thead><tr><th>位置</th><th>样本</th><th class="l">1头</th><th>命中</th><th>每期净</th><th class="l">2头</th><th>命中</th><th>每期净</th><th class="l">3头</th><th>命中</th><th>每期净</th></tr></thead><tbody></tbody></table></div>

<h2>四、买号表（每期都买，照抄即可）</h2>
<div class="card"><table id="mp"><thead><tr><th>港彩后第几期</th><th class="l">买哪两个头</th><th class="l">号码</th><th>码数</th><th>历史命中</th></tr></thead><tbody></tbody></table></div>
<div class="note">第 1 期=港彩开奖当天那期澳彩，第 2 期=次日，依此类推；第 6 期含"6 期及以后"。</div>

<h2>五、逐期明细（2463 期，最近在上，10 期一面）</h2>
<div class="card"><table id="dt"><thead><tr><th>日期</th><th>期</th><th>港特</th><th>港头</th><th>位置</th><th class="l">买</th><th>码数</th><th>澳特</th><th>结果</th></tr></thead><tbody></tbody></table>
<div class="pager"><button id="pv">上一面</button><span class="sm" id="pg"></span><button id="nx">下一面</button></div></div>
</div><script>
var D=__DATA__;
function rng(hs){var a=hs.slice().sort(function(x,y){return x-y;}).map(function(h){return h===0?'01-09':(''+h+'0-'+h+'9');});return a.join(' + ');}
(function(){var tb=document.querySelector('#sc tbody'),S=D.sch;
 for(var i=0;i<S.length;i++){var t=S[i][0],x=S[i][1];
  var tr='<tr><td class="l">'+t+'</td><td class="'+(x.hr>50?'up':'')+'">'+x.hr.toFixed(2)+'%</td><td>'+x.k.toFixed(1)+'</td>';
  tr+='<td class="'+(x.net>0?'up':'dn')+'">'+(x.net>0?'+':'')+x.net+'</td><td>'+x.tr_ev.toFixed(2)+'</td>';
  tr+='<td class="'+(x.te_ev>0?'up':'dn')+'">'+x.te_ev.toFixed(2)+'</td><td>'+x.nm+'</td><td>'+x.mhit.toFixed(2)+'</td><td>'+x.merr.toFixed(2)+'</td>';
  tr+='<td class="'+(x.mnet>0?'up':'dn')+'">'+(x.mnet>0?'+':'')+x.mnet.toFixed(1)+'</td><td>'+x.bad+'/'+x.nm+'</td></tr>';
  tb.innerHTML+=tr;}})();
(function(){var tb=document.querySelector('#pa tbody'),P=D.pos,M=D.main;
 for(var i=0;i<P.length;i++){var x=P[i],sel=M[''+x.pos]||[];
  var tr='<tr><td>第 '+x.pos+' 期</td>';
  for(var k=0;k<5;k++){var base=(k===0?18.37:20.41);
   tr+='<td class="'+(x.pct[k]>base?'up':'dn')+'"'+(sel.indexOf(k)>=0?' style="font-weight:700"':'')+'>'+x.pct[k].toFixed(1)+'%</td>';}
  tr+='<td class="sm">'+x.n+'</td><td class="l sm">'+(sel.length?rng(sel):'—')+'</td></tr>';
  tb.innerHTML+=tr;}})();
(function(){var tb=document.querySelector('#ps tbody'),P=D.pos;
 for(var i=0;i<P.length;i++){var x=P[i];
  var tr='<tr><td>第 '+x.pos+' 期</td><td class="sm">'+x.n+'</td>';
  ['k1','k2','k3'].forEach(function(kk){var z=x[kk];
   tr+='<td class="l">'+z.heads.join('+')+'</td><td>'+z.hr.toFixed(1)+'%</td><td class="'+(z.ev>0?'up':'dn')+'">'+(z.ev>0?'+':'')+z.ev.toFixed(2)+'</td>';});
  tr+='</tr>';tb.innerHTML+=tr;}})();
(function(){var tb=document.querySelector('#mp tbody'),M=D.main;
 var st={};D.det.forEach(function(r){var o=st[r.pos]||(st[r.pos]=[0,0]);o[0]+=r.hit;o[1]++;});
 for(var pos=1;pos<=6;pos++){var hs=M[''+pos];if(!hs)continue;
  var k=hs.reduce(function(s,h){return s+(h===0?9:10);},0);
  var o=st[pos]||[0,1];var tr='<tr><td>第 '+pos+' 期</td><td class="l">'+hs.join('头 + ')+'头</td><td class="l sm">'+rng(hs)+'</td><td>'+k+'</td><td class="up">'+(100.0*o[0]/o[1]).toFixed(1)+'%</td></tr>';
  tb.innerHTML+=tr;}})();
(function(){var R=D.det.slice().sort(function(a,b){return a.d<b.d?1:-1;});
 var per=10,pg=0,tb=document.querySelector('#dt tbody');
 function draw(){tb.innerHTML='';var s=pg*per,e=Math.min(s+per,R.length);
  for(var i=s;i<e;i++){var r=R[i];
   var tr='<tr><td class="sm">'+r.d+'</td><td>'+r.p+'</td><td>'+r.hk+'</td><td>'+r.gh+'头</td><td>'+r.pos+'</td><td class="l sm">'+r.S.join('+')+'</td><td>'+r.k+'</td><td>'+r.a+'</td><td>';
   tr+=r.hit?'<span class="tag ok">中</span>':'<span class="tag no">未中</span>';tr+='</td></tr>';tb.innerHTML+=tr;}
  document.getElementById('pg').textContent=(pg+1)+' / '+Math.ceil(R.length/per)+'　共'+R.length+'期';
  document.getElementById('pv').disabled=(pg===0);document.getElementById('nx').disabled=(e>=R.length);}
 document.getElementById('pv').onclick=function(){if(pg>0){pg--;draw();}};
 document.getElementById('nx').onclick=function(){if((pg+1)*per<R.length){pg++;draw();}};
 draw();})();
</script></body></html>"""
html=html.replace('__DATA__',json.dumps(d,ensure_ascii=False,default=int))
open('全量每期统计.html','w').write(html)
print('bytes',len(html))
