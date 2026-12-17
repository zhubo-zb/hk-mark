# -*- coding: utf-8 -*-
import json
R=json.load(open('ringmat.json'))
N9=json.load(open('final9.json'))['next9']
D=dict(mo=R['mo'],hk=R['hk'],next=N9)
DATA=json.dumps(D)
H='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>多环与矩阵：看图找规律</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0f14;color:#e6edf3;font:14px/1.6 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:14px 10px 44px}
.wrap{max-width:760px;margin:0 auto}
h1{font-size:18px;line-height:1.4}
.sub{color:#8b98a5;font-size:12px;margin-top:6px}
h2{font-size:15px;margin:26px 0 8px;padding-left:8px;border-left:3px solid #f0b429}
.lead{background:linear-gradient(135deg,#16202b,#0d151d);border:1px solid #23384c;border-radius:12px;padding:14px;margin-top:12px}
.lead p{margin:8px 0;font-size:13.5px}
.card{background:#0f1a25;border:1px solid #1c2c3a;border-radius:12px;padding:12px;margin-top:10px}
table{width:100%;border-collapse:collapse;font-size:12px;margin-top:8px}
th,td{padding:6px 5px;border-bottom:1px solid #1a2633;text-align:right}
th:first-child,td:first-child{text-align:left}
th{color:#7d8b99;font-size:11px;font-weight:500}
.g{color:#5ce1a4}.r{color:#ff6b6b}.y{color:#f0b429}.dim{color:#7d8b99}
.hm{display:grid;gap:2px;margin-top:8px}
.cell{height:10px;border-radius:2px}
.axis{display:flex;font-size:9px;color:#5d6b78;margin-top:3px;justify-content:space-between}
.legend{display:flex;gap:12px;font-size:11px;color:#7d8b99;margin-top:8px;flex-wrap:wrap}
.legend i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:4px}
.grid7{display:grid;grid-template-columns:repeat(7,1fr);gap:3px;margin-top:8px}
.g7{aspect-ratio:1;display:flex;align-items:center;justify-content:center;font-size:10px;border-radius:4px;color:#dfe7ef}
.code{display:flex;flex-wrap:wrap;gap:4px;margin-top:8px}
.code i{width:23px;height:20px;line-height:20px;text-align:center;font-style:normal;font-size:11px;background:#16232f;border-radius:4px;color:#9fb0bf}
.zod{display:flex;gap:6px;flex-wrap:wrap;margin-top:7px}
.zod b{background:#1b2a38;color:#f0b429;border-radius:6px;padding:2px 9px;font-size:13px}
.sel{outline:1px solid #f0b429;outline-offset:-1px}
</style></head><body><div class="wrap">
<h1>多环 + 矩阵：把 49 码排成环、排成 7×7，看看规律在不在</h1>
<div class="sub">澳彩 2461 期 · 港彩 814 期 ｜ 色块 = 命中率减去该环位真实随机基线</div>
<div class="lead" id="lead"></div>

<h2>一、环位矩阵（横轴 = 滞后期数，纵轴 = 环宽 k）</h2>
<div class="card"><div class="sub" id="mtitle">澳彩</div><div id="hm_mo"></div>
<div class="axis"><span>lag 1</span><span>lag 30</span></div></div>
<div class="card"><div class="sub">港彩</div><div id="hm_hk"></div>
<div class="axis"><span>lag 1</span><span>lag 30</span></div></div>
<div class="legend"><span><i style="background:#ff6b6b"></i>高于基线（看起来"有规律"）</span><span><i style="background:#3a4654"></i>等于基线</span><span><i style="background:#4a90d9"></i>低于基线</span></div>
<div class="sub">每格是"用 lag 期前的环位，预测本期环位"的命中率减基线。红块如果成片，说明真有结构；散点式的红块就是抽签。</div>

<h2>二、为什么这张表一开始会骗人：环位不等长</h2>
<table><thead><tr><th>环宽 k</th><th>每环位码数</th><th>表面 1/k</th><th>真实基线</th><th>保本线</th></tr></thead><tbody id="t2"></tbody></table>
<div class="sub">49 除以 9 除不尽：4 个环位是 6 码、5 个环位是 5 码。模型总挑码数多的那个环位，命中率自然从 11.11% 抬到 11.90%——<b>你以为发现了规律，其实只是挑了个更胖的靶子</b>。按码数加权后，澳彩全表平均 16.57% 对基线 16.52%，只高 0.05 个点。</div>

<h2>三、7×7 格盘：49 个数各自落了几个</h2>
<div class="card"><div class="sub">澳彩特码落点热力（红 = 出现多）</div><div class="grid7" id="g7_mo"></div></div>
<div class="card"><div class="sub">港彩特码落点热力</div><div class="grid7" id="g7_hk"></div></div>

<h2>四、矩阵平移：上一期那个格子，下一期会去哪</h2>
<div class="card"><div class="sub">澳彩：偏移 (行,列) 网格，红 = 命中率高于 2.04%</div><div id="off_mo"></div>
<div class="axis"><span>列 −6</span><span>列 +6</span></div></div>
<div class="sub" id="offtxt"></div>

<h2>五、结论</h2>
<div class="card" id="end"></div>

<h2>六、澳彩 347 期（今晚 21:32）</h2>
<div class="card" id="c1"></div>
</div>
<script>
var D='''+DATA+''';
function col(v,lo,hi){ // 0..1 -> 颜色
 if(v>0.5){var t=(v-0.5)*2; return 'rgba(255,107,107,'+(0.15+0.85*t)+')';}
 var t=(0.5-v)*2; return 'rgba(74,144,217,'+(0.12+0.75*t)+')';}
function heat(id,d){
 var ks=d.ring.ks,lags=d.ring.lags,H=d.ring.hits,B=d.ring.base;
 var el=document.getElementById(id);
 el.className='hm'; el.style.gridTemplateColumns='28px repeat('+lags.length+',1fr)';
 var html='<div></div>';
 for(var j=0;j<lags.length;j++) html+='<div style="font-size:8px;color:#5d6b78;text-align:center">'+(lags[j]%2?lags[j]:'')+'</div>';
 for(var i=0;i<ks.length;i++){
   html+='<div style="font-size:10px;color:#7d8b99;line-height:14px">k'+(ks[i])+'</div>';
   for(var j=0;j<lags.length;j++){
     var df=H[i][j]-B[i][j];
     var v=Math.max(0,Math.min(1,0.5+df/0.08));
     html+='<div class="cell" style="background:'+col(v)+'"></div>';
   }
 }
 el.innerHTML=html;
}
function g7(id,d){
 var f=d.freq,mx=Math.max.apply(null,f.flat()),mn=Math.min.apply(null,f.flat());
 var el=document.getElementById(id),html='';
 for(var r=0;r<7;r++)for(var c=0;c<7;c++){
   var n=r*7+c+1,v=(f[r][c]-mn)/(mx-mn+1e-9);
   html+='<div class="g7" style="background:rgba(240,180,41,'+(0.08+0.62*v)+');color:'+(v>0.6?'#1a1206':'#cfd8e2')+';display:flex;flex-direction:column;align-items:center;justify-content:center;line-height:1.15"><span>'+n+'</span><span style="font-size:9px;opacity:.8">'+f[r][c]+'</span></div>';
 }
 el.innerHTML=html;
}
function offgrid(id,d){
 var g=d.grid,el=document.getElementById(id);
 el.className='hm'; el.style.gridTemplateColumns='repeat(13,1fr)';
 var html='';
 for(var i=0;i<13;i++)for(var j=0;j<13;j++){
   var v=Math.max(0,Math.min(1,0.5+(g[i][j]-0.0204)/0.02));
   html+='<div class="cell" style="background:'+col(v)+(i==6&&j==6?';outline:1px solid #f0b429':'')+'"></div>';
 }
 el.innerHTML=html;
}
(function(){
 var mo=D.mo,hk=D.hk;
 document.getElementById('lead').innerHTML=
  '<p>① 环位全表：k=3~12 × lag=1~30，共 300 个组合。澳彩平均 16.57% 对加权基线 16.52%，港彩 16.15% 对 16.13%。</p>'+
  '<p>② 表面上的"+1 点"来自<b class="y">环位不等长</b>：49÷9 除不尽，模型总挑 6 码的胖环位。</p>'+
  '<p>③ 7×7 格盘最优偏移 2.52%（澳彩）、3.20%（港彩），置换 p=<b class="r">0.953 / 0.667</b>。</p>'+
  '<p>④ 上期号码重复率 2.07% / 1.72%，随机线 2.04%——连"重复"都没有偏好。</p>';
 heat('hm_mo',mo); heat('hm_hk',hk); g7('g7_mo',mo); g7('g7_hk',hk); offgrid('off_mo',mo);
 var t2=document.getElementById('t2');
 [[3,0],[5,0],[7,0],[9,0],[11,0],[13,0]].forEach(function(r){
   var k=r[0];var c=[];for(var x=1;x<=49;x++)c.push((x-1)%k);
   var maxc=0,minc=99;for(var i=0;i<k;i++){var n=c.filter(function(y){return y==i}).length;maxc=Math.max(maxc,n);minc=Math.min(minc,n);}
   var idx=mo.ring.ks.indexOf(k), bm=0;
   if(idx>=0){var sum=0;for(var j=0;j<mo.ring.lags.length;j++)sum+=mo.ring.base[idx][j];bm=sum/mo.ring.lags.length;}
   var tr=document.createElement('tr');
   tr.innerHTML='<td>k='+k+'</td><td class="dim">'+minc+'~'+maxc+' 码</td><td class="dim">'+(100/k).toFixed(2)+'%</td>'+
     (idx>=0?'<td class="y">'+(100*bm).toFixed(2)+'%</td><td class="r">'+(100*bm*49/46).toFixed(2)+'%</td>':'<td class="dim">—</td><td class="dim">—</td>');
   t2.appendChild(tr)});
 document.getElementById('offtxt').innerHTML='澳彩 169 个偏移里最优 2.52%，而把号码序列打乱 300 次、每次也取最优，噪音中位 '+((100*mo.off.med).toFixed(2))+'%、95% 位 '+((100*mo.off.p95).toFixed(2))+'%、最高 '+((100*mo.off.mx).toFixed(2))+'%。真实最优连噪音中位都没到。';
 document.getElementById('end').innerHTML=
  '<p><b>1. 环和矩阵都没有秘密。</b>把 49 码按任意环宽切开、隔任意期数看、排成任意方格再平移，全部落在随机线正负 0.1 个点内。这不是"没找对环"，是环本身不携带信息。</p>'+
  '<p><b>2. 唯一真实的规律是"块头"。</b>任何"押一个环位"的玩法，保本线 = 该环位码数/46；只要码数是随机挑的，长期就是 −1.9% 起步。模型能把码数挑得更"胖"（6 码 vs 5 码），那就从 −1.9% 变成 −1.3%，仅此而已。</p>'+
  '<p><b>3. 7×7 格盘的深浅是真随机。</b>澳彩卡方 49.7（df=48，p=0.404）完全正常；港彩卡方 68.1（p=0.030），最高 8 号 27 次、最低 37 号 5 次——但 49 格里至少冒出一个 p<0.03 的概率约 26%，是极值不是规律。</p>'+
  '<p><b>3b. 唯一擦边的格子：澳彩 k=9 lag=7 命中 13.14%，对真实保本 12.68%，只高 0.46 个点，置换 p=0.164；同规则在港彩只有 10.59%，远低于 12.68%。连单盘可用都算不上。</p>'+

  '<p><b>4. 还想继续找的话，环/矩阵这条路可以收起来了。</b>真正还没试的是"号码与期号的耦合"——比如某些期号固定不出某些号，但那是查表不是建模，而且样本一薄就会假阳性。</p>';
 var z=D.next.zs.map(function(x){return '<b>'+x+'</b>'}).join('');
 var c=D.next.codes.map(function(x){return '<i>'+(x<10?'0':'')+x+'</i>'}).join('');
 document.getElementById('c1').innerHTML='<div class="sub">冷50+概率名次和 / 连错 2 期停 1 期</div><div class="zod">'+z+'</div><div class="code">'+c+'</div><div class="sub" style="margin-top:8px">共 '+D.next.codes.length+' 码</div>';
})();
</script></body></html>'''
open('多环与矩阵.html','w').write(H); print('ok',len(H))
