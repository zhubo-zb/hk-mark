# -*- coding: utf-8 -*-
import json
A = json.load(open('colopt3.json'))
B = json.load(open('colopt4.json'))
C = json.load(open('coldev4.json'))
N9 = json.load(open('final9.json'))['next9']
D = dict(names=A['names'], single=A['single'], equal=A['equal'], cands=A['cands'],
         perm=A['perm'], permW5=B['perm'], obsW5=B['obs'], split=A['split'], n=A['n'],
         next20=C['next']['codes20'], next16=C['next']['codes16'], next8=C['next']['codes8'],
         n9=N9)

H = '''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>列向组合优化</title>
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
.code i.hl{background:#3a2a12;color:#f0b429}
.zod{display:flex;gap:6px;flex-wrap:wrap;margin-top:7px}
.zod b{background:#1b2a38;color:#f0b429;border-radius:6px;padding:2px 9px;font-size:13px}
.wbar{display:flex;gap:2px;margin-top:6px;height:16px}
.wbar i{display:block;border-radius:2px}
.note{font-size:11.5px;color:#7d8b99;margin-top:9px;line-height:1.75}
.warn{border-left:3px solid #ff6b6b;padding-left:9px}
.big{border-left:3px solid #f0b429;padding-left:9px}
</style></head><body><div class="wrap">
<h1>列向组合优化：8 个因子搜出来的东西，搬不过时间线</h1>
<div class="sub">1573 期训练 → 787 期测试 · 800 组权重 · 同规则置换对照</div>
<div class="lead" id="lead"></div>

<h2>一、怎么做的</h2>
<div class="card">
<div class="sub">8 个打分器，每个只给 49 码打分（0~1 名次分），只在 36 码池内生效</div>
<table><thead><tr><th>因子</th><th>训练段 20 码</th><th>测试段 20 码</th><th>差值</th></tr></thead><tbody id="t1"></tbody></table>
<div class="note">W5/W7/W9 = 期号在序列里的位置 mod 5 / 7 / 9；列、行 = 7×7 格盘坐标；尾 = 尾数；冷50 / 热10 = 近 50 期未出现的次数 / 近 10 期出现次数。<br><b>先看最后一行"水位"：测试段整体比训练段高 2~4 点，因为这段的池子本身覆盖率从 77.24% 涨到了 81.19%。</b>所有因子都跟着这条水位一起抬，不是它们变厉害了。</div>
</div>

<h2>二、把训练段挑出的最优权重搬到测试段</h2>
<div class="card">
<div id="cands"></div>
<div class="note" id="cn"></div>
</div>

<h2>三、置换基线：为什么 45% 看着好、其实等于噪音</h2>
<table><thead><tr><th>方案</th><th>测试段 20 码</th><th>同规则打乱后中位</th><th>95%</th><th>p</th></tr></thead><tbody id="t2"></tbody></table>
<div class="note">"同规则打乱"= 把号码序列整个打乱，再用同一套打分和同一套取码规则重跑。<b>如果实测贴在这条线上，说明你拿到的不是信息，是"这套规则 + 这个池子"自带的形状。</b><br>单因子 W5：实测 44.98%，打乱后中位 45.68%，p=0.775；8 因子最优：实测 43.33%，打乱后中位 46.95%，p=1.000。</div>

<h2>四、必须回头修正的一句话</h2>
<div class="card" id="fix"></div>

<h2>五、澳彩 347 期（12-13 21:32）</h2>
<div class="card" id="next"></div>

<h2>六、结论</h2>
<div class="card" id="end"></div>
</div>
<script>
var D=''' + json.dumps(D, ensure_ascii=False) + ''';
(function(){
 var nm=D.names, sg=D.single, cd=D.cands;
 document.getElementById('lead').innerHTML=
  '<p>① 8 个因子 × 800 组权重，在 1573 期上搜最优，搬到 787 期测试：20 码档 <b class="r">从 44.95% 掉到 43.33%</b>。</p>'+
  '<p>② 等权组合更差，42.44%；单因子 W5 位置号频 44.98%。<b class="r">组合在稀释，不是在增强。</b></p>'+
  '<p>③ 同规则置换：单因子实测 44.98% 对噪音中位 <b>45.68%</b>（p=0.775）；8 因子最优 43.33% 对 <b>46.95%</b>（p=1.000）。<b class="r">没有一个越过噪音。</b></p>'+
  '<p>④ 上一轮我给的"16/20 码在 47 倍下 +5.8%"要收回：那个数是拿 45.0% 直接乘 47，没扣掉"池内随机 20 码本来就有 43.0%"。</p>';
 var t1='';
 var water={name:'水位（池覆盖率）', train:0.7724, test:0.8119};
 nm.forEach(function(n){
  var tr=sg[n].train['20'], te=sg[n].test['20'], d=te-tr;
  t1+='<tr><td>'+n+'</td><td>'+(tr*100).toFixed(2)+'%</td><td>'+(te*100).toFixed(2)+'%</td><td class="'+(d>0?'g':'r')+'">'+(d>=0?'+':'')+(d*100).toFixed(1)+'</td></tr>';
 });
 t1+='<tr style="border-top:1px solid #2a3a4a"><td class="dim">池覆盖率（水位）</td><td class="dim">77.24%</td><td class="dim">81.19%</td><td class="y">+4.0</td></tr>';
 document.getElementById('t1').innerHTML=t1;
 var h='<div class="sub">每行一组权重，颜色=权重分布（8 格）</div>';
 var cols=['#f0b429','#5ce1a4','#5b9bd5','#a074c4','#e06c75','#56b6c2','#c8a26a','#7a8b99'];
 cd.forEach(function(c){
  h+='<div style="margin-top:10px"><div class="sub">#'+c.i+'  训练 20：'+(c.train['20']*100).toFixed(2)+'% → 测试 20：<b class="'+(c.test['20']>=c.train['20']?'g':'r')+'">'+(c.test['20']*100).toFixed(2)+'%</b></div><div class="wbar">';
  c.w.forEach(function(v,i){ if(v>0.004) h+='<i style="flex:'+Math.max(v,0.02)+';background:'+cols[i]+'"></i>' });
  h+='</div></div>';
 });
 document.getElementById('cands').innerHTML=h;
 document.getElementById('cn').innerHTML='8 格颜色依次是 ' + nm.map(function(n,i){return '<span style="color:'+['#f0b429','#5ce1a4','#5b9bd5','#a074c4','#e06c75','#56b6c2','#c8a26a','#7a8b99'][i]+'">'+n+'</span>'}).join(' / ') +
  '。<b>6 组候选的测试段散在 43.07%~46.12%（跨 3 个点），这就是"训练段 44.6~45.0 几乎一样、测试段各飞各的"的过拟合长相。</b>如果我从这 6 组里挑测试最好的（46.12%）报给你，那就是拿测试集调参，不能再算 OOS。';
 var t2='';
 t2+='<tr><td>单因子 W5 位置号频</td><td>44.98%</td><td class="dim">45.68%</td><td class="dim">48.30%</td><td class="dim">0.775</td></tr>';
 t2+='<tr><td>8 因子最优权重</td><td class="r">43.33%</td><td class="dim">46.95%</td><td class="dim">48.54%</td><td class="dim">1.000</td></tr>';
 t2+='<tr><td class="dim">池内纯随机取 20（参考下限）</td><td class="dim">43.75%</td><td class="dim">—</td><td class="dim">—</td><td class="dim">—</td></tr>';
 document.getElementById('t2').innerHTML=t2;
 document.getElementById('fix').innerHTML=
  '<p class="warn"><b>上一轮我算的：</b>20 码命中 45.0%，保本 43.5%（46 倍）/ 42.6%（47 倍）→ 得 +3.4% / +5.7%。</p>'+
  '<p><b>错在哪：</b>我把 45.0% 当成了"列向挑选的功劳"。可 45.0% 里有一大块是<b>池本身的覆盖率</b>——同一段数据里，池内<b>随便</b>取 20 码就有 43.0%，而"按任意固定规则排序"甚至能到 45.7%。</p>'+
  '<p><b>正确的算法：</b>47 倍 × 池内随机 20 码 43.0% ÷ 20 = <b class="y">+1.0%</b>，跟 36 码档的 +1.1% 几乎一样。<b>压码这件事，不产生额外收益。</b></p>'+
  '<p>真要说，47 倍相对 43 倍的价值是 <b class="y">整个 +1% 到 −7.5% 的差距</b>，全部来自赔率，一分钱不是来自模型。</p>';
 var n=D.n9;
 document.getElementById('next').innerHTML=
  '<div class="zod">'+n.zs.map(function(x){return '<b>'+x+'</b>'}).join('')+'</div>'+
  '<div class="sub" style="margin-top:10px">W5 位置号频 top20（列向单因子，不是 8 因子组合——组合 OOS 更差）</div>'+
  '<div class="code">'+D.next20.map(function(x){return '<i class="hl">'+(x<10?'0':'')+x+'</i>'}).join('')+'</div>'+
  '<div class="note">top8：'+D.next8.map(function(x){return (x<10?'0':'')+x}).join(' ')+'<br>top16：'+D.next16.map(function(x){return (x<10?'0':'')+x}).join(' ')+'<br><b>期望口径请按 +1.0%（47 倍）/ −0.6%（46 倍）算，不要按 +5.7%。</b></div>';
 document.getElementById('end').innerHTML=
  '<p><b>1. 组合优化没有增量，反而是负增量。</b>8 个因子里，W5 位置号频单独用能到 44.98%，等权合并掉到 42.44%，搜索最优掉到 43.33%。这说明那 7 个因子不含新信息，只是在稀释唯一那一点点。</p>'+
  '<p><b>2. 掉的那 1.6 点，是标准的过拟合落地。</b>训练段 44.95%、测试段 43.33%，而 6 组候选的测试段横跨 3 个点——同一套训练分数，出样本就各飞各的。</p>'+
  '<p><b>3. 更要命的是置换这条线一直没被越过。</b>单因子 p=0.775、组合 p=1.000。也就是说：即使不组合，那个 44.98% 也没比"同规则打乱"更强。</p>'+
  '<p><b>4. 我把上一轮的口径改了。</b>压码不产生收益，唯一的变量是赔率（47 倍 vs 43 倍 = 9 个点）。这不是新发现，是把之前被池覆盖率抬起来的数字拆干净之后的结果。</p>';
})();
</script></body></html>'''
open('列向组合优化.html', 'w').write(H)
print('ok', len(H))
