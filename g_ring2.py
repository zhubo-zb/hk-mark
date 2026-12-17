# -*- coding: utf-8 -*-
import json
A = json.load(open('ring_audit.json'))
B = json.load(open('ring_audit2.json'))
D = dict(delta=A['delta'], p_delta=A['p_delta'], p_trans=A['p_trans'], p_d2=A['p_d2'],
         mat=A['mat'], map13=A['map13'], after1=A['after1'], after6=B['after6'],
         cnt=B['cnt'], expect=B['expect'], p_ring=B['p_ring'], codes=B['codes'],
         seq=B['seq'], last=A['last'], same=A['same'])

H = '''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>环位跳跃审计</title>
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
.ring12{display:flex;gap:3px;flex-wrap:wrap;margin-top:8px}
.ring12 div{width:calc(25% - 3px);background:#16232f;border-radius:6px;padding:5px 6px;font-size:11px}
.ring12 div b{color:#f0b429}
.grid{display:grid;grid-template-columns:18px repeat(12,1fr);gap:2px;margin-top:9px;font-size:9px}
.grid span{text-align:center;color:#7d8b99}
.grid i{aspect-ratio:1;display:flex;align-items:center;justify-content:center;border-radius:2px;font-style:normal;font-size:9px;color:#dfe8f0}
.note{font-size:11.5px;color:#7d8b99;margin-top:9px;line-height:1.75}
.warn{border-left:3px solid #ff6b6b;padding-left:9px}
.ok{border-left:3px solid #5ce1a4;padding-left:9px}
.big{border-left:3px solid #f0b429;padding-left:9px}
.code{display:flex;flex-wrap:wrap;gap:4px;margin-top:8px}
.code i{width:23px;height:20px;line-height:20px;text-align:center;font-style:normal;font-size:11px;background:#16232f;border-radius:4px;color:#9fb0bf}
.code i.hl{background:#3a2412;color:#f0b429}
</style></head><body><div class="wrap">
<h1>环位跳跃审计：12 个环，2460 次跳，没有一次跳法是可算的</h1>
<div class="sub">环位 = (特码 − 1) mod 12 + 1 · 2020-03-07 ~ 2026-12-12 · 2461 期</div>
<div class="lead" id="lead"></div>

<h2>一、先把"环"定义对：这个模型本身就是对的</h2>
<div class="card">
<div class="sub">2026 年 12 环 ↔ 生肖 ↔ 号码（环位恒定，生肖每年重排）</div>
<div class="ring12" id="rings"></div>
<div class="note ok">你说的"第一期开马、第二期开 8 号"：<b>马 = 环 1，8 号 = 环 8（猪）</b>，这一跳是 Δ = +7。<br><b>这个模型最值钱的地方不在跳法，在于"环位是 7 年唯一可比的坐标"。</b>生肖每年换表（2026 马 5 码、2025 又是另一套），跨年接不起来；环位从 2020 到现在一个编号到底。之前所有生肖分析都吃了这个亏。</div>
</div>

<h2>二、最近 24 期，环位怎么跳</h2>
<div class="card"><table><thead><tr><th>期号</th><th>特码</th><th>环位</th><th>生肖</th><th>Δ</th></tr></thead><tbody id="t2"></tbody></table>
<div class="note">Δ 是同环比（顺时针为正）：<b>0 = 停在同一个环</b>，8 = 顺时针跳 8 格（等于逆时针 4 格）。</div></div>

<h2>三、2460 次跳跃的步长分布</h2>
<div class="card"><table><thead><tr><th>Δ</th><th>次数</th><th>实际</th><th>随机</th><th>偏差</th></tr></thead><tbody id="t3"></tbody></table>
<div class="note" id="n3"></div></div>

<h2>四、12×12 转移：从上期环位跳到下期环位</h2>
<div class="card"><div class="sub">行 = 上期环位，列 = 本期环位，颜色越亮次数越多</div><div class="grid" id="heat"></div>
<div class="note" id="n4"></div></div>

<h2>五、二阶：上一步跳几，下一步会不会跟着跳</h2>
<div class="card" id="t5"></div>

<h2>六、找周期：lag 1~24 的环位相关</h2>
<div class="card"><div class="sub">横条长度 = 相关系数绝对值，绿正红负</div><div id="lags"></div>
<div class="note warn">lag 12 = <b>−0.0233</b>。如果"一年一轮回"成立，这个数该是明显正的。它是负的，且幅度还不如随机。<b>12 期周期不存在。</b></div></div>

<h2>七、12 个环各自的开出率：完全等于它的码数</h2>
<div class="card"><table><thead><tr><th>环</th><th>生肖</th><th>码数</th><th>实际</th><th>隐含</th><th>差</th></tr></thead><tbody id="t7"></tbody></table>
<div class="note ok">卡方 <b>p = 0.9949</b>——实际开出率跟"这个环有几个码"逐格对齐。马环 5 码所以 10.8%，羊环 4 码所以 7.6%。<br><b>环位上没有任何超出码数比例的偏好。</b>这是"九肖按环选"的天花板：你选 9 个环，命中率就是 9 个环的码数之和 / 49。</div></div>

<h2>八、347 期：本期环 6（牛），下期跳哪</h2>
<div class="card" id="next"></div>

<h2>九、结论</h2>
<div class="card" id="end"></div>
</div>
<script>
var D=''' + json.dumps(D, ensure_ascii=False) + ''';
(function(){
 document.getElementById('lead').innerHTML=
  '<p>① 2460 次跳跃的步长分布卡方 <b>p = 0.34</b>；顺时针 41.6%、逆时针 42.2%、停环 7.9%，随机是 41.7 / 41.7 / 8.3。<b>几乎贴着随机线。</b></p>'+
  '<p>② 12×12 转移 <b>p = 0.57</b>，二阶（跳几→跳几）<b>p = 0.23</b>。<b class="r">环位之间没有记忆。</b></p>'+
  '<p>③ lag 1~24 全部在 ±0.045 以内，<b>lag 12 = −0.023</b>。<b>没有年周期。</b></p>'+
  '<p>④ 但你这个模型有一个真发现：<b class="y">环位是 7 年唯一可比的坐标</b>。生肖每年重排，环位不重排。</p>';
 var mp=D.map13, cols=['#f0b429','#5ce1a4','#5b9bd5','#a074c4','#e06c75','#56b6c2','#c8a26a','#7a8b99','#d98c5f','#8fd18f','#9b8fd1','#e0a3c2'];
 var rh='';
 for(var k=1;k<=12;k++){
  rh+='<div><b>环 '+k+'</b> · '+mp[String(k)]+'<div style="color:#7d8b99;font-size:10px;margin-top:2px">'+D.codes[String(k)].map(function(x){return (x<10?'0':'')+x}).join(' ')+'</div></div>';
 }
 document.getElementById('rings').innerHTML=rh;
 var t2='';
 D.seq.forEach(function(s){
  var dc = s.d===0?'y':(s.d<=2?'g':'dim');
  t2+='<tr><td class="dim">'+s.issue+'</td><td>'+s.n+'</td><td>'+s.r+'</td><td>'+s.sx+'</td><td class="'+dc+'">'+s.d+'</td></tr>';
 });
 document.getElementById('t2').innerHTML=t2;
 var t3='';
 D.delta.forEach(function(c,i){
  var ac=c/D.delta.reduce(function(a,b){return a+b},0)*100;
  var dv=ac-8.33;
  t3+='<tr><td>'+i+'</td><td class="dim">'+c+'</td><td>'+ac.toFixed(2)+'%</td><td class="dim">8.33%</td><td class="'+(Math.abs(dv)>0.9?(dv>0?'g':'r'):'dim')+'">'+(dv>0?'+':'')+dv.toFixed(2)+'</td></tr>';
 });
 document.getElementById('t3').innerHTML=t3;
 document.getElementById('n3').innerHTML='卡方 <b>p = 0.3413</b>。单个格最大偏差只有 +0.89（Δ=4 步），12 格一起看属于正常波动。<br>顺 1~5 步合计 41.58%、逆 7~11 步 42.15%、停环 7.85%，随机为 41.67 / 41.67 / 8.33——<b>两个方向一样多，没有"总往一边跳"的事。</b>';
 var mx=0; D.mat.forEach(function(r){r.forEach(function(v){if(v>mx)mx=v})});
 var gh='<span></span>';
 for(var j=1;j<=12;j++) gh+='<span>'+j+'</span>';
 D.mat.forEach(function(row,i){
  gh+='<span>'+(i+1)+'</span>';
  row.forEach(function(v){
   var a=mx?Math.pow(v/mx,0.95):0;
   var lum=9+a*46;
   var bg='hsl(38,52%,'+lum.toFixed(1)+'%)';
   var fg=lum>32?'#0b0f14':'#dfe8f0';
   gh+='<i style="background:'+bg+';color:'+fg+'">'+v+'</i>';
  });
 });
 document.getElementById('heat').innerHTML=gh;
 var top=[];
 D.mat.forEach(function(row,i){
  var m=Math.max.apply(null,row), j=row.indexOf(m), s=row.reduce(function(a,b){return a+b},0);
  top.push('环 '+(i+1)+'（'+mp[String(i+1)]+'）→ 环 '+(j+1)+'（'+mp[String(j+1)]+'）'+ (m/s*100).toFixed(1)+'%');
 });
 document.getElementById('n4').innerHTML='整体卡方 <b>p = 0.5716</b>，无记忆。但每行总有个"最大值"，看起来像规律——<br><b>12 行 × 每行 12 格，光靠随机也会有一格比别的高。</b>下面是各行最大值，平均 11.6%，随机期望 8.3%，这 3.3 点的差就是"挑最大值"挑出来的：<br><span style="color:#7d8b99">'+top.join(' · ')+'</span>'+
  '<br><br><b class="y">这里有个最容易看错的地方：12 行里有 6 行的最大值都落在列 1（马）。</b>看着像"各个环都爱往马跳"，其实是<b>列 1 本来就被垫高</b>——环 1 是马、有 5 个码，2461 期里开出 266 次，其他环只有 188~207 次。<b>行最大值往高的那一列跑，是边际分布在推，不是转移概率。</b>';
 document.getElementById('t5').innerHTML=
  '<div class="sub">上一步 Δ=0（停环）之后，下一步跳几步</div>'+
  '<div style="font-size:11px;color:#9fb0bf;margin-top:5px">上一步停环之后、上一步 +1 之后，下一步的分布都与随机无差</div>'+
  '<table><thead><tr><th>老规则</th><th>结论</th></tr></thead><tbody>'+
  '<tr><td>整体二阶卡方</td><td class="dim">p = 0.2299</td></tr>'+
  '<tr><td>上一步停环后，下一步最常跳</td><td class="dim">与随机分布无差（12 格卡方不显著）</td></tr>'+
  '<tr><td>上一步 +1 后，下一步最常跳</td><td class="dim">同上</td></tr>'+
  '</tbody></table>'+
  '<div class="note"><b>也就是说：它跳几步，跟他上一步跳了几步没关系。</b>二阶都抓不到，更高阶就不用试了。</div>';
 var lags=[-0.0158,-0.0037,0.0313,0.0000,-0.0025,-0.0061,0.0140,-0.0053,-0.0012,-0.0130,-0.0182,-0.0233,0.0073,-0.0053,0.0150,-0.0104,-0.0122,0.0266,0.0446,-0.0241,-0.0190,-0.0318,-0.0189,0.0197];
 var lh='';
 lags.forEach(function(r,i){
  var w=Math.abs(r)/0.05*100;
  var bg=r>0?'#5ce1a4':'#ff6b6b';
  lh+='<div style="display:flex;align-items:center;gap:6px;margin-top:3px"><span style="width:26px;font-size:10px;color:#7d8b99">'+(i+1)+'</span>'+
      '<div style="flex:1;height:6px;background:#16232f;border-radius:3px"><b style="display:block;height:6px;width:'+Math.min(w,100)+'%;background:'+bg+';border-radius:3px"></b></div>'+
      '<span style="width:46px;text-align:right;font-size:10px;color:'+bg+'">'+r.toFixed(4)+'</span></div>';
 });
 document.getElementById('lags').innerHTML=lh;
 var t7='';
 var sum=D.cnt.reduce(function(a,b){return a+b},0);
 D.cnt.forEach(function(c,i){
  var k=i+1, n=D.codes[String(k)].length, ex=n/49*100;
  t7+='<tr><td>'+k+'</td><td>'+mp[String(k)]+'</td><td class="dim">'+n+'</td><td>'+(c/sum*100).toFixed(2)+'%</td><td class="dim">'+ex.toFixed(2)+'%</td><td class="'+(Math.abs(c/sum*100-ex)>0.4?'y':'dim')+'">'+((c/sum*100-ex)>0?'+':'')+(c/sum*100-ex).toFixed(2)+'</td></tr>';
 });
 document.getElementById('t7').innerHTML=t7;
 var a6=D.after6, s6=a6.reduce(function(a,b){return a+b},0), best=0;
 a6.forEach(function(v,i){if(v>a6[best])best=i});
 document.getElementById('next').innerHTML=
  '<div class="sub">本期 2026346（12-12）特码 18 → 环 6（牛）。历史上"上一期是环 6"共 '+s6+' 次，下期落点：</div>'+
  '<table><thead><tr><th>下期环位</th><th>生肖</th><th>次数</th><th>占比</th></tr></thead><tbody>'+
  a6.map(function(v,i){return '<tr><td>'+(i+1)+'</td><td>'+mp[String(i+1)]+'</td><td class="dim">'+v+'</td><td>'+(v/s6*100).toFixed(1)+'%</td></tr>'}).join('')+
  '</tbody></table>'+
  '<div class="note warn">历史最常落到 <b>环 1（马）12.2%</b>，但只有 '+s6+' 次样本、单项 z≈2.0，<b>12 格一起做 Bonferroni 校正后 p ≈ 0.54</b>——等于没有。这不是预测，只是把这张表摆出来给你看它有多平。</div>'+
  '<div class="sub" style="margin-top:10px">如果硬要按这张表押：<b class="y">环 1 = 马 = 01 13 25 37 49</b></div>'+
  '<div class="code">'+D.codes['1'].map(function(x){return '<i class="hl">'+(x<10?'0':'')+x+'</i>'}).join('')+'</div>';
 document.getElementById('end').innerHTML=
  '<p><b>1. 环上跳法完全无记忆。</b>步长 p=0.34、转移 p=0.57、二阶 p=0.23、lag 1~24 全在 ±0.045、lag12 是负的。2460 次跳跃里没有可算的路径。</p>'+
  '<p><b>2. 环位出现率 100% 等于码数比例（p=0.9949）。</b>马环 10.8% 不是因为马旺，是因为它 5 个码。这直接给出"九肖按环选"的天花板：选 9 环 = 它们码数之和 / 49。</p>'+
  '<p><b>3. 但这个模型换来了一个真东西：环位是唯一跨年可比的坐标。</b>生肖每年重排，环位不重排。<b class="y">以后所有跨年的检验都应该在环位坐标上做</b>，用生肖做等于每年换尺子量。</p>'+
  '<p><b>4. 结论和前面的号位审计一致：</b>随机过程里，换个坐标系看到的还是随机。<b>但换坐标系本身值得，因为它让 7 年的数据第一次能接着用。</b></p>';
})();
</script></body></html>'''
open('环位跳跃审计.html', 'w').write(H)
print('ok', len(H))
