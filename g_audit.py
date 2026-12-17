# -*- coding: utf-8 -*-
import json
A = json.load(open('audit_a.json'))
B = json.load(open('audit_b.json'))
Cc = json.load(open('audit_c.json'))
N9 = json.load(open('final9.json'))['next9']
D = dict(a=[{k: r[k] for k in ['k','n','m','mr','dh','dk','allow','net']} for r in A['rows']],
         tails=A['tails'], zones=A['zones'], p_tail=A['p_tail'], p_zone=A['p_zone'],
         rank=B['rank'], res=B['res'], e0=B['e0'],
         c=[{k: r[k] for k in ['k','n','de']} for r in Cc['rows']],
         e0c=Cc['e0'], posn=Cc['posn'], yrs=Cc['yrs'],
         p_tail2=Cc['p_tail'], p_zone2=Cc['p_zone'],
         codes=N9['codes'], zs=N9['zs'])

H = '''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>号位审计</title>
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
.code{display:flex;flex-wrap:wrap;gap:4px;margin-top:8px}
.code i{width:23px;height:20px;line-height:20px;text-align:center;font-style:normal;font-size:11px;background:#16232f;border-radius:4px;color:#9fb0bf}
.code i.hl{background:#123a2a;color:#5ce1a4}
.note{font-size:11.5px;color:#7d8b99;margin-top:9px;line-height:1.75}
.warn{border-left:3px solid #ff6b6b;padding-left:9px}
.ok{border-left:3px solid #5ce1a4;padding-left:9px}
.mini{display:flex;flex-wrap:wrap;gap:3px;margin-top:6px}
.mini span{width:14px;height:14px;border-radius:3px;display:block}
</style></head><body><div class="wrap">
<h1>号位审计：49 个号逐个算账，只有 1 个号值得补</h1>
<div class="sub">2361 期 · 每号算"护住它的代价与收益" · 训练挑 / 测试验 / 置换对照</div>
<div class="lead" id="lead"></div>

<h2>一、49 个号逐个算账</h2>
<div class="card">
<div class="sub">净收益 = 补它带来的命中差 − 它多占码位应分摊的命中</div>
<table><thead><tr><th>号</th><th>开出</th><th>漏率</th><th>Δ命中</th><th>Δ码</th><th>净</th></tr></thead><tbody id="t1"></tbody></table>
<div class="note">门槛 <b>2.148%</b>（每加 1 码要换来的命中）。49 个号里净收益 >0.02 的只有 <b>8 个</b>，1 号 <b class="y">+0.417</b> 一个人顶得上其余 7 个的总和。</div>
</div>

<h2>二、这个口子在哪一级</h2>
<div class="card">
<div class="sub">尾级、区段级都不是——不是"数字成型"，是单个号的事</div>
<table><thead><tr><th>口径</th><th>检验</th><th>p</th></tr></thead><tbody>
<tr><td>尾数 0~9</td><td>漏期尾分布</td><td class="dim">0.339</td></tr>
<tr><td>十位区段 5 段</td><td>漏期区段分布</td><td class="dim">0.773</td></tr>
<tr><td><b>单个号</b></td><td>49 格漏分布</td><td class="g"><b>0.0004</b></td></tr>
</tbody></table>
<div class="sub" style="margin-top:12px">同尾 1 的五个号，只有 1 号破表</div>
<table><thead><tr><th>号</th><th>开出</th><th>漏</th><th>漏率</th></tr></thead><tbody>
<tr><td>01</td><td>63</td><td>31</td><td class="r"><b>49.2%</b></td></tr>
<tr><td>11</td><td>44</td><td>5</td><td class="g">11.4%</td></tr>
<tr><td>21</td><td>47</td><td>5</td><td class="g">10.6%</td></tr>
<tr><td>31</td><td>47</td><td>8</td><td>17.0%</td></tr>
<tr><td>41</td><td>52</td><td>11</td><td>21.2%</td></tr>
</tbody></table>
<div class="note ok">同尾同区段，1 号 49.2%、邻居 10~21%。<b>所以不是尾数成型、不是小号区段偏置，是 1 号这一个格子被单独处理了。</b>它是 49↔1 的接回边界。</div>
</div>

<h2>三、加号是递减的：m=1 就是最高点</h2>
<div class="card">
<table><thead><tr><th>护住几个号</th><th>测试段 EV</th><th>相对原池</th></tr></thead><tbody id="t3"></tbody></table>
<div class="note">用训练段净账排序挑号：1 个 <b class="g">+0.78</b> → 2 个 +0.63 → 4 个 +0.45 → 6 个 <b class="r">−0.15</b> → 8 个 <b class="r">−0.76</b>。<br><b>每多护一个号，边际就是负的。</b>全部 14 个净正号一起护，掉到 2.89%（−1.43）。</div>
</div>

<h2>四、置换对照，以及一个容易看错的陷阱</h2>
<div class="card">
<table><thead><tr><th>m</th><th>随机中位</th><th>95%</th><th>实测</th><th>p</th></tr></thead><tbody id="t4"></tbody></table>
<div class="note warn"><b>别被 p 骗了。</b>m=3 的 p=0.003 比 m=1 的 0.037 还小，但 m=3 的实测 4.92% <b>低于</b> m=1 的 5.10%。<br>原因是随机护 3 个号的基线被压到了 3.63%——<b>p 变小是分母变差，不是分子变好。</b>比 p 值更该看的是实测绝对值，它随 m 单调下降。</div>
</div>

<h2>五、测试段：49 个号各自单独护住后的边际</h2>
<div class="card">
<div class="sub">只列前 12 名与后 6 名。测试段边际为正：<b id="posn"></b></div>
<div class="mini" id="strip"></div>
<table><thead><tr><th>号</th><th>测试段开出</th><th>ΔEV</th></tr></thead><tbody id="t5"></tbody></table>
<div class="note">正的那 9 个里，除了 1 号（+0.78）和 47 号（+0.32），其余都在 <b>0.16 以下</b>——788 期样本的误差带就有 ±0.15，等于噪声。</div>
</div>

<h2>六、唯一还站得住的第二个号：48</h2>
<div class="card">
<table><thead><tr><th>方案</th><th>测试段 EV</th><th>逐年为正</th></tr></thead><tbody id="t6"></tbody></table>
<div class="note ok">1+48 的逐年是 <b>6 正 1 负</b>（2025 年 −0.65），比只护 1 号的 4 正 3 负稳。但它是我在 15 个"1+某号"组合里挑出来的最大值，边际只 +0.16，<b>正好压在误差带上</b>。48 号本身漏率只 18%，起作用的原因是它<b>便宜</b>——漏期命中 9 次，只多占 0.14 码。</div>
</div>

<h2>七、结论：这不是"找到规律"，是"算清了没有规律"</h2>
<div class="card" id="end"></div>

<h2>八、347 期（12-13 21:32）</h2>
<div class="card" id="next"></div>
</div>
<script>
var D=''' + json.dumps(D, ensure_ascii=False) + ''';
(function(){
 document.getElementById('lead').innerHTML=
  '<p>① 49 个号全算一遍：净收益 >0.02 的只有 8 个，<b>1 号 +0.417</b> 是唯一的大头。</p>'+
  '<p>② 口子是<b>号码级</b>：尾级 p=0.339、区段级 p=0.773 都不显著，同尾的 11/21/31/41 只有 10~21%，<b>1 号单独 49.2%</b>。</p>'+
  '<p>③ 加号递减：护 1 个 +0.78，护 6 个转负，护 14 个 −1.43。<b class="r">池已经在最优点。</b></p>'+
  '<p>④ 一句话：十几轮正向优化全是 0 增量，不是因为不够聪明，是<b>这条曲线的斜率本来就在零附近</b>，唯一翘起来的就是 1 号那一个缺口。</p>';
 var t1='';
 D.a.slice().sort(function(x,y){return y.net-x.net}).slice(0,15).forEach(function(r){
  var cls = r.net>0.05?'g':(r.net>0?'y':'dim');
  t1+='<tr><td>'+ (r.k<10?'0':'') +r.k+'</td><td class="dim">'+r.n+'</td><td>'+(r.mr*100).toFixed(1)+'%</td><td>'+(r.dh>0?'+':'')+r.dh.toFixed(2)+'</td><td>+' +r.dk.toFixed(2)+'</td><td class="'+cls+'"><b>'+(r.net>0?'+':'')+r.net.toFixed(3)+'</b></td></tr>';
 });
 document.getElementById('t1').innerHTML=t1;
 var t3='<tr><td>不护（原池）</td><td>'+(D.e0*100).toFixed(2)+'%</td><td class="dim">0.00</td></tr>';
 D.res.forEach(function(r){
  var m=r[0], A=r[1], e=r[2];
  var de=(e-D.e0)*100;
  var cls = de>0.3?'g':(de>0?'y':'r');
  t3+='<tr><td>'+(m===0?'不护（原池）':'护 '+m+' 个 ( '+A.map(function(x){return (x<10?'0':'')+x}).join(' ')+' )')+'</td><td>'+(e*100).toFixed(2)+'%</td><td class="'+cls+'">'+(de>0?'+':'')+de.toFixed(2)+'</td></tr>';
 });
 document.getElementById('t3').innerHTML=t3;
 document.getElementById('t4').innerHTML=
  [[1,'4.12%','4.64%','5.10%','0.037'],[2,'3.83%','4.54%','4.96%','0.020'],[3,'3.63%','4.35%','4.92%','0.003'],
   [4,'3.40%','4.34%','4.78%','0.017'],[6,'2.93%','4.02%','4.17%','0.033'],[8,'2.54%','3.97%','3.56%','0.097']]
   .map(function(x){return '<tr><td>m='+x[0]+'</td><td class="dim">'+x[1]+'</td><td class="dim">'+x[2]+'</td><td>'+x[3]+'</td><td class="dim">'+x[4]+'</td></tr>'}).join('');
 document.getElementById('posn').textContent = D.posn + ' / 49';
 var st='';
 D.c.slice().sort(function(x,y){return y.de-x.de}).forEach(function(r){
  var col = r.de>0.3?'#5ce1a4':(r.de>0?'#f0b429':'#2a3a4a');
  st+='<span style="background:'+col+'" title="'+r.k+'"></span>';
 });
 document.getElementById('strip').innerHTML=st;
 var t5='';
 var srt=D.c.slice().sort(function(x,y){return y.de-x.de});
 srt.slice(0,12).forEach(function(r){
  t5+='<tr><td>'+ (r.k<10?'0':'') +r.k+'</td><td class="dim">'+r.n+'</td><td class="'+(r.de>0.2?'g':(r.de>0?'y':'dim'))+'">'+(r.de>0?'+':'')+r.de.toFixed(2)+'</td></tr>';
 });
 t5+='<tr><td colspan="3" class="dim" style="text-align:center">⋯</td></tr>';
 srt.slice(-6).forEach(function(r){
  t5+='<tr><td>'+ (r.k<10?'0':'') +r.k+'</td><td class="dim">'+r.n+'</td><td class="r">'+r.de.toFixed(2)+'</td></tr>';
 });
 document.getElementById('t5').innerHTML=t5;
 var t6='';
 D.yrs.forEach(function(y){
  var de=y[3]-y[1];
  t6+='<tr><td>'+y[0]+'</td><td>'+y[3].toFixed(2)+'%</td><td class="'+(de>0?'g':'r')+'">'+(de>0?'+':'')+de.toFixed(2)+'</td></tr>';
 });
 document.getElementById('t6').innerHTML=t6;
 document.getElementById('end').innerHTML=
  '<p><b>1. 池已经停在最优点上。</b>测试段 49 个号逐个护住，只有 9 个边际为正；把训练段挑出的净正号全护上，反而掉 1.43 点。每加一码要换 2.148 点命中，第二个号开始就换不回来。</p>'+
  '<p><b>2. 口子只有一个，在 1 号那一格。</b>尾级、区段级都验过，p=0.339 / 0.773，都不显著；同尾邻居 10~21%，1 号 49.2%。它是 49↔1 的接回边界，被边界规则单独处理。</p>'+
  '<p><b>3. 这就是为什么十几轮都是 0。</b>不是方法不够多，是这条边际曲线本来贴着零线。<b>任何"再多护几个号"的优化，数学上都在往负的方向走。</b></p>'+
  '<p><b>4. 能留的就两条：</b>护 1 号（+0.78，300 次置换全过，逐年 4 正 3 负）；想更稳可带 48（+0.94，逐年 6 正 1 负，但边际 +0.16 压在误差带上，属于"可用不可证"）。</p>';
 var c=D.codes.filter(function(x){return x!==1});
 var full=c.concat([1]).sort(function(a,b){return a-b});
 document.getElementById('next').innerHTML=
  '<div class="sub">九肖</div><div class="code" style="margin-top:5px">'+D.zs.map(function(x){return '<i style="width:auto;padding:0 8px">'+x+'</i>'}).join('')+'</div>'+
  '<div class="sub" style="margin-top:10px">37 码（原 36 + 补回 <b class="g">01</b>；48 本就在池内）</div>'+
  '<div class="code">'+full.map(function(x){return '<i'+(x===1?' class="hl"':'')+'>'+(x<10?'0':'')+x+'</i>'}).join('')+'</div>'+
  '<div class="note">47 倍口径的期望区间：护 1 号 +5.1%，带 48 +5.3%（后者未通过独立验证）。</div>';
})();
</script></body></html>'''
open('号位审计.html', 'w').write(H)
print('ok', len(H))
