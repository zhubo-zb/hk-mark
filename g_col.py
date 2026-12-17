# -*- coding: utf-8 -*-
import json

c1 = json.load(open('coldev.json'))
c2 = json.load(open('coldev2.json'))
c3 = json.load(open('coldev3.json'))
c4 = json.load(open('coldev4.json'))
c5 = json.load(open('coldev5.json'))
N9 = json.load(open('final9.json'))['next9']

D = {
 'mo': {k: c1['mo'][k] for k in ('col_chi_p', 'trans_p', 'repeat', 'diff_p', 'row_chi_p', 'col_cnt', 'autocorr_max', 'autocorr_arg')},
 'hk': {k: c1['hk'][k] for k in ('col_chi_p', 'trans_p', 'repeat', 'diff_p', 'row_chi_p', 'col_cnt', 'autocorr_max', 'autocorr_arg')},
 'pos': {'mo': {k: v['p'] for k, v in c1['pos_mo'].items() if v['p'] < 1.0},
         'hk': {k: v['p'] for k, v in c1['pos_hk'].items() if v['p'] < 1.0}},
 'wf': {k: v for k, v in c1['wf'].items()},
 'wfp': c2['wf_perm'],
 'leak': {'v1': [c1.get('colpred_mo', {}).get('rate', 0.167), c1.get('colpred_hk', {}).get('rate', 0.187)],
          'v2': [c2['mo']['rate'], c2['hk']['rate'],
                 c2['mo']['p'], c2['hk']['p'], c2['mo']['null_q95'], c2['hk']['null_q95']]},
 'scan': [c3['tab'][str(k)] for k in (8, 12, 16, 20, 24, 28, 32, 36, 38)],
 'perm': c4['perm'],
 'next': c4['next'],
 'nextrc': c5['next'],
 'n9': N9,
}

H = '''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>列向开发</title>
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
table{width:100%;border-collapse:collapse;font-size:12px;margin-top:8px}
th,td{padding:6px 3px;border-bottom:1px solid #1a2633;text-align:right}
th:first-child,td:first-child{text-align:left}
th{color:#7d8b99;font-size:10.5px;font-weight:500}
.g{color:#5ce1a4}.r{color:#ff6b6b}.y{color:#f0b429}.dim{color:#7d8b99}
.zod{display:flex;gap:6px;flex-wrap:wrap;margin-top:7px}
.zod b{background:#1b2a38;color:#f0b429;border-radius:6px;padding:2px 9px;font-size:13px}
.code{display:flex;flex-wrap:wrap;gap:4px;margin-top:8px}
.code i{width:23px;height:20px;line-height:20px;text-align:center;font-style:normal;font-size:11px;background:#16232f;border-radius:4px;color:#9fb0bf}
.code i.hl{background:#3a2a12;color:#f0b429}
.k{display:flex;gap:6px;margin-top:10px;flex-wrap:wrap}
.k span{flex:1;min-width:88px;background:#0d1620;border:1px solid #1c2c3a;border-radius:8px;padding:8px 9px}
.k em{display:block;font-style:normal;font-size:10.5px;color:#7d8b99}
.k b{font-size:17px}
.ma{display:grid;grid-template-columns:repeat(7,1fr);gap:3px;margin-top:8px}
.mc{border-radius:4px;text-align:center;font-size:10px;padding:5px 0;color:#c8d6e2}
.note{font-size:11.5px;color:#7d8b99;margin-top:8px;line-height:1.7}
</style></head><body><div class="wrap">
<h1>列向开发：把 49 个号挂到矩阵的两根轴上</h1>
<div class="sub">7×7 列轴 · 期号位置条件 · 池内压码 · 全带置换校正</div>
<div class="lead" id="lead"></div>

<h2>一、7×7 列轴本身</h2>
<div class="card"><div id="mcol"></div>
<div class="note" id="ncol"></div></div>
<div class="card"><div class="sub">按列数出的号（每列 7 个）</div><div class="ma" id="grid"></div></div>

<h2>二、期号位置条件（第 i 期落在 mod W 的第几位）</h2>
<table><thead><tr><th>窗口 W</th><th>澳彩 p</th><th>港彩 p</th></tr></thead><tbody id="tp"></tbody></table>
<div class="sub">36 码 walk-forward 命中率（基线 73.47%，保本 78.26%）</div>
<table><thead><tr><th>组合</th><th>命中</th><th>置换中位</th><th>95%</th><th>p</th></tr></thead><tbody id="tw"></tbody></table>

<h2>三、先打自己的脸：一次假超额</h2>
<div class="card" id="lk"></div>

<h2>四、池内按列向量压码（真正能落地的部分）</h2>
<table><thead><tr><th>取前 k 码</th><th>命中</th><th>保本</th><th>每元</th><th>随机基线</th><th>置换 p</th></tr></thead><tbody id="ts"></tbody></table>
<div class="note" id="ns"></div>

<h2>五、澳彩 347 期（12-13 21:32）</h2>
<div class="card" id="next"></div>
<div class="card"><div class="sub">行×列双坐标联合（更细的版本，已证明更差）</div><div class="code" id="rc"></div>
<div class="note">行频 <span id="rw"></span> ｜ 列频 <span id="cl"></span></div></div>

<h2>六、结论</h2>
<div class="card" id="end"></div>
</div>
<script>
var D=''' + json.dumps(D, ensure_ascii=False) + ''';
(function(){
 var mo=D.mo,hk=D.hk;
 document.getElementById('lead').innerHTML=
  '<p>① 7×7 列轴：列分布澳彩 p=<b class="dim">'+mo.col_chi_p+'</b>、港彩 <b class="dim">'+hk.col_chi_p+'</b>；列间转移 <b class="dim">'+mo.trans_p+' / '+hk.trans_p+'</b>。两根轴都是平的。</p>'+
  '<p>② 期号位置条件（mod 5/7/9）：澳彩最好 W5 p=0.298，港彩全 >0.5。</p>'+
  '<p>③ <b class="r">第一次跑出 7 码 16.70%，高过 15.22% 的保本线。</b>查代码——规则里用了当期及未来的列。改成只用历史后掉回 <b class="y">14.16%</b>，比随机 14.29% 还低。</p>'+
  '<p>④ 唯一能落地的：拿列向权重在 38 码池里重排，16 码档每元 <b class="y">+3.5%</b>、20 码档 <b class="y">+3.4%</b>；但置换 p=0.125 / 0.067，四档一起看 0.27 —— <b class="r">还不能算数</b>。</p>';
 document.getElementById('mcol').innerHTML='<table><thead><tr><th>指标</th><th>澳彩</th><th>港彩</th></tr></thead><tbody>'+
  '<tr><td>列分布卡方 p</td><td class="dim">'+mo.col_chi_p+'</td><td class="dim">'+hk.col_chi_p+'</td></tr>'+
  '<tr><td>列转移 7×7 卡方 p</td><td class="dim">'+mo.trans_p+'</td><td class="dim">'+hk.trans_p+'</td></tr>'+
  '<tr><td>同列重复率（随机 14.29%）</td><td>'+(mo.repeat*100).toFixed(1)+'%</td><td>'+(hk.repeat*100).toFixed(1)+'%</td></tr>'+
  '<tr><td>列差 mod 7 分布 p</td><td class="dim">'+mo.diff_p+'</td><td class="dim">'+hk.diff_p+'</td></tr>'+
  '<tr><td>行轴卡方 p（对照）</td><td class="dim">'+mo.row_chi_p+'</td><td class="dim">'+hk.row_chi_p+'</td></tr>'+
  '<tr><td>列序列自相关峰值（lag / 值）</td><td>'+(mo.autocorr_arg)+' / '+mo.autocorr_max+'</td><td>'+(hk.autocorr_arg)+' / '+hk.autocorr_max+'</td></tr>'+
  '</tbody></table>';
 document.getElementById('ncol').innerHTML='同列重复率澳彩 15.2%、港彩 13.0%，random 14.29%；2461 期的标准误 0.71 个点，差 0.9 点 = 1.3 个标准差，p 在 0.2 上下。自相关峰值都在 0.03~0.10 之间，30 个 lag 里挑最大也会这么高。';
 var g='';for(var c=0;c<7;c++){var s='';for(var r=0;r<7;r++){s+=(r*7+c+1)+(r===6?'':'<br>')}g+='<div class="mc" style="background:#16232f">'+s+'</div>'}
 document.getElementById('grid').innerHTML=g;
 var tp='';['W5','W7','W9'].forEach(function(k){tp+='<tr><td>'+k+'</td><td class="dim">'+(D.pos.mo[k]||1)+'</td><td class="dim">'+(D.pos.hk[k]||1)+'</td></tr>'});
 document.getElementById('tp').innerHTML=tp;
 var tw='';Object.keys(D.wfp).forEach(function(k){var v=D.wfp[k];
  tw+='<tr><td>'+k.replace('_',' ')+'</td><td class="'+(v.obs>=0.7826?'g':'')+'">'+(v.obs*100).toFixed(1)+'%</td><td class="dim">'+(v.med*100).toFixed(1)+'%</td><td class="dim">'+(v.q95*100).toFixed(1)+'%</td><td class="dim">'+v.p+'</td></tr>'});
 document.getElementById('tw').innerHTML=tw;
 var lk=D.leak;
 document.getElementById('lk').innerHTML=
  '<p>v1 的规则：看历史里"上期落在第 c 列"之后，下期常落到哪一列，就在那一列取 7 码。跑出来澳彩 <b class="r">16.70%</b>、港彩 <b class="r">18.70%</b>，7 码保本线是 15.22% —— 一眼看是正期望。</p>'+
  '<p>问题是代码里 <code style="color:#ffb3b3">nxt = c[1:]</code> 取了整条序列，把当期和未来的列也算进了"历史"。改成就地前缀后：澳彩 <b>14.16%</b>（2401 期 340 中）、港彩 <b>11.54%</b>，都低于随机 14.29%；置换 200 次，澳彩 p='+lk.v2[2]+'、港彩 p='+lk.v2[3]+'。</p>'+
  '<p><b>这条要记牢：</b>任何一次"看着能过保本线"的结果，先怀疑它偷看了未来。这次它偷了，退回原点。</p>';
 var ts='';
 D.scan.forEach(function(t){
  var pk=D.perm[String(t.k)];var p=Math.round(t.k);
  var pp=pk?pk.p:'-';
  ts+='<tr><td>'+p+' 码</td><td>'+((t.rate*100).toFixed(1))+'%</td><td class="dim">'+((t.breakeven*100).toFixed(1))+'%</td>'+
   '<td class="'+(t.ret>0?'g':'r')+'">'+(t.ret*100>=0?'+':'')+(t.ret*100).toFixed(1)+'%</td>'+
   '<td class="dim">'+((t.rand_rate*100).toFixed(1))+'%</td><td class="dim">'+pp+'</td></tr>'});
 document.getElementById('ts').innerHTML=ts;
 document.getElementById('ns').innerHTML='"每元"= 命中率 × 46 ÷ 码数 − 1。这张表跟前面 kmap 的 8~40 码扫描反过来了：从全 49 里选 8 码一律亏 1.9~3.4 点，但从 38 池里按列向权重选 8~20 码反而小正 —— 差额来自"池本身已经筛过一遍"，不是列向的功劳。同码数的随机排序基线就在 0 附近，列向只多给 0.4~0.6 点，置换一看就散。';
 var n=D.next;
 var zoh='<div class="zod">'+D.n9.zs.map(function(x){return '<b>'+x+'</b>'}).join('')+'</div>';
 var hl=new Set(n.codes20);
 var cd='<div class="code">'+n.pool.map(function(x){return '<i class="'+(hl.has(x)?'hl':'')+'">'+(x<10?'0':'')+x+'</i>'}).join('')+'</div>';
 document.getElementById('next').innerHTML='<div class="sub">列向位置 = 序列索引 2461 mod 5 = '+(n.pos)+'</div>'+zoh+cd+
  '<div class="k"><span><em>列向 8 码</em><b class="y">'+n.codes8.map(function(x){return (x<10?'0':'')+x}).join(' ')+'</b></span></div>'+
  '<div class="k"><span><em>列向 16 码</em><b class="y">'+n.codes16.map(function(x){return (x<10?'0':'')+x}).join(' ')+'</b></span></div>'+
  '<div class="k"><span><em>38 码池原版</em><b class="dim">'+n.pool.length+' 码</b></span></div>'+
  '<div class="note">金色 = 列向排在前 20 的码。8 码档回测每元 +2.1%、16 码档 +3.5%，但置换 p=0.48 / 0.13，只能当观察位。</div>';
 document.getElementById('rc').innerHTML=D.nextrc.c8.map(function(x){return '<i>'+(x<10?'0':'')+x+'</i>'}).join('');
 document.getElementById('rw').textContent=D.nextrc.roww.join(' / ');
 document.getElementById('cl').textContent=D.nextrc.colw.join(' / ');
 document.getElementById('end').innerHTML=
  '<p><b>1. 列向没有新结构。</b>列分布、列转移、同列重复、列差、位置条件，六项里最好 p=0.298；行轴对照 p=0.111 也只是擦边，且是 5 个窗口里挑的。</p>'+
  '<p><b>2. 行×列双坐标更差。</b>8 码档 16.23%（随机 17.99%），16 码 33.86%（随机 35.34%），两个都低于噪音中位，说明加维度只是加噪。</p>'+
  '<p><b>3. 唯一留下的是"池内压码"这条路。</b>16 码档 +3.5%、20 码档 +3.4%，是这份研究里第一次在 20 码以内出现正号，但 p=0.125 / 0.067，四档一起看 0.27。它可能是真的池内信息，也可能只是这一段的运气——要判它，得再拿港彩做同口径复现（港彩池只有 814 期，样本减半，p 会更散）。</p>'+
  '<p><b>4. 下一步我会做的是：</b>把"池内列向压码"搬到港彩、台彩同口径复现；两盘同时正才算数，一正一负就直接扔。</p>';
})();
</script></body></html>'''
open('列向开发.html', 'w').write(H)
print('ok', len(H))
