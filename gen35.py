import json
from collections import Counter
d=json.load(open('p29.json'))
R=sorted(d['det'],key=lambda r:r['d'])
def runs(seq,val):
    out=[];cur=None;st=None;prev=None
    for r in seq:
        if r.get('hit')==val:
            if cur is None: cur=1;st=r
            else: cur+=1
        else:
            if cur: out.append((cur,st,prev))
            cur=None;st=None
        prev=r
    if cur: out.append((cur,st,prev))
    return out
err=runs(R,0); win=runs(R,1); err.sort(key=lambda z:-z[0]); win.sort(key=lambda z:-z[0])
def rng2(hs):
    o=[]
    for h in sorted(hs): o.append('01-09' if h==0 else ('%d0-%d9'%(h,h)))
    return ' + '.join(o)
data=dict(grid=d['grid'],M=d['M'],chi=d['chi'],lr=d['lr'],res=d['res'],det=d['det'],
          lmax=[err[0][0],err[0][1]['d'],err[0][2]['d']],wmax=[win[0][0],win[0][1]['d'],win[0][2]['d']],
          aerr=sum(c for c,_,_ in err)/len(err),nseg=len(err))
html="""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>港头×位置 买号矩阵</title><style>
:root{--bg:#0d1117;--card:#161b22;--line:#232b36;--tx:#c9d1d9;--dim:#8b949e;--up:#3fb950;--dn:#f85149;--ac:#58a6ff;--warn:#e3b341}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--tx);font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;font-size:14px;line-height:1.6}
.wrap{max-width:980px;margin:0 auto;padding:14px}
h1{font-size:19px;margin:6px 0 4px;color:#fff}
h2{font-size:15px;margin:20px 0 8px;color:var(--ac);border-left:3px solid var(--ac);padding-left:8px}
.note{color:var(--dim);font-size:12px;margin-bottom:10px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px;margin-bottom:12px;overflow-x:auto}
.kpi{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
.k{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 12px}
.k .lb{color:var(--dim);font-size:12px}.k .vl{font-size:19px;font-weight:700;margin-top:2px}
.up{color:var(--up)}.dn{color:var(--dn)}.warn{color:var(--warn)}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{padding:6px 5px;border-bottom:1px solid var(--line);text-align:center;color:var(--tx)}
th{color:var(--dim);font-weight:500;font-size:12px}td.l,th.l{text-align:left}
.pager{display:flex;justify-content:space-between;align-items:center;margin-top:10px;gap:8px}
.pager button{background:#21262d;color:var(--tx);border:1px solid var(--line);border-radius:8px;padding:8px 14px;font-size:13px}
.pager button:disabled{opacity:.35}
.tag{display:inline-block;padding:1px 8px;border-radius:6px;font-size:11px}
.ok{background:rgba(63,185,80,.15);color:var(--up);border:1px solid rgba(63,185,80,.4)}
.no{background:rgba(248,81,73,.15);color:var(--dn);border:1px solid rgba(248,81,73,.4)}
.sm{font-size:12px;color:var(--dim)}
.hero{background:linear-gradient(135deg,#16241c,#161b22);border:1px solid rgba(63,185,80,.35)}
.mx td{padding:6px 4px}
.mx td.hd{background:rgba(88,166,255,.10);font-weight:600;color:#fff;text-align:center;border-bottom:1px solid rgba(88,166,255,.35)}
</style></head><body><div class="wrap">
<h1>港头 × 位置 → 澳头 买号矩阵</h1>
<div class="note">每期都买，每格固定 2 个头（19–20 码）。行=港彩开的头，列=港彩后的第几期。</div>

<div class="kpi">
<div class="k hero"><div class="lb">港头×位置（稳健选参）</div><div class="vl up">46.57%</div><div class="sm">2463 期 · 均码 19.4 · 净 +6030 · 月错 16.05 · 亏月 23/82</div></div>
<div class="k"><div class="lb">对照：只按位置（半头配比）</div><div class="vl">46.37%</div><div class="sm">均码 19.67 · 净 +5219 · 月错 16.11 · 亏月 22/82</div></div>
</div>

<h2>一、统计证据：港头到底带不带得动</h2>
<div class="card"><table id="ev"><thead><tr><th class="l">检验</th><th>结果</th><th class="l">结论</th></tr></thead><tbody></tbody></table></div>
<div class="note">港头单独看没有带动性（Δ 分布 18.3%–21.3%，几近均匀）；但"港头 × 第几期"的联合项极显著（LR 96.3，df 25，1% 临界值 37.7）。也就是说：信息不在港头本身，在港头配上"第几天"。 </div>

<h2>二、30 格买号表（照抄）</h2>
<div class="card"><table class="mx" id="mx"><thead><tr><th>港头＼位置</th><th>第1期</th><th>第2期</th><th>第3期</th><th>第4期</th><th>第5期</th><th>第6期</th></tr></thead><tbody></tbody></table></div>
<div class="note">点开每一格可看对应号码；粗体=该格历史命中较高。样本不足 30 期的格退回"该位置整体最优"。</div>

<h2>三、矩阵原表（港头 × 澳头，全窗口 2463 期）</h2>
<div class="card"><table id="mm"><thead><tr><th class="l">港头</th><th>澳0头</th><th>澳1头</th><th>澳2头</th><th>澳3头</th><th>澳4头</th><th>样本</th></tr></thead><tbody></tbody></table></div>

<h2>四、连错</h2>
<div class="card"><table id="lu"><thead><tr><th class="l">指标</th><th class="l">数值</th></tr></thead><tbody></tbody></table></div>

<h2>五、逐期明细（2463 期，最近在上，10 期一面）</h2>
<div class="card"><table id="dt"><thead><tr><th>日期</th><th>期</th><th>港头</th><th>位置</th><th>买</th><th>码</th><th>澳特</th><th>结果</th></tr></thead><tbody></tbody></table>
<div class="pager"><button id="pv">上一面</button><span class="sm" id="pg"></span><button id="nx">下一面</button></div></div>
</div><script>
var D=__DATA__;
function rng(hs){return hs.slice().sort(function(a,b){return a-b;}).map(function(h){return h===0?'01-09':(''+h+'0-'+h+'9');}).join(' + ');}
(function(){var tb=document.querySelector('#mx tbody'),G=D.grid,det=D.det;
 var st={};det.forEach(function(r){var k=r.gh+','+r.pos;var o=st[k]||(st[k]=[0,0]);o[0]+=r.hit;o[1]++;});
 for(var g=0;g<5;g++){var tr='<tr><td class="hd">港'+g+'头</td>';
  for(var p=1;p<=6;p++){var hs=G[g+','+p];var k=hs.reduce(function(s,h){return s+(h===0?9:10);},0);
   var o=st[g+','+p]||[0,1];var hr=100.0*o[0]/o[1];
   tr+='<td'+(hr>=50?' style="font-weight:700;color:#3fb950"':'')+'>'+hs.join('+')+'头<br><span class="sm">'+k+'码 '+(o[1]>=30?hr.toFixed(0)+'%':'—')+'</span><br><span class="sm">'+rng(hs)+'</span></td>';}
  tr+='</tr>';tb.innerHTML+=tr;}})();
(function(){var tb=document.querySelector('#ev tbody');
 var rows=[['港头 → 澳头 卡方（df16）',D.chi.toFixed(1),'不显著（1%临界 26.3）'],
  ['位置+港头 交互 LR（df25）',D.lr.toFixed(1),'极显著（1%临界 37.7）'],
  ['Δ=澳头−港头 极值','18.3% ~ 21.3%','近乎均匀，无跟随'],
  ['本方案月错',D.res.merr.toFixed(2)+' 期','对照 16.38（两整头）']];
 rows.forEach(function(r){tb.innerHTML+='<tr><td class="l">'+r[0]+'</td><td>'+r[1]+'</td><td class="l sm">'+r[2]+'</td></tr>';});})();
(function(){var tb=document.querySelector('#mm tbody'),M=D.M;
 for(var g=0;g<5;g++){var tot=0;for(var k=0;k<5;k++)tot+=M[g][k];
  var tr='<tr><td class="l">港'+g+'头</td>';
  for(var k=0;k<5;k++){var p=100.0*M[g][k]/tot;var base=(k===0?18.37:20.41);
   tr+='<td class="'+(p>base?'up':'dn')+'">'+p.toFixed(1)+'%</td>';}
  tr+='<td class="sm">'+tot+'</td></tr>';tb.innerHTML+=tr;}})();
(function(){var tb=document.querySelector('#lu tbody');
 var rows=[['最长连错',D.lmax[0]+' 期（'+D.lmax[1]+' → '+D.lmax[2]+'）'],['平均连错',D.aerr.toFixed(2)+' 期'],['最长连中',D.wmax[0]+' 期（'+D.wmax[1]+' → '+D.wmax[2]+'）']];
 rows.forEach(function(r){tb.innerHTML+='<tr><td class="l">'+r[0]+'</td><td class="l">'+r[1]+'</td></tr>';});})();
(function(){var R=D.det.slice().sort(function(a,b){return a.d<b.d?1:-1;});
 var per=10,pg=0,tb=document.querySelector('#dt tbody');
 function draw(){tb.innerHTML='';var s=pg*per,e=Math.min(s+per,R.length);
  for(var i=s;i<e;i++){var r=R[i];
   var tr='<tr><td class="sm">'+r.d+'</td><td>'+r.p+'</td><td>'+r.gh+'头</td><td>'+r.pos+'</td><td class="sm">'+r.S.join('+')+'</td><td>'+r.k+'</td><td>'+r.a+'</td><td>';
   tr+=r.hit?'<span class="tag ok">中</span>':'<span class="tag no">未中</span>';tr+='</td></tr>';tb.innerHTML+=tr;}
  document.getElementById('pg').textContent=(pg+1)+' / '+Math.ceil(R.length/per)+'　共'+R.length+'期';
  document.getElementById('pv').disabled=(pg===0);document.getElementById('nx').disabled=(e>=R.length);}
 document.getElementById('pv').onclick=function(){if(pg>0){pg--;draw();}};
 document.getElementById('nx').onclick=function(){if((pg+1)*per<R.length){pg++;draw();}};
 draw();})();
</script></body></html>"""
html=html.replace('__DATA__',json.dumps(data,ensure_ascii=False,default=int))
open('港头位置矩阵.html','w').write(html)
print('bytes',len(html))
