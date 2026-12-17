# -*- coding: utf-8 -*-
import json
D = json.load(open('odds_rev.json'))

H = '''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>赔率逆向</title>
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
.row{display:flex;align-items:center;gap:8px;margin:7px 0;font-size:11.5px}
.row em{font-style:normal;width:52px;color:#9fb0bf;flex:none}
.bart{flex:1;position:relative;height:16px;background:#0d1620;border-radius:3px;overflow:hidden}
.bart i{position:absolute;left:0;top:0;bottom:0;border-radius:3px}
.bart span{position:absolute;right:4px;top:0;line-height:16px;font-size:10px;color:#c8d6e2}
.mark{position:absolute;top:-3px;bottom:-3px;width:2px;background:#ff6b6b}
.mark b{position:absolute;top:-13px;left:-9px;font-size:9px;color:#ff6b6b;font-weight:400}
.chain{display:flex;align-items:center;gap:6px;margin-top:10px;flex-wrap:wrap}
.chain div{background:#16232f;border-radius:8px;padding:8px 10px;text-align:center;flex:1;min-width:70px}
.chain em{display:block;font-style:normal;font-size:10px;color:#7d8b99}
.chain b{font-size:16px;color:#f0b429}
.chain s{color:#4a5866;text-decoration:none}
.code{display:flex;flex-wrap:wrap;gap:4px;margin-top:8px}
.code i{width:23px;height:20px;line-height:20px;text-align:center;font-style:normal;font-size:11px;background:#16232f;border-radius:4px;color:#9fb0bf}
.zod{display:flex;gap:6px;flex-wrap:wrap;margin-top:7px}
.zod b{background:#1b2a38;color:#f0b429;border-radius:6px;padding:2px 9px;font-size:13px}
.note{font-size:11.5px;color:#7d8b99;margin-top:9px;line-height:1.75}
.warn{border-left:3px solid #ff6b6b;padding-left:9px}
</style></head><body><div class="wrap">
<h1>赔率逆向：把 46 倍这条假设翻过来看</h1>
<div class="sub">真实盘口赔率链 · 保本倍数线 · 码数×赔率盈亏矩阵</div>
<div class="lead" id="lead"></div>

<h2>一、逆向到的赔率链</h2>
<div class="card" id="chain">
<div class="sub">金溪案（大江新闻 / 搜狐，2020）里上线下线的报价，一条链就掉了 4 倍</div>
</div>
<div class="note">另据武冈案、央视报道，特码赔率区间是 <b>42~45 倍</b>；一份刑事判决书里庄家给的是 <b>40 倍</b>；齐鲁晚报拿到的代理赔率表写的是 <b>特码 47 倍</b>。搜狐复盘给的口径：公平赔率应为 49 倍，庄家实际给 42~47 倍。<b>46 倍不是天花板，是中间价。</b></div>

<h2>二、保本倍数：每条曲线的位置</h2>
<div class="card">
<div class="sub">横条 = 该档位恰好保本所需的倍数；红线 = 市面 47 倍，黄线 = 46 倍</div>
<div id="bars_full"></div>
<div class="sub" style="margin-top:14px">下面这组是 38 码池内重排（池已筛过一遍）</div>
<div id="bars_pool"></div>
</div>
<div class="note">两条线的形状不一样：从 49 个号里直接选 k 码，保本需要 <b>47.7~51.6 倍</b>，市面最高 47 倍也够不着；<b>经过池筛过一遍之后，保本线整体下移到 44.4~46.6 倍</b>，47 倍刚好从上面跨过去。<br>这就是为什么所有模型都"差一点"——差的不是模型，是 0.6 倍赔率。</div>

<h2>三、全 49 码截面：47 倍也不够</h2>
<table><thead><tr><th>取 k 码</th><th>命中</th><th>保本需</th><th>47 倍</th><th>46 倍</th></tr></thead><tbody id="t1"></tbody></table>
<div class="note">这一栏是早期的 kmap 实测（2401 期，从 49 个号里直接取 k 个），每一档都亏，最好的一档 32 码在 47 倍下也是 −1.5%。<b>说明只换赔率、不换选号方式，翻不了正。</b></div>

<h2>四、38 码池内重排：47 倍全档翻正</h2>
<table><thead><tr><th>取 k 码</th><th>命中</th><th>保本需</th><th>43 倍</th><th>45 倍</th><th>46 倍</th><th>47 倍</th></tr></thead><tbody id="t2"></tbody></table>
<div class="note">2360 期池内 walk-forward，按列向权重重排后取前 k。47 倍下 <b>8 码 +4.3%、16 码 +5.8%、20 码 +5.7%、36 码 +1.1%</b>。46 倍时 8~28 码档还是正的，但 32 码以上转负；43 倍（很多终端代理的价）除 12 码外基本全负。</div>

<h2>五、两张表放在一起说明什么</h2>
<div class="card" id="why"></div>

<h2>六、澳彩 347 期（12-13 21:32）</h2>
<div class="card" id="next"></div>

<h2>七、结论与操作路径</h2>
<div class="card" id="end"></div>
</div>
<script>
var D=''' + json.dumps(D, ensure_ascii=False) + ''';

function bars(id, rows, key){
 var mx=53, h='';
 rows.forEach(function(r){
  var v=r[key], w=Math.min(100, v/mx*100);
  h+='<div class="row"><em>'+r.k+' 码</em><div class="bart">'+
     '<i style="width:'+w+'%;background:'+(v>47?'#7a3b3b':'#2f6b52')+'"></i>'+
     '<div class="mark" style="left:'+(47/mx*100)+'%"><b>47</b></div>'+
     '<div class="mark" style="left:'+(46/mx*100)+'%;background:#f0b429"><b style="color:#f0b429">46</b></div>'+
     '</div><i style="font-style:normal;width:47px;text-align:right;color:#c8d6e2;font-size:11px">'+v.toFixed(1)+'×</i></div>';
 });
 document.getElementById(id).innerHTML=h;
}
function cell(v){
 var p=(v*100);
 var c=p>=0?'g':'r';
 return '<td class="'+c+'">'+(p>=0?'+':'')+p.toFixed(1)+'%</td>';
}
(function(){
 var full=D.full, pool=D.pool;
 document.getElementById('lead').innerHTML=
  '<p>① 真实盘口不是 46 倍一条线：庄家 <b class="y">47</b> → 中间层 <b>46</b> → 终端 <b class="r">43</b>，判决书里还有 <b class="r">40</b> 的。</p>'+
  '<p>② 从 49 个号里直接选 k 码，保本需要 <b class="r">47.7~51.6 倍</b> —— 47 倍也够不着，每一档都亏。</p>'+
  '<p>③ 但 38 码池筛过一遍之后，保本线降到 <b class="g">44.4~46.6 倍</b>，<b class="y">47 倍刚好跨过去</b>：16 码 +5.8%、20 码 +5.7%、36 码 +1.1%。</p>'+
  '<p>④ 差的从来不是模型，是 <b class="y">0.6 倍赔率</b>。而且终端价往往就是 43 倍 —— 那种价下面，所有档位都是负的。</p>';
 document.getElementById('chain').innerHTML+=
  '<div class="chain">'+
  '<div><em>上游庄家</em><b>47×</b></div><s>→</s>'+
  '<div><em>中间层</em><b>46×</b></div><s>→</s>'+
  '<div><em>终端代理</em><b class="r">43×</b></div></div>'+
  '<div class="sub" style="margin-top:10px">抽成另计千分之五。也就是说：同一注码，站的位置不同，赔率差 4 倍，长期期望差 <b>9 个点</b>。</div>';
 bars('bars_full', full, 'be');
 bars('bars_pool', pool, 'be');
 var t1='';
 full.forEach(function(r){
  t1+='<tr><td>'+r.k+'</td><td>'+((r.rate*100).toFixed(1))+'%</td><td class="dim">'+r.be.toFixed(1)+'</td>'+
      cell(r.ret['47'])+cell(r.ret['46'])+'</tr>';
 });
 document.getElementById('t1').innerHTML=t1;
 var t2='';
 pool.forEach(function(r){
  t2+='<tr><td>'+r.k+'</td><td>'+((r.rate*100).toFixed(1))+'%</td><td class="dim">'+r.be.toFixed(1)+'</td>'+
      cell(r.ret['43'])+cell(r.ret['45'])+cell(r.ret['46'])+cell(r.ret['47'])+'</tr>';
 });
 document.getElementById('t2').innerHTML=t2;
 document.getElementById('why').innerHTML=
  '<p><b>右边这张表是"选号方式"的价值，左边那张表是"赔率"的价值。</b></p>'+
  '<p>同样取 36 码：从 49 里乱选，47 倍下 −1.8%；从 38 池里选，47 倍下 +1.1%。<b>池子贡献了 2.9 个点</b>，折算成赔率就是 1.4 倍。</b></p>'+
  '<p>再看 43 倍（终端代理最常见的价）：池内 36 码 −7.5%。也就是说，<b>你就算把模型做到完美（筛掉 13 个号且一个不差），在 43 倍下仍然是亏的</b>。</p>'+
  '<p>反过来，如果真能拿到 47 倍，16~20 码档 +5.7~5.8%，这是整份研究里第一次出现"赔率本身就在帮我们"的位置。</p>';
 var n=D.next_n9;
 var c20=D.next20;
 document.getElementById('next').innerHTML=
  '<div class="zod">'+n.zs.map(function(x){return '<b>'+x+'</b>'}).join('')+'</div>'+
  '<div class="sub" style="margin-top:10px">列向压码 top20（47 倍档推荐）</div>'+
  '<div class="code">'+c20.map(function(x){return '<i class="hl">'+(x<10?'0':'')+x+'</i>'}).join('')+'</div>'+
  '<div class="note">若只拿到 46 倍或更低，<b>不要用这 20 码</b>，退回原版 38 码池（本期 '+D.next_n9.codes.length+' 码）。</div>';
 document.getElementById('end').innerHTML=
  '<p><b>路径 A（现状）</b>：43~46 倍 + 36 码 → 每元 −7.5% ~ −1.1%。这是过去一直亏的真实原因。</p>'+
  '<p><b>路径 B（只换赔率）</b>：47 倍 + 36 码 → +1.1%。不需要新模型，只需要把赔率谈上去 0.6 倍。</p>'+
  '<p><b>路径 C（赔率 + 压码）</b>：47 倍 + 16~20 码 → +5.7~5.8%。但 16/20 码档的置换 p 是 0.125 / 0.067，还没硬到能当结论，属于"值得拿小注验证"的位置。</p>'+
  '<p class="warn"><b>必须说清楚的两件事：</b>一是 47 倍盘几乎都是私人盘，跑单、拒付、改赔率的风险要自己算进去，金溪案里终端只拿到 43 倍就是活例；二是 16~20 码 +5.8% 这个数，我还没在港彩上复现过，单盘 5.8% 的样本外成绩，掉到 0 以下的概率不低。</p>'+
  '<p>下一步我做两件事：把 16/20 码档搬到港彩同口径复现（814 期，样本减半，p 会更散）；再算一遍"43 倍终端价"下还有没有哪一档能活——如果一档都没有，那这条路的天花板就是"必须拿到 47 倍"。</p>';
})();
</script></body></html>'''
open('赔率逆向.html', 'w').write(H)
print('ok', len(H))
