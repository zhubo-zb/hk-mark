# -*- coding: utf-8 -*-
import json
S=json.load(open('split.json')); K=json.load(open('kmap.json'))
N9=json.load(open('final9.json'))['next9']
row=[]
for m,tag in (('mo_hist.json','澳彩'),('hk_hist.json','港彩')):
    d=S[m]
    for f,fl in (('f0.50','对半切'),('f0.67','2:1 切')):
        x=d['frac'][f]
        row.append(dict(m=tag,cut=fl,n=x['cut'],
            lab=x['best_lab'],bi=x['best_in'],bo=x['best_oos'],
            rlab=x['rev_lab'],ri=x['rev_in'],ro=x['rev_oos']))
D=dict(rows=row,
   tf={'澳彩':{'p':[0.7478,0.7588,0.7600],'m':0.7555,'n':801},
       '港彩':{'p':[0.7143,0.7331,0.7450],'m':0.7308,'n':252}},
   kmap={'澳彩':K['mo_hist.json'],'港彩':K['hk_hist.json']}, next=N9)
DATA=json.dumps(D,ensure_ascii=False)
H='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>分割复现：冠军规则全塌</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0f14;color:#e6edf3;font:14px/1.6 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:14px 10px 44px}
.wrap{max-width:760px;margin:0 auto}
h1{font-size:18px;line-height:1.4}
.sub{color:#8b98a5;font-size:12px;margin-top:5px}
h2{font-size:15px;margin:24px 0 8px;padding-left:8px;border-left:3px solid #f0b429}
.lead{background:linear-gradient(135deg,#16202b,#0d151d);border:1px solid #23384c;border-radius:12px;padding:14px;margin-top:12px}
.lead p{margin:8px 0;font-size:13.5px}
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
.src{font-size:11.5px;color:#7d8b99}
</style></head><body><div class="wrap">
<h1>往前拉样本：没有 2020 前的数据 → 改用分割复现，冠军规则全塌</h1>
<div class="sub">澳彩 2461 期 · 港彩 814 期 ｜ 全部样本外验证</div>
<div class="lead" id="lead"></div>

<h2>一、先说我找数据的结论：这条线是死的</h2>
<table><thead><tr><th>源</th><th>最早一期</th><th>结论</th></tr></thead><tbody id="t0"></tbody></table>
<div class="sub">期号 2020067 意味着它是 2020 年的第 67 期——档案就是从这一天开始的，连 2020 年 1-2 月的那 66 期都没有。更早的"澳门六合彩"是另一批私人盘，期号体系和号码规则都不同，混进来只会重演"港彩污染澳彩"那件事。</div>

<h2>二、既然样本加不了，就切两半：前段挑冠军，后段验</h2>
<table><thead><tr><th>盘口/切法</th><th>前段挑出的冠军</th><th>前段</th><th>后段验证</th></tr></thead><tbody id="t1"></tbody></table>
<div class="sub">这是所有检验里最狠的一刀：训练段 79~83% 的冠军，一换到没见过的段就掉到 73~77%，全部低于 79.6% 的保本线。反向再验一次同样塌——说明那 0.6 点不是学到的，是挑出来的。</div>

<h2>三、三折走查：每一折都用另外两折挑规则</h2>
<table><thead><tr><th>盘口</th><th>折1</th><th>折2</th><th>折3</th><th>加权 OOS</th><th>对保本线</th></tr></thead><tbody id="t2"></tbody></table>
<div class="sub">澳彩 75.55%，只比随机基线 74.7% 高 0.9 个点；港彩 73.08%，还在基线以下——这就是九肖这一层的真实含金量。</div>

<h2>四、押少码能不能救？8 到 40 码全档扫描</h2>
<table><thead><tr><th>码数</th><th>保本线</th><th>澳彩 OOS</th><th>差</th><th>港彩 OOS</th><th>差</th></tr></thead><tbody id="t3"></tbody></table>
<div class="sub">赔率固定 46 倍时，保本线 = 码数/46，跟押多少码无关地成比例。所有档位都稳定低 1.9~3.4 个点，<b>8 码档最扎眼：澳彩 15.49%，比随机的 16.33% 还低</b>——说明排序里连一点点信息都没有，不是"押得少就能赢"。</div>

<h2>五、那还剩什么</h2>
<div class="card" id="end"></div>

<h2>六、澳彩 347 期（今天 21:32 开）</h2>
<div class="card" id="c1"></div>
</div>
<script>
var D='''+DATA+''' ; var f=function(x){return (100*x).toFixed(2)+'%'};
(function(){
 document.getElementById('lead').innerHTML=
  '<p>① 2020 之前的澳彩数据：<b class="r">不存在</b>。彩友圈档案翻到底、369777 声明、figshare/zenodo 存档，三个源的最早一期都是 2020067（2020-03-07）。</p>'+
  '<p>② 换刀法：前段挑冠军、后段验证。8 组双向验证，冠军全部从 79~83% 掉到 <b class="r">73~77%</b>。</p>'+
  '<p>③ 三折走查：澳彩 <b>75.55%</b>、港彩 <b>73.08%</b>，保本线 79.6%。</p>'+
  '<p>④ 8~40 码全档扫：每一档都低保本 1.9~3.4 点；8 码档 15.49%，比随机 16.33% 还差。</p>';
 var t0=document.getElementById('t0');
 [['彩友圈 cyq369（源站）','2020067（2020-03-07）','翻到第 60 页就是底，再往前没有记录'],
  ['369777.cc / 369777 数据集','2020067（2020-03-07）','官方说明 "full draw history since 2020"'],
  ['figshare / Zenodo 存档','2020-03-07','同一份数据换个壳，2461 期']].forEach(function(r){
  var tr=document.createElement('tr');
  tr.innerHTML='<td>'+r[0]+'</td><td>'+r[1]+'</td><td class="src" style="text-align:left">'+r[2]+'</td>';
  t0.appendChild(tr)});
 var t1=document.getElementById('t1');
 D.rows.forEach(function(x){
  var tr=document.createElement('tr');
  tr.innerHTML='<td>'+x.m+'<br><span class="dim" style="font-size:10px">'+x.cut+' 第'+x.n+'期</span></td>'+
   '<td class="src" style="text-align:left">'+x.lab+'</td><td class="dim">'+f(x.bi)+'</td>'+
   '<td class="'+(x.bo>=0.796?'g':'r')+'">'+f(x.bo)+'</td>';
  t1.appendChild(tr)});
 var t2=document.getElementById('t2');
 ['澳彩','港彩'].forEach(function(m){
  var v=D.tf[m];var tr=document.createElement('tr');
  tr.innerHTML='<td>'+m+'</td><td class="dim">'+f(v.p[0])+'</td><td class="dim">'+f(v.p[1])+'</td><td class="dim">'+f(v.p[2])+'</td><td class="'+(v.m>=0.796?'g':'r')+'">'+f(v.m)+'</td><td class="r">'+(100*(v.m-0.796)).toFixed(1)+' 点</td>';
  t2.appendChild(tr)});
 var t3=document.getElementById('t3');
 Object.keys(D.kmap['澳彩']).forEach(function(k){
  var a=D.kmap['澳彩'][k],h=D.kmap['港彩'][k];var tr=document.createElement('tr');
  tr.innerHTML='<td>'+k+' 码</td><td class="dim">'+f(a.be)+'</td><td class="r">'+f(a.rate)+'</td><td class="r">'+(100*(a.rate-a.be)).toFixed(1)+'</td><td class="r">'+f(h.rate)+'</td><td class="r">'+(100*(h.rate-h.be)).toFixed(1)+'</td>';
  t3.appendChild(tr)});
 document.getElementById('end').innerHTML=
  '<p><b>1. 九肖这一层的信息量为 0。</b>样本外 75.5%（澳彩）、73.1%（港彩），保本线 79.6%。差的不是一点，是 4~6 个点，且任何码数档都补不回来。</p>'+
  '<p><b>2. 之前那些 78.5%、81.87% 全部是样本内数字。</b>它们的共同来源是"在全部历史上挑最好的那一条"——换段就还原成 75% 左右。这不是模型不行，是这层数据里没有可学的结构。</p>'+
  '<p><b>3. 唯一还没被否掉的东西是赔率。</b>46 倍是这里的地板价；如果哪个盘九肖给到 50 倍以上，75.5% 的命中率就能转正（75.5%×50=37.8，投入 36.6，净 +1.2）。这不是数学问题，是渠道比价问题。</p>'+
  '<p><b>4. 澳彩 347 照给，但按 75.5% 记账。</b>这不是"大概率中"，是"少输一点"。</p>';
 var z=D.next.zs.map(function(x){return '<b>'+x+'</b>'}).join('');
 var c=D.next.codes.map(function(x){return '<i>'+(x<10?'0':'')+x+'</i>'}).join('');
 document.getElementById('c1').innerHTML='<div class="sub">冷50+概率名次和 / 连错 2 期停 1 期｜样本外期望 75.5%</div><div class="zod">'+z+'</div><div class="code">'+c+'</div><div class="sub" style="margin-top:8px">共 '+D.next.codes.length+' 码</div>';
})();
</script></body></html>'''
open('分割复现.html','w').write(H); print('ok',len(H))
