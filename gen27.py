import json
d=json.load(open('p24.json'))
def rng(hs):
    out=[]
    for h in sorted(hs):
        out.append('01-09' if h==0 else ('%d0-%d9'%(h,h)))
    return ' + '.join(out)
data=d
html = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>每期都出手·位置分档</title><style>
:root{--bg:#0d1117;--card:#161b22;--line:#232b36;--tx:#c9d1d9;--dim:#8b949e;--up:#3fb950;--dn:#f85149;--ac:#58a6ff}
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
</style></head><body><div class="wrap">
<h1>每期都出手 · 按窗口位置分档</h1>
<div class="note">硬约束：每个澳彩期都出手，不存在空档期。判定只看特码；保本线 = 码数/47；训练 2020–2023 选参，验证 2024–2026。</div>

<div class="kpi">
<div class="k hero"><div class="lb">主档（强格3头 / 弱格2头）</div><div class="vl up">57.15% 命中</div><div class="sm">均码 25.3 · 月错 8.66 期 · 月净 +31.1 · 验证 +0.51/期</div></div>
<div class="k"><div class="lb">省码档（每期 2 头）</div><div class="vl up">45.08% 命中</div><div class="sm">均码 19.3 · 月错 11.10 期 · 月净 +39.0 · 验证 +0.71/期</div></div>
</div>

<h2>一、三种码数档全实测</h2>
<div class="card"><table id="sc"><thead><tr><th class="l">档位</th><th>命中</th><th>均码</th><th>总净(注)</th><th>训练/期</th><th>验证/期</th><th>月出手</th><th>月中</th><th>月错</th><th>月净</th><th>亏月</th></tr></thead><tbody></tbody></table></div>
<div class="note">三档都是每期出手，每档每次 1657 期，可比。</div>

<h2>二、每个位置 买 1 / 2 / 3 头 的真实数据</h2>
<div class="card"><table id="ps"><thead><tr><th>位置</th><th>样本</th><th class="l">1头</th><th>命中</th><th>每期净</th><th class="l">2头</th><th>命中</th><th>每期净</th><th class="l">3头</th><th>命中</th><th>每期净</th></tr></thead><tbody></tbody></table></div>
<div class="note">第 2 期买 3 头是亏的（−0.22/期），所以第 2 期定死 2 头。第 3、4、5 期买 3 头最狠。</div>

<h2>三、主档怎么买（每期都买，号码直接照抄）</h2>
<div class="card"><table id="mp"><thead><tr><th>窗口内第几期</th><th class="l">买哪几个头</th><th class="l">号码</th><th>码数</th><th>历史命中</th></tr></thead><tbody></tbody></table></div>
<div class="note">第 1 期(0+3+4)、第 3 期(1+3+4)、第 4 期(1+2+4) 买三头；第 2、5、6 期(2 头) 买两头。表里第 6 期输出的是 2+3 头。</div>

<h2>四、主档逐期明细（每期都买，最近在上，10 期一面）</h2>
<div class="card"><table id="dt"><thead><tr><th>日期</th><th>期</th><th>港特</th><th>港头</th><th>位置</th><th class="l">买哪几头</th><th>码数</th><th>澳特</th><th>结果</th></tr></thead><tbody></tbody></table>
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
(function(){var tb=document.querySelector('#ps tbody'),P=D.pos;
 for(var i=0;i<P.length;i++){var x=P[i];
  var tr='<tr><td>pos'+x.pos+'</td><td class="sm">'+x.n+'</td>';
  ['k1','k2','k3'].forEach(function(kk){var z=x[kk];
   tr+='<td class="l">'+z.heads.join('+')+'</td><td>'+z.hr.toFixed(1)+'%</td><td class="'+(z.ev>0?'up':'dn')+'">'+(z.ev>0?'+':'')+z.ev.toFixed(2)+'</td>';});
  tr+='</tr>';tb.innerHTML+=tr;}})();
(function(){var tb=document.querySelector('#mp tbody'),M=D.main;
 var st={};D.det.forEach(function(r){var o=st[r.pos]||(st[r.pos]=[0,0]);o[0]+=r.hit;o[1]++;});
 for(var pos=1;pos<=6;pos++){var hs=M[''+pos];if(!hs)continue;
  var k=hs.reduce(function(s,h){return s+(h===0?9:10);},0);
  var o=st[pos]||[0,1];var hr=(100.0*o[0]/o[1]).toFixed(1)+'%';
  var tr='<tr><td>第 '+pos+' 期</td><td class="l">'+hs.join('头 + ')+'头</td><td class="l sm">'+rng(hs)+'</td><td>'+k+'</td><td class="up">'+hr+'</td></tr>';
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
html=html.replace('__DATA__',json.dumps(data,ensure_ascii=False,default=int))
open('每期出手统计.html','w').write(html)
print('bytes',len(html))
