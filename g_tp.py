# -*- coding: utf-8 -*-
import json
A = json.load(open('tprel.json'))
B = json.load(open('tprel2.json'))
ORDER = ['鼠', '牛', '虎', '兔', '龙', '蛇', '马', '羊', '猴', '鸡', '狗', '猪']
D = dict(mo=A['mo'], hk=A['hk'], B=B, ORDER=ORDER)

H = '''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>特码与平码</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0f14;color:#e6edf3;font:14px/1.62 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:14px 10px 44px}
.wrap{max-width:760px;margin:0 auto}
h1{font-size:18px;line-height:1.42}
.sub{color:#8b98a5;font-size:12px;margin-top:6px}
h2{font-size:15px;margin:26px 0 8px;padding-left:8px;border-left:3px solid #f0b429}
.lead{background:linear-gradient(135deg,#16202b,#0d151d);border:1px solid #23384c;border-radius:12px;padding:14px;margin-top:12px}
.lead p{margin:8px 0;font-size:13.5px}
.card{background:#0f1a25;border:1px solid #1c2c3a;border-radius:12px;padding:12px;margin-top:10px}
table{width:100%;border-collapse:collapse;font-size:11.5px;margin-top:8px}
th,td{padding:6px 3px;border-bottom:1px solid #1a2633;text-align:right}
th:first-child,td:first-child{text-align:left}
th{color:#7d8b99;font-size:10px;font-weight:500;line-height:1.3}
.g{color:#5ce1a4}.r{color:#ff6b6b}.y{color:#f0b429}.dim{color:#7d8b99}
.balls{display:flex;gap:5px;flex-wrap:wrap;margin-top:9px;align-items:center}
.balls i{width:26px;height:26px;line-height:26px;text-align:center;font-style:normal;font-size:12px;border-radius:50%;background:#1d2b3a;color:#c8d6e2}
.balls i.sp{background:#7a2b2b;color:#ffd9d9}
.balls b{color:#7d8b99;font-size:10.5px;margin:0 3px}
.zod{display:flex;gap:5px;flex-wrap:wrap;margin-top:6px}
.zod b{background:#1b2a38;color:#f0b429;border-radius:5px;padding:1px 8px;font-size:12px}
.zod b.hit{background:#3a2a12;color:#ffd48a}
.hm{display:grid;grid-template-columns:18px repeat(12,1fr);gap:1px;margin-top:8px;align-items:center}
.hm div{height:14px;border-radius:1px}
.hm span{font-size:8.5px;color:#7d8b99;text-align:center}
.bars{display:flex;align-items:flex-end;gap:3px;height:70px;margin-top:10px}
.bars div{flex:1;background:#33506b;border-radius:2px 2px 0 0;position:relative}
.bars em{position:absolute;bottom:-14px;left:0;right:0;text-align:center;font-style:normal;font-size:8.5px;color:#7d8b99}
.note{font-size:11.5px;color:#7d8b99;margin-top:9px;line-height:1.75}
.warn{border-left:3px solid #ff6b6b;padding-left:9px}
</style></head><body><div class="wrap">
<h1>逆向：从"这期开鸡、下期开牛"往回查</h1>
<div class="sub">特码 vs 平码 · 上一期 vs 这一期 · 内部随机标签对照</div>
<div class="lead" id="lead"></div>

<h2>一、先把 345、346 两期摊开</h2>
<div class="card" id="inst"></div>
<div class="note" id="instn"></div>

<h2>二、同期：特码和平码之间到底有没有关系</h2>
<table><thead><tr><th>关系</th><th>实测</th><th>随机挑一个当特码</th><th>p</th></tr></thead><tbody id="t1"></tbody></table>
<div class="note">这一栏是最干净的对照：<b>同一期的 7 个号码不动，只把"谁当特码"随机换一个</b>，重算同样的统计。如果真特码和平码之间有特殊关系，实测值就该明显偏离这一列。</div>

<h2>三、为什么一期里会同时有牛又有鸡</h2>
<div class="card">
<div class="sub">7 个号里出现几个不同生肖（澳彩 2461 期）</div>
<div class="bars" id="bars"></div>
<div class="note" id="n3"></div>
</div>

<h2>四、生肖转移：上期特肖 → 本期特肖</h2>
<div class="card"><div id="heat"></div>
<div class="note">12×12 转移表，澳彩 2461 期共 2460 次转移，每格期望 17.1。卡方 p=<b class="dim" id="tpz"></b>；"鸡→牛"这一格实际出现 <b>19</b> 次，期望 17.1 —— <b>这就是"上期鸡本期牛"的全部真相</b>。</div></div>
<div class="card"><div class="sub">上期特肖 = 牛 之后，下一期开什么（澳彩 209 次，期望 17.4/肖）</div>
<div class="bars" id="bars2"></div></div>

<h2>五、跨期：上一期号码到这一期</h2>
<div class="card" id="lag"></div>

<h2>六、结论</h2>
<div class="card" id="end"></div>
</div>
<script>
var D=''' + json.dumps(D, ensure_ascii=False) + ''';
(function(){
 var mo=D.mo,B=D.B,ORD=D.ORDER;
 document.getElementById('lead').innerHTML=
  '<p>① 你把 345 期（特 46 鸡）和 346 期（特 18 牛）摆在一起问"为什么"——查下来：<b>"鸡→牛"这一格在 12×12 表里出现 19 次，期望 17.1 次</b>。就是个正常抖动。</p>'+
  '<p>② 特码与平码的六项关系，全部和"随机挑一个当特码"一致：最近平码距离 p=0.965、同尾 p=0.848、邻号 p=0.065（擦边）。</p>'+
  '<p>③ 一期里同时出现多个生肖是<b>必然而非异常</b>：7 个号平均覆盖 <b>5.67 个生肖</b>。</p>'+
  '<p>④ 生肖转移整体卡方 p=<b>0.9938</b>。澳彩的生肖序列<b class="r">没有记忆</b>。</p>';
 var d3=B.d345,d4=B.d346;
 function bl(ns,sp){return '<div class="balls">'+ns.map(function(n){return '<i>'+(n<10?'0':'')+n+'</i>'}).join('')+'<b>+</b><i class="sp">'+(sp<10?'0':'')+sp+'</i></div>'};
 function zl(zs,sp){return '<div class="zod">'+zs.map(function(z){return '<b>'+(z===sp?'':'')+z+'</b>'}).join('')+'<b class="hit">特 '+sp+'</b></div>'};
 document.getElementById('inst').innerHTML=
  '<div class="sub">'+d3.issue+'（'+d3.date+'）</div>'+bl(d3.nums,d3.sp)+zl(d3.zod,d3.spz)+
  '<div class="sub" style="margin-top:12px">'+d4.issue+'（'+d4.date+'）</div>'+bl(d4.nums,d4.sp)+zl(d4.zod,d4.spz);
 document.getElementById('instn').innerHTML='两期摆在一起看：<b>345 期的平码里就已经有一个"牛"（30 号），346 期的平码里也有一个"牛"（30 号）</b>，同时还有龙羊猪虎猴。所以"鸡和牛"不是谁推出谁，而是每期 7 个号本来就会摊开 5~6 个不同生肖。';
 var names={near:'特码到最近平码的距离',avg:'到 6 个平码的平均距离',
  tail:'特码尾数在平码尾数里出现',near1:'特码与某平码相邻（±1）',
  wrap1:'特码与某平码相邻（含 49/1 接回）',mult7:'特码是 7 的倍数'};
 var t1='';
 Object.keys(names).forEach(function(k){
  var r=mo.real[k], nl=mo.null[k];
  var unit=(k==='near'||k==='avg')?'':'%';
  var mul=(unit==='%')?100:1;
  t1+='<tr><td style="font-size:11px">'+names[k]+'</td><td>'+(r*mul).toFixed(2)+unit+'</td>'+
      '<td class="dim">'+(nl.med*mul).toFixed(2)+unit+'</td>'+
      '<td class="'+(nl.p<0.05?'g':(nl.p<0.1?'y':'dim'))+'">'+nl.p.toFixed(3)+'</td></tr>';
 });
 document.getElementById('t1').innerHTML=t1;
 var dd=B.diffdist, sd=B.simdist, mx=Math.max.apply(null,dd);
 var h='';
 for(var i=3;i<=7;i++){
  h+='<div style="height:'+(dd[i]/mx*100)+'%;background:#2f6b52"><em>'+i+' 肖<br>'+dd[i]+'</em></div>';
 }
 document.getElementById('bars').innerHTML=h;
 document.getElementById('n3').innerHTML='实测平均 <b>'+B.mean_diff+' 个不同生肖</b>，无放回随机抽 7 个号的模拟是 '+B.mean_sim+' —— 实测反而更集中一点。分布上 6 肖最多（'+dd[6]+' 次）、7 肖全不同 '+dd[7]+' 次、5 肖 '+dd[5]+' 次。<br><b>所以"这期特码是牛，可平码里还有龙羊猪虎猴"不是异常，是必然而已。</b>特肖同时出现在平码里的概率 37.4%，随机标签对照 36.7%，也一样。';
 var T=B.trans, mx2=0, mn2=999;
 T.forEach(function(r){r.forEach(function(v){if(v>mx2)mx2=v;if(v<mn2)mn2=v})});
 var ht='<div class="hm">';
 ht+='<div></div>'+ORD.map(function(z){return '<span>'+z+'</span>'}).join('');
 for(var i=0;i<12;i++){
  ht+='<div style="font-size:8.5px;color:#7d8b99;text-align:center">'+ORD[i]+'</div>';
  for(var j=0;j<12;j++){
   var v=(T[i][j]-mn2)/((mx2-mn2)||1);
   ht+='<div style="background:rgba(240,180,41,'+(0.04+0.88*Math.pow(v,0.7))+'"></div>';
  }
 }
 ht+='</div>';
 document.getElementById('heat').innerHTML=ht;
 document.getElementById('tpz').textContent=B.trans_p;
 var an=mo.after_niu, cmax=Math.max.apply(null,an.cnt), cmin=Math.min.apply(null,an.cnt), h2='';
 an.cnt.forEach(function(c,i){
  h2+='<div style="height:'+(c/cmax*100)+'%;background:'+(c===cmin?'#7a3b3b':'#33506b')+'"><em>'+ORD[i]+'<br>'+c+'</em></div>';
 });
 document.getElementById('bars2').innerHTML=h2;
 var lg=mo.lag1;
 document.getElementById('lag').innerHTML=
  '<table><tbody>'+
  '<tr><td>上期特码 → 本期特码，平均距离</td><td>'+lg.real_mean+'</td><td class="dim">打乱后 '+lg.null_mean+'</td></tr>'+
  '<tr><td>连续两期特码完全相同</td><td>'+(lg.real_same*100).toFixed(2)+'%</td><td class="dim">随机 '+(lg.null_same*100).toFixed(2)+'%</td></tr>'+
  '</tbody></table>'+
  '<div class="note">随机期望是 1/49 = 2.04%，实测 2.07% —— 连"重号"这种事都不比随机多。</div>';
 document.getElementById('end').innerHTML=
  '<p><b>1. 特码是"事后贴标签"的。</b>7 个球都是从同一个滚筒摇出来的，摇完才规定第 7 个叫特码。所以"用平码推特码"这个问题的答案只有一句：平码能告诉你的，是"它们跟特码属于同一次抽样"，没有别的。</p>'+
  '<p><b>2. 生肖序列没有记忆。</b>12×12 转移表卡方 p=0.9938，"鸡→牛"19 次对期望 17.1；"牛之后开什么"209 次里，12 个肖最多的 22 次、最少的 13 次，期望 17.4。<b>上期开什么，不会让这期偏向任何一肖。</b></p>'+
  '<p><b>3. 唯一真实的结构是"重叠"。</b>每期 7 个号平均覆盖 5.67 个生肖，约 4.3 个号共用生肖；特肖有 37.4% 的概率同时出现在平码里。这是抽样的必然结果，可以用来判断"某期不太可能只有 3 个肖"，但它<b>不能</b>告诉你下一个号是谁。</p>'+
  '<p><b>4. 你问的"为什么"其实没有"为什么"。</b>摇奖机没有记忆，两个不同晚上两台机器之间没有物理耦合。真要找关系，只能找到"它们共享同一个概率分布"这一个。</p>';
})();
</script></body></html>'''
open('特码与平码.html', 'w').write(H)
print('ok', len(H))
