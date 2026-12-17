# -*- coding: utf-8 -*-
import json
P1 = json.load(open('miss_probe.json'))
P3 = json.load(open('miss_probe3.json'))
YR = json.load(open('miss_year.json'))
N9 = json.load(open('final9.json'))['next9']
D = dict(tab=P1['tab'][:10], rows=P3['rows'],
         hier=[[[a, b] for a, b in h] for h in P3['hier']],
         eb=P3['eb'], e1=P3['e1'], pm=P3['perm_med'], p95=P3['perm95'], pmax=P3['perm_max'], p=P3['p'],
         yr=YR['rows'], pos=YR['pos'], codes=N9['codes'], zs=N9['zs'],
         base=P3['base'])

H = '''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>逆向修漏洞</title>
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
.bar{height:5px;background:#16232f;border-radius:3px;position:relative;margin-top:3px}
.bar b{display:block;height:5px;border-radius:3px}
.note{font-size:11.5px;color:#7d8b99;margin-top:9px;line-height:1.75}
.warn{border-left:3px solid #ff6b6b;padding-left:9px}
.ok{border-left:3px solid #5ce1a4;padding-left:9px}
.big{border-left:3px solid #f0b429;padding-left:9px}
</style></head><body><div class="wrap">
<h1>逆向修漏洞：从没中的 506 期反推，只有 1 号一个洞值得补</h1>
<div class="sub">2361 期池记录 · 漏 21.43% · 47 倍口径 · 训练 1573 / 测试 788</div>
<div class="lead" id="lead"></div>

<h2>一、不看中的，看没中的</h2>
<div class="card">
<div class="sub">池漏率极端分化——同一套投票法，对 1 号漏一半，对 36 号几乎不漏</div>
<table><thead><tr><th>号码</th><th>开出</th><th>池含</th><th>漏率</th></tr></thead><tbody id="t1"></tbody></table>
<div class="note">整体漏 21.43%，但 1 号漏 <b class="r">49.2%</b>、36 号只漏 <b class="g">4.8%</b>，差 10 倍。漏期特码分布卡方 <b>p = 0.0004</b>——不是均匀的，池对某些号有系统性盲区。</div>
</div>

<h2>二、为什么只有 1 号值得补</h2>
<div class="card">
<div class="sub">补一个号的代价：每加 1 码，命中要涨 ≥ h/k = 2.148 点才不亏</div>
<table><thead><tr><th>护住</th><th>漏率</th><th>漏期开出</th><th>Δ命中</th><th>Δ码数</th><th>净收益</th></tr></thead><tbody id="t2"></tbody></table>
<div class="note">1 号是唯一的"双高号"：抽出次数最多（63 次，全池最高之一），漏率也最高（49.2%）。<b>它漏的 31 次里，每次都白白丢掉。</b><br>25 号、37 号漏率跟 1 号差不多（41.9% / 38.3%），但补上去净收益是 <b class="r">−0.134</b>——因为它们的漏期只开出 18 次，补回来抵不过多出的码。</div>
</div>

<h2>三、时间切分验证：训练挑、测试验</h2>
<div class="card">
<table><thead><tr><th>方案</th><th>训练段 EV</th><th>测试段 EV</th></tr></thead><tbody id="t3"></tbody></table>
<div class="note">"训练段漏率最高"挑出来的就是 1 号（48.7%），没有用测试段的任何信息。<b>测试段 EV 从 +4.32% 抬到 +5.10%，+0.78 点。</b></div>
</div>

<h2>四、置换对照：它真的越过了噪音</h2>
<div class="card" id="perm"></div>

<h2>五、逐年账：4 正 3 负，靠两个大年撑着</h2>
<div class="card">
<table><thead><tr><th>年份</th><th>期数</th><th>原池 EV</th><th>护1号 EV</th><th>差</th></tr></thead><tbody id="t4"></tbody></table>
<div class="note warn">诚实看：2022 年 −0.34、2025 年 −0.43、2024 年 −0.03，都是负的或没动。整个 +3.60 的累计里，2023 的 +1.17 和 2026 的 +2.37 占了 <b>98%</b>。<br><b>这不是"每年都灵"的规则，是"多数年份小亏、个别年份大赚"的规则。</b></div>
</div>

<h2>六、这个洞是怎么来的</h2>
<div class="card" id="mech"></div>

<h2>七、347 期（12-13 21:32）：池补到 37 码</h2>
<div class="card" id="next"></div>

<h2>八、结论</h2>
<div class="card" id="end"></div>
</div>
<script>
var D=''' + json.dumps(D, ensure_ascii=False) + ''';
(function(){
 var b=D.base;
 document.getElementById('lead').innerHTML=
  '<p>① 把 2361 期里<b>没中的 506 期</b>单独拎出来看，漏不是均匀撒的：1 号漏 49.2%，36 号只漏 4.8%。</p>'+
  '<p>② 11 个号逐个算"补上去划不划算"，只有 <b class="y">1 号</b>净赚：Δ命中 +1.31 点，代价只涨 0.42 码。</p>'+
  '<p>③ 训练段挑出 1 号、测试段验证：EV <b>+4.32% → +5.10%</b>（+0.78 点）；300 次随机单号全部低于它。</p>'+
  '<p>④ 但逐年是 4 正 3 负，靠 2023 和 2026 撑。<b class="r">能用，不能重仓。</b></p>';
 var t1='';
 D.tab.forEach(function(r){
  var k=r[0], n=r[1], c=r[2], m=r[3]*100;
  var col = m>=40?'r':(m>=25?'y':'g');
  t1+='<tr><td>'+ (k<10?'0':'') +k +' 号</td><td>'+n+'</td><td>'+c+'</td><td class="'+col+'">'+m.toFixed(1)+'%</td></tr>';
 });
 document.getElementById('t1').innerHTML=t1;
 var t2='';
 D.rows.slice().sort(function(a,b){return b[7]-a[7]}).forEach(function(r){
  if(r[7]<-0.15) return;
  var col = r[7]>0.05?'g':(r[7]>0?'y':'dim');
  t2+='<tr><td>'+ (r[0]<10?'0':'') +r[0]+' 号</td><td>'+(r[1]*100).toFixed(1)+'%</td><td>'+r[3]+'</td><td>+'+r[4].toFixed(2)+'</td><td>+'+r[5].toFixed(2)+'</td><td class="'+col+'"><b>'+(r[7]>0?'+':'')+r[7].toFixed(3)+'</b></td></tr>';
 });
 document.getElementById('t2').innerHTML=t2;
 var t3='';
 var lbl=['不护（原池）','护 1 号','护 1+40','护 1+40+25'];
 D.hier.forEach(function(h,i){
  var tr=h[0], te=h[1];
  var e1=tr[0]*47/tr[1]-1, e2=te[0]*47/te[1]-1;
  var cls=i===0?'dim':(e2>e1?'g':'r');
  t3+='<tr><td>'+lbl[i]+'</td><td>'+(e1*100).toFixed(2)+'%</td><td class="'+cls+'"><b>'+(e2*100).toFixed(2)+'%</b></td></tr>';
 });
 document.getElementById('t3').innerHTML=t3;
 document.getElementById('perm').innerHTML=
  '<div class="sub">测试段，300 次随机换一个号护住，比 EV</div>'+
  '<table><thead><tr><th>方案</th><th>EV</th></tr></thead><tbody>'+
  '<tr><td>原池</td><td class="dim">'+(D.eb*100).toFixed(2)+'%</td></tr>'+
  '<tr><td>随机护一个号：中位</td><td class="dim">'+(D.pm*100).toFixed(2)+'%</td></tr>'+
  '<tr><td>随机护一个号：95% 分位</td><td class="dim">'+(D.p95*100).toFixed(2)+'%</td></tr>'+
  '<tr><td>随机护一个号：300 次最好</td><td class="y">'+(D.pmax*100).toFixed(2)+'%</td></tr>'+
  '<tr><td><b>护 1 号</b></td><td class="g"><b>'+(D.e1*100).toFixed(2)+'%</b></td></tr>'+
  '</tbody></table>'+
  '<div class="note ok"><b>300 次随机里没有一次达到它</b>（最好的一次 4.64%，护 1 号 5.10%）。单次置换的 p ≈ 0.003；<br>但我是在 11 个候选号里挑的，按 Bonferroni 乘 11 → <b>p ≈ 0.037</b>，擦边过。这就是它的真实分量。</div>';
 var t4='';
 D.yr.forEach(function(o){
  var de=o.de;
  var cls=de>0.3?'g':(de>0?'dim':'r');
  var w=Math.min(Math.abs(de)/3*100,100);
  t4+='<tr><td>'+o.y+'</td><td class="dim">'+o.n+'</td><td>'+o.eb.toFixed(2)+'%</td><td>'+o.e1.toFixed(2)+'%</td><td class="'+cls+'">'+(de>0?'+':'')+de.toFixed(2)+'</td></tr>';
  t4+='<tr><td colspan="5" style="border:0;padding-top:0;padding-bottom:8px"><div class="bar"><b style="width:'+w+'%;background:'+(de>0?'#5ce1a4':'#ff6b6b')+'"></div></td></tr>';
 });
 document.getElementById('t4').innerHTML=t4;
 document.getElementById('mech').innerHTML=
  '<p>1 号在 49 码里是<b>最小号</b>，也是"49↔1 接回"的那个边界号。B/C/D 三法投票时，边界号在跨期、镜像、取尾这几类判定里反复被推到排除区的前列，然后被"护头"规则之外的名义顺理成章地排掉。</p>'+
  '<p>反过来，36 号几乎总被留在池里——它是另一端被过度保护的那一头。</p>'+
  '<p class="true">这就是为什么"漏"不是随机的（p=0.0004）：<b>它不是开奖在挑号，是打分器自己在边界上留了个口子。</b>逆向的价值就在这——正向优化打分器十几轮全是 0 增量，从这个口子反着找，第一次拿到了能过置换的东西。</p>';
 var c=D.codes.filter(function(x){return x!==1});
 var full=c.concat([1]).sort(function(a,b){return a-b});
 document.getElementById('next').innerHTML=
  '<div class="sub">九肖（沿用原池口径）</div><div class="code" style="margin-top:5px">'+D.zs.map(function(x){return '<i style="width:auto;padding:0 8px">'+x+'</i>'}).join('')+'</div>'+
  '<div class="sub" style="margin-top:10px">37 码（原 36 码 + 补回 <b class="g">01</b>）</div>'+
  '<div class="code">'+full.map(function(x){return '<i'+(x===1?' class="hl"':'')+'>'+(x<10?'0':'')+x+'</i>'}).join('')+'</div>'+
  '<div class="note">原池 36 码里没有 01（它被排掉了，正好踩在有 49% 漏率的那个洞上）。<b>按这条规则补回来，码数 36 → 37。</b>47 倍下期望从 +4.3% 抬到 +5.1% 的量级——但记住第五节，单年会亏。</div>';
 document.getElementById('end').innerHTML=
  '<p><b>1. 这条路是通的，但很薄。</b>正向改打分器十几轮全 0 增量；反过来从 506 期失误里找，挖到 1 号这一个洞，测试段 +0.78 点、300 次置换全过（校正后 p≈0.037）。</p>'+
  '<p><b>2. 洞是真的，机制是打分器边界偏置。</b>漏期分布 p=0.0004、1 号漏率训练 48.7% / 测试 50.0% 两个时段咬得住，不是抽样波动。</p>'+
  '<p><b>3. 但只有 1 号能用。</b>25/37 号漏率同为 38~42%，补上去净收益 −0.134。原因是它们漏期只开出 18 次，抵不过多出的 0.42 码。</p>'+
  '<p><b>4. 逐年 4 正 3 负。</b>2022 −0.34、2025 −0.43、2024 −0.03。累计 +3.60 里 98% 来自 2023 和 2026。<b class="r">当辅助规则用，别当保本依据。</b></p>';
})();
</script></body></html>'''
open('逆向修漏洞.html', 'w').write(H)
print('ok', len(H))
