# -*- coding: utf-8 -*-
import json
G=json.load(open('gate.json')); T=json.load(open('transfer.json')); T2=json.load(open('transfer2.json'))
K=json.load(open('cross_k.json'))
N9=json.load(open('final9.json'))['next9']
data=dict(gate=G,transfer=T,walk=T2,cross=K,mo_next=N9,
  hk_next=dict(z=['虎','鸡','猴','鼠','兔','龙','牛','羊','蛇'],
   c=[2,3,4,5,6,7,10,11,12,14,15,16,17,18,19,22,23,24,26,27,28,29,30,31,34,35,36,38,39,40,41,42,43,46,47,48],
   issue='下一期（2026-12-13 前后）', last='2026-12-10 第 2026130 期 特 44 猪'),
  tw_next=dict(z=['兔','龙','鸡','猴','马','狗','羊','鼠','虎'],
   c=[1,3,4,5,7,9,10,11,12,13,15,16,17,19,21,22,23,24,25,27,28,29,31,33,34,35,36,37,39,40,41,43,45,46,47,48,49],
   issue='347 期（12-13 22:31）'))
DATA=json.dumps(data,ensure_ascii=False)
H='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>出厂检验 + 港彩 814 期入库</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0f14;color:#e6edf3;font:14px/1.62 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:14px 10px 44px}
.wrap{max-width:760px;margin:0 auto}
h1{font-size:18px;line-height:1.42}
h2{font-size:15px;margin:24px 0 8px;padding-left:8px;border-left:3px solid #f0b429}
.sub{color:#8b98a5;font-size:12px;margin-top:5px}
.lead{background:linear-gradient(135deg,#121f2c,#0d151d);border:1px solid #23384c;border-radius:12px;padding:14px;margin-top:12px}
.lead p{margin:7px 0;font-size:13.5px}
.kv{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.kv div{flex:1 1 46%;background:#0f1a25;border:1px solid #1c2c3a;border-radius:9px;padding:9px 10px}
.kv b{display:block;font-size:18px}.kv span{font-size:11px;color:#7d8b99}
table{width:100%;border-collapse:collapse;font-size:12px;margin-top:8px}
th,td{padding:7px 5px;border-bottom:1px solid #1a2633;text-align:right}
th:first-child,td:first-child{text-align:left}
th{color:#7d8b99;font-weight:500;font-size:11px}
.g{color:#5ce1a4}.r{color:#ff6b6b}.y{color:#f0b429}
.card{background:#0f1a25;border:1px solid #1c2c3a;border-radius:12px;padding:12px;margin-top:10px}
.code{display:flex;flex-wrap:wrap;gap:4px;margin-top:8px}
.code i{width:23px;height:20px;line-height:20px;text-align:center;font-style:normal;font-size:11px;background:#16232f;border-radius:4px;color:#9fb0bf}
.zod{display:flex;gap:6px;flex-wrap:wrap;margin-top:7px}
.zod b{background:#1b2a38;color:#f0b429;border-radius:6px;padding:2px 9px;font-size:13px}
.note{background:#151a12;border:1px solid #3a2f10;border-radius:10px;padding:11px;margin-top:10px;font-size:12.5px;color:#d9c68a}
pre{background:#0f1a25;border:1px solid #1c2c3a;border-radius:10px;padding:10px;font-size:11.5px;color:#9fb0bf;overflow:auto;margin-top:8px}
</style></head><body><div class="wrap">
<h1>扩样本 + 出厂检验：港彩 814 期入库，跨盘迁移全线不成立</h1>
<div class="sub">澳彩 2461 期 ｜ 港彩 814 期（2020-01-02 ~ 2026-12-10）｜ 台彩 346 期（2026）</div>
<div class="lead" id="lead"></div>

<h2>一、出厂检验工具：规则先过 200~600 次打乱</h2>
<pre>python3 gate.py --market mo --rules cold:20 --rep 600
盘=mo 期数=2461 规则=cold:20
  实测 77.22%  置换均值 75.14%  95分位 76.55%  p=0.010  →  过</pre>
<table><thead><tr><th>规则</th><th>澳彩实测</th><th>澳彩 p</th><th>港彩实测</th><th>港彩 p</th></tr></thead><tbody id="gt"></tbody></table>
<div class="sub">同一套规则在两盘各跑一遍。澳彩 cold:10 / cold:20 单看 p 过关，但一次测了 7 条，Bonferroni 校正后变成 0.21 / 0.07，仍然站不住；港彩 7 条全部不过。</div>

<h2>二、跨盘迁移：四格全灭</h2>
<table><thead><tr><th>做法</th><th>期数</th><th>命中</th><th>判断</th></tr></thead><tbody id="tr"></tbody></table>
<div class="sub">随机基线 74.7%。两个方向都在基线上打转，说明"在澳彩学到的规律"到了港彩一个字也使不上，反过来也一样。</div>

<h2>三、两盘各练各的，反而都能到 77.2%</h2>
<table><thead><tr><th>盘口</th><th>走查命中</th><th>期数</th></tbody></table>
<div class="sub">同一套特征、同一套 LR，只是各盘各练：澳彩 77.17%、港彩 77.18%。这条线比"迁移"靠谱得多——模型不属于规律，属于场地。</div>

<h2>四、冷热窗口：两盘根本不是一个脾气</h2>
<table><thead><tr><th>窗口</th><th>澳彩 冷九肖</th><th>港彩 冷九肖</th></tr></thead><tbody id="cw"></tbody></table>
<div class="sub">澳彩冷 20 最好（77.6%），港彩冷 100 最好（76.8%）但只有 77% 不到保本线——港彩目前没有能打的冷热结构。</div>

<h2>五、三个盘下一期怎么下</h2>
<div class="card" id="hk"></div>
<div class="card" id="tw"></div>
<div class="card" id="mo"></div>

<h2>六、结论</h2>
<div class="card" id="end"></div>
</div>
<script>
var D='''+DATA+''' ;
var pct=function(x){return (x*100).toFixed(2)+'%'};
(function(){
 var G=D.gate, T=D.transfer, W=D.walk;
 document.getElementById('lead').innerHTML=
  '<p>① 港彩 814 期找到并入库（公开数据集，2020-01-02 ~ 2026-12-10），三盘合计 3275 期。</p>'+
  '<p>② 出厂检验跑完：澳彩 cold:10 <b>p=0.030</b>、cold:20 <b>p=0.010</b>；港彩 7 条全不过（最高 0.10）。</p>'+
  '<p>③ 跨盘迁移四格：澳→港 <b class="r">'+pct(T.mo2hk.rate)+'</b>、港→澳 <b class="r">'+pct(T.hk2mo.rate)+'</b>，都在 74.7 的随机线附近。</p>'+
  '<p>④ 但各练各的：澳彩走查 <b>'+pct(W.mo_walk.rate)+'</b>，港彩走查 <b>'+pct(W.hk_walk.rate)+'</b>。</p>';
 var gt=document.getElementById('gt'), mo=G.mo, hk=G.hk;
 mo.forEach(function(x,i){
  var y=hk[i], tr=document.createElement('tr');
  tr.innerHTML='<td>'+x.rule+'</td><td>'+pct(x.rate)+'</td><td class="'+(x.p<0.05?'g':'r')+'">'+x.p.toFixed(3)+'</td><td>'+pct(y.rate)+'</td><td class="'+(y.p<0.05?'g':'r')+'">'+y.p.toFixed(3)+'</td>';
  gt.appendChild(tr)});
 var tb=document.getElementById('tr');
 [['澳彩训练 → 测港彩',T.mo2hk],['港彩训练 → 测澳彩',T.hk2mo],['澳彩模型自测（样本内）',T.mo_in],['港彩模型自测（样本内）',T.hk_in],['两盘并表 → 澳彩',T.pool_mo],['两盘并表 → 港彩',T.pool_hk]].forEach(function(k){
  var v=k[1], tr=document.createElement('tr');
  tr.innerHTML='<td>'+k[0]+'</td><td>'+v.n+'</td><td class="'+(v.rate>=0.796?'g':'r')+'">'+pct(v.rate)+'</td><td class="'+(v.rate>=0.747?'y':'r')+'">'+(v.rate>=0.796?'过保本':(v.rate>=0.747?'等于随机':'低于随机'))+'</td>';
  tb.appendChild(tr)});
 var wt=document.getElementById('cw');
 [[5,'cold5'],[10,'cold10'],[20,'cold20'],[50,'cold50'],[100,'cold100']].forEach(function(k){
  var m=D.cross.mo[k[0]+''], h=D.cross.hk[k[0]+''];
  if(!m||!h)return;
  var r=document.createElement('tr');
  r.innerHTML='<td>w='+k[0]+'</td><td>'+pct(m.rate)+'</td><td class="'+(h.rate>=0.796?'g':'y')+'">'+pct(h.rate)+'</td>';
  wt.appendChild(r)});
 function card(id,zod,codes,head,note){
  var z=zod.map(function(x){return '<b>'+x+'</b>'}).join('');
  var c=codes.map(function(x){return '<i>'+(x<10?'0':'')+x+'</i>'}).join('');
  document.getElementById(id).innerHTML='<div class="sub">'+head+'</div><div class="zod">'+z+'</div><div class="code">'+c+'</div><div class="sub" style="margin-top:8px">共 '+codes.length+' 码'+(note?' ｜ '+note:'')+'</div>';
 }
 card('hk',D.hk_next.z,D.hk_next.c,'港彩 '+D.hk_next.issue+'（最近一期 '+D.hk_next.last+'）','港彩自己的 LR 走查 77.18%');
 card('tw',D.tw_next.z,D.tw_next.c,'台彩 '+D.tw_next.issue,'冷 30 九肖：全样本 81.05%、后半 173 期 81.50%，样本 300 期出头');
 card('mo',D.mo_next.zs,D.mo_next.codes,'澳彩 347 期（2026-12-13）','冷 50 + 概率名次和，连错 2 期停一期');
 document.getElementById('end').innerHTML=
  '<p><b>1. 澳彩这条线继续用，但要知道它的成分。</b>冷 10 / 冷 20 的 p 值在 0.01~0.03，校正后到 0.07~0.21，属于"有可能、但不硬"。36 码 + 连错 2 停 1 是成本纪律，不是必胜公式。</p>'+
  '<p><b>2. 港彩另起一套。</b>港彩对冷热不敏感（冷九肖都在 73~77%），能到 77.18% 全靠 LR 的概率结构。它的下一期就用上面的港彩模型，样本 814 期，比台彩厚。</p>'+
  '<p><b>3. 台彩只有一条腿。</b>冷 30 全样本 81.05%、后半 173 期 81.50%，是全表最高的一条，但全样本只有 300 期出头，先小注跑。</p>'+
  '<p><b>4. 不要并表。</b>并表后港彩掉到 73.78%（自训 80.69%），澳彩 78.11%（自训 78.28%），因为两盘脾气不同，混着练互相拖。</p>'+
  '<p><b>5. 以后任何新规则，先跑 gate.py。</b>p<0.05 才允许上线，p>0.05 一律只做观察不进实战。</p>';
})();
</script></body></html>'''
open('出厂检验与扩样本.html','w').write(H)
print('ok',len(H))
