# -*- coding: utf-8 -*-
import json
H1=json.load(open('perm_hk.json')); H2=json.load(open('perm_cal_hk.json'))
M2=json.load(open('perm_cal_mo.json')); P3=json.load(open('perm3.json'))
N9=json.load(open('final9.json'))['next9']
roll=dict(mo={'150':[76.74,76.60,76.07],'250':[77.00,76.29,76.38]},
          hk={'150':[74.27,72.80,74.27],'250':[73.29,73.78,72.80]})
D=dict(hk=H1,hkcal=H2,mocal=M2,mo3362=P3,roll=roll,next=N9,
  hknext=dict(z=['虎','鸡','猴','鼠','兔','龙','牛','羊','蛇'],
   c=[2,3,4,5,6,7,10,11,12,14,15,16,17,18,19,22,23,24,26,27,28,29,30,31,34,35,36,38,39,40,41,42,43,46,47,48]),
  twnext=dict(z=['兔','龙','鸡','猴','马','狗','羊','鼠','虎'],
   c=[1,3,4,5,7,9,10,11,12,13,15,16,17,19,21,22,23,24,25,27,28,29,31,33,34,35,36,37,39,40,41,43,45,46,47,48,49]))
DATA=json.dumps(D,ensure_ascii=False)
HTML='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>港彩判死 · 穷举也打不过噪音</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0f14;color:#e6edf3;font:14px/1.6 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:14px 10px 44px}
.wrap{max-width:760px;margin:0 auto}
h1{font-size:18px;line-height:1.4}
.sub{color:#8b98a5;font-size:12px;margin-top:5px}
h2{font-size:15px;margin:24px 0 8px;padding-left:8px;border-left:3px solid #f0b429}
.lead{background:linear-gradient(135deg,#121f2c,#0d151d);border:1px solid #23384c;border-radius:12px;padding:14px;margin-top:12px}
.lead p{margin:8px 0;font-size:13.5px}
.kv{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
.kv div{flex:1 1 46%;background:#0f1a25;border:1px solid #1c2c3a;border-radius:9px;padding:9px 10px}
.kv b{display:block;font-size:17px}.kv span{font-size:11px;color:#7d8b99}
table{width:100%;border-collapse:collapse;font-size:12px;margin-top:8px}
th,td{padding:7px 5px;border-bottom:1px solid #1a2633;text-align:right}
th:first-child,td:first-child{text-align:left}
th{color:#7d8b99;font-weight:500;font-size:11px}
.g{color:#5ce1a4}.r{color:#ff6b6b}.y{color:#f0b429}.dim{color:#7d8b99}
.card{background:#0f1a25;border:1px solid #1c2c3a;border-radius:12px;padding:12px;margin-top:10px}
.code{display:flex;flex-wrap:wrap;gap:4px;margin-top:8px}
.code i{width:23px;height:20px;line-height:20px;text-align:center;font-style:normal;font-size:11px;background:#16232f;border-radius:4px;color:#9fb0bf}
.zod{display:flex;gap:6px;flex-wrap:wrap;margin-top:7px}
.zod b{background:#1b2a38;color:#f0b429;border-radius:6px;padding:2px 9px;font-size:13px}
.hist{background:#0d151d;border:1px solid #1c2c3a;border-radius:10px;padding:10px 8px 4px;margin-top:8px}
.note{background:#151a12;border:1px solid #3a2f10;border-radius:10px;padding:11px;margin-top:10px;font-size:12.5px;color:#d9c68a}
.legend{display:flex;gap:14px;font-size:11px;color:#7d8b99;margin-top:6px}
.legend i{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:4px}
</style></head><body><div class="wrap">
<h1>港彩判死：穷举 5000 条规则，全被噪音盖住</h1>
<div class="sub">澳彩 2461 期 · 港彩 814 期 · 台彩 346 期 ｜ 全部 walk-forward，无前视</div>
<div class="lead" id="lead"></div>

<h2>一、最刺眼的一张图：港彩的"最好规则"站在噪音的第 15 百分位</h2>
<div class="hist"><div id="hh"></div>
<div class="legend"><span><i style="background:#3f4d5c"></i>打乱 400 次的最优命中分布</span><span><i style="background:#ff6b6b"></i>真实数据的最优</span></div></div>
<div class="sub">横轴 = 九肖命中率，每根柱子 = 打乱后重跑 3362 条规则取最好的结果。真实数据的最优 79.71%，而打乱后中位数就有 80.24%——搜得越狠，噪音越会自己冒头。</div>

<h2>二、三盘同一套机器，只换数据</h2>
<table><thead><tr><th>盘口</th><th>期数</th><th>规则数</th><th>实测最优</th><th>噪音中位</th><th>噪音95%</th><th>p</th></tr></thead><tbody id="t1"></tbody></table>
<div class="sub">澳彩实测比噪音高 0.6 个点，p=0.085，还差一口气；港彩实测比噪音<b>低</b> 0.5 个点，p=0.848——这不是"没找到"，是"不存在"。样本越小，同样的穷举越容易把巧合抬成冠军。</div>

<h2>三、换个活法：不给规则，给每期重新选规则的集成</h2>
<table><thead><tr><th>盘口</th><th>重选间隔</th><th>TOP20</th><th>TOP50</th><th>TOP100</th></tr></thead><tbody id="t2"></tbody></table>
<div class="sub">每 150 / 250 期用"当时已知的历史"重跑一遍全搜索，取前 N 条投票。这条线能杀掉前视，但结果是：集成把噪音平均掉了，信号也一起平均掉了——两盘都没摸到 78%。</div>

<h2>四、再开一个维度：日历位置（期号模 2~7、月份、星期、旬）</h2>
<table><thead><tr><th>盘口</th><th>规则池</th><th>实测最优</th><th>最优规则</th><th>p</th></tr></thead><tbody id="t3"></tbody></table>
<div class="sub">思路是"同一位置反复偏爱某个肖"，跟冷热/遗漏/转移完全不同。结果：规则池从 3362 扩到 5000，冠军还是原来那两条肖信号，日历位置一条都没挤进前十——p 从 0.085 变 0.067（澳彩）、0.848 变 0.915（港彩），等于零贡献。</div>

<h2>五、钱是怎么被吃掉的</h2>
<table><thead><tr><th>玩法</th><th>码数</th><th>保本线</th><th>实测命中</th><th>每 1 元期望</th></tr></thead><tbody id="t4"></tbody></table>
<div class="sub">赔率按 46 倍算。九肖 36.6 码要 79.6% 才保本，澳彩做到 78.5%，稳亏 1.2%；港彩 36 码固定只有 73.5%（36/49），亏 6.1%。保本线是唯一不会骗人的那条线。</div>

<h2>六、三个盘下一期照旧</h2>
<div class="card" id="c1"></div><div class="card" id="c2"></div><div class="card" id="c3"></div>

<h2>七、结论</h2>
<div class="card" id="end"></div>
</div>
<script>
var D='''+DATA+''';
var f=function(x){return (100*x).toFixed(2)+'%'};
(function(){
 var hk=D.hk;
 document.getElementById('lead').innerHTML=
  '<p>① 港彩 814 期：3362 条规则全搜，最优 79.71%，打乱 400 次后中位就有 80.24%，<b class="r">p=0.848</b>。判死。</p>'+
  '<p>② 加上日历位置信号扩到 5000 条规则，港彩 p=0.915、澳彩 p=0.067，两条都没进前十——这个维度是空的。</p>'+
  '<p>③ 滚动集成（每 150/250 期重选规则）：澳彩最高 77.00%、港彩 74.27%。集成救不了没信号的市场。</p>'+
  '<p>④ 澳彩仍是唯一勉强站得住的一条：78.44% 对噪音 77.85%，差 0.6 点，<b class="y">p=0.085</b>。</p>';
 var t1=document.getElementById('t1');
 [[ '澳彩',2461,3362,D.mo3362.best,D.mo3362.med,D.mo3362.p95,D.mo3362.p],
  ['港彩',814,3362,hk.best,hk.med,hk.p95,hk.p],
  ['港彩 +日历',814,5000,D.hkcal.best,D.hkcal.med,D.hkcal.p95,D.hkcal.p],
  ['澳彩 +日历',2461,5000,D.mocal.best,D.mocal.med,D.mocal.p95,D.mocal.p]].forEach(function(r){
  var tr=document.createElement('tr');
  tr.innerHTML='<td>'+r[0]+'</td><td>'+r[1]+'</td><td>'+r[2]+'</td><td>'+f(r[3])+'</td><td class="dim">'+f(r[4])+'</td><td class="dim">'+f(r[5])+'</td><td class="'+(r[6]<0.05?'g':(r[6]<0.1?'y':'r'))+'">'+r[6].toFixed(3)+'</td>';
  t1.appendChild(tr)});
 var t2=document.getElementById('t2');
 [['澳彩','150 期',D.roll.mo['150']],['澳彩','250 期',D.roll.mo['250']],['港彩','150 期',D.roll.hk['150']],['港彩','250 期',D.roll.hk['250']]].forEach(function(r){
  var tr=document.createElement('tr');
  tr.innerHTML='<td>'+r[0]+'</td><td>'+r[1]+'</td><td class="'+(r[2][0]>=79.6?'g':'r')+'">'+r[2][0].toFixed(2)+'%</td><td class="dim">'+r[2][1].toFixed(2)+'%</td><td class="dim">'+r[2][2].toFixed(2)+'%</td>';
  t2.appendChild(tr)});
 var t3=document.getElementById('t3');
 [['澳彩 原池',3362,D.mo3362.best,D.mo3362.lab,D.mo3362.p],['澳彩 +日历',5000,D.mocal.best,D.mocal.lab,D.mocal.p],
  ['港彩 原池',3362,D.hk.best,D.hk.lab,D.hk.p],['港彩 +日历',5000,D.hkcal.best,D.hkcal.lab,D.hkcal.p]].forEach(function(r){
  var tr=document.createElement('tr');
  tr.innerHTML='<td>'+r[0]+'</td><td>'+r[1]+'</td><td>'+f(r[2])+'</td><td style="font-size:10.5px" class="dim">'+r[3]+'</td><td class="'+(r[4]<0.05?'g':'r')+'">'+r[4].toFixed(3)+'</td>';
  t3.appendChild(tr)});
 var t4=document.getElementById('t4');
 [['澳彩 九肖+LR',36.6,0.7957,0.7857,-0.012],['澳彩 纯冷20',36.6,0.7957,0.7722,-0.046],
  ['港彩 36 码固定',36,0.7826,0.7347,-0.061],['港彩 九肖(冷20)',36.6,0.7957,0.7507,-0.078]].forEach(function(r){
  var tr=document.createElement('tr');
  tr.innerHTML='<td>'+r[0]+'</td><td>'+r[1]+'</td><td>'+f(r[2])+'</td><td class="'+(r[3]>=r[2]?'g':'r')+'">'+f(r[3])+'</td><td class="'+(r[4]>0?'g':'r')+'">'+(r[4]*100).toFixed(1)+'%</td>';
  t4.appendChild(tr)});
 function card(id,zod,codes,head,note){
  var z=zod.map(function(x){return '<b>'+x+'</b>'}).join('');
  var c=codes.map(function(x){return '<i>'+(x<10?'0':'')+x+'</i>'}).join('');
  document.getElementById(id).innerHTML='<div class="sub">'+head+'</div><div class="zod">'+z+'</div><div class="code">'+c+'</div><div class="sub" style="margin-top:8px">共 '+codes.length+' 码'+(note?' ｜ '+note:'')+'</div>';
 }
 card('c3',D.next.zs,D.next.codes,'澳彩 347 期（2026-12-13）· 冷50+概率名次和，连错2停1','唯一有 p 值支撑的一条');
 card('c1',D.hknext.z,D.hknext.c,'港彩下一期 · 最近一期 2026-12-10 特 44 猪','本盘 LR 走查 77.18%，但置换 p=0.848，只当观察');
 card('c2',D.twnext.z,D.twnext.c,'台彩 347 期（12-13 22:31）· 冷30 全样本 81.05%','样本 300 期出头，小注');
 document.getElementById('end').innerHTML=
  '<p><b>1. 港彩不照做、也不自己搜。</b>它的噪音天花板（80.24%）比澳彩的真实最优（78.44%）还高，说明 814 期这个厚度上，任何"发现"都只是抽签抽出来的。</p>'+
  '<p><b>2. 日历维度关闭。</b>期号模、月份、星期、旬四条一起加进去，冠军规则一字未变，p 值反而更差——这条路不用再走。</p>'+
  '<p><b>3. 澳彩继续，但按 78.5% 而不是 79.6% 做心理账户。</b>36 码 + 连错 2 停 1，每元 -1.3%，它的价值在"波动可控"不在"赢"。</p>'+
  '<p><b>4. 下一步只剩一个方向值得花时间：把澳彩样本再往前拉（2020 之前），用更长的历史把 0.6 点放大成可判定的 2 点以上</b>。样本是这里唯一的变量。</p>';
})();
(function(){
 var p=D.hk.perm,best=D.hk.best,lo=Math.min.apply(null,p)-0.004,hi=Math.max.apply(null,p)+0.004;
 var B=22,w=(100)/B,h=Math.max.apply(null,[1].concat(p.map(function(){return 0})));
 var counts=new Array(B).fill(0);
 p.forEach(function(v){var k=Math.min(B-1,Math.floor((v-lo)/(hi-lo)*B));counts[k]++});
 var mx=Math.max.apply(null,counts);
 var x0=(best-lo)/(hi-lo)*100;
 var bars=counts.map(function(c,i){var hh=c/mx*100;return '<div style="position:absolute;left:'+(i*100/B)+'%;bottom:0;width:'+(100/B-0.6)+'%;height:'+hh+'%;background:#3f4d5c;border-radius:1px 1px 0 0"></div>'}).join('');
 var bestk=Math.min(B-1,Math.floor(x0/100*B));
 var bc=counts[bestk],bh=bc/mx*100;
 document.getElementById('hh').innerHTML='<div style="position:relative;height:96px">'+bars+
  '<div style="position:absolute;left:'+x0+'%;bottom:0;width:2px;height:'+Math.max(bh,6)+'%;background:#ff6b6b"></div>'+
  '<div style="position:absolute;left:'+Math.min(88,x0-6)+'%;bottom:'+(Math.max(bh,6)+3)+'%;font-size:10px;color:#ff6b6b;white-space:nowrap">真实最优 79.71%</div></div>'+
  '<div style="display:flex;justify-content:space-between;font-size:10px;color:#5d6b78;margin-top:4px"><span>'+(100*lo).toFixed(1)+'%</span><span>打乱 400 次重跑全搜索</span><span>'+(100*hi).toFixed(1)+'%</span></div>';
})();
</script></body></html>'''
open('港彩判死.html','w').write(HTML)
print('ok',len(HTML))
