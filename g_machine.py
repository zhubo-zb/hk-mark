# -*- coding: utf-8 -*-
import json,os
P=json.load(open('perm3.json')) if os.path.exists('perm3.json') else None
T5=json.load(open('top5.json')); C=json.load(open('cross_market.json'))
C2=json.load(open('cross2.json')); C3=json.load(open('cross3.json'))
def pct(x): return '%.2f%%'%(100*x)
# 置换直方图
bins=[]
if P:
    import numpy as np
    pr=np.array(P['perm'])*100
    lo=pr.min()-0.3; step=0.4
    for i in range(12):
        a=lo+i*step; b=a+step
        bins.append([round(a,2),round(b,2),int(((pr>=a)&(pr<b)).sum())])
data=dict(perm=P and dict(best=P['best'],med=P['med'],p95=P['p95'],p99=P['p99'],mx=P['mx'],
           p=P['p'],rep=P['rep'],R=P['R'],bins=bins,lab=P['lab']),
          top5=T5, cross=C, cross2=C2, cross3=C3)
DATA=json.dumps(data,ensure_ascii=False)
HTML='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>机器级自证：3362 条规则 × 200 次置换 × 3 个盘</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0f14;color:#e6edf3;font:14px/1.62 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:14px 10px 44px}
.wrap{max-width:760px;margin:0 auto}
h1{font-size:18px;line-height:1.4}
.sub{color:#8b98a5;font-size:12px;margin-top:5px}
h2{font-size:15px;margin:24px 0 8px;padding-left:8px;border-left:3px solid #f0b429}
.card{background:#0f1a25;border:1px solid #1c2c3a;border-radius:12px;padding:13px;margin-top:10px}
.lead{background:linear-gradient(135deg,#121f2c,#0d151d);border:1px solid #23384c;border-radius:12px;padding:14px;margin-top:12px}
.lead p{margin:6px 0;font-size:13.5px}
.lead b{color:#5ce1a4}
table{width:100%;border-collapse:collapse;font-size:12px;margin-top:8px}
th,td{padding:7px 5px;border-bottom:1px solid #1a2633;text-align:right}
th:first-child,td:first-child{text-align:left}
th{color:#7d8b99;font-weight:500;font-size:11px}
.g{color:#5ce1a4}.r{color:#ff6b6b}.y{color:#f0b429}.b{color:#5aa9ff}
.kv{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.kv div{flex:1 1 46%;background:#0f1a25;border:1px solid #1c2c3a;border-radius:9px;padding:9px 10px}
.kv b{display:block;font-size:18px}.kv span{font-size:11px;color:#7d8b99}
.bar{margin-top:10px}
.brow{display:flex;align-items:center;gap:6px;font-size:10.5px;color:#7d8b99;margin-bottom:3px}
.brow i{flex:0 0 52px;font-style:normal;text-align:right}
.brow u{height:11px;background:#1d3d5c;border-radius:2px;text-decoration:none}
.brow b{flex:0 0 26px;font-size:10px;color:#8b98a5}
.note{background:#151a12;border:1px solid #3a2f10;border-radius:10px;padding:11px;margin-top:10px;font-size:12.5px;color:#d9c68a}
.warn{background:#1a1113;border:1px solid #3a1418;border-radius:10px;padding:11px;margin-top:10px;font-size:12.5px;color:#e8a0a5}
</style></head><body><div class="wrap">
<h1>把「聪明」交给机器：3362 条规则 × 200 次置换 × 3 个盘口</h1>
<div class="sub">2361 期澳彩 ｜ 41 个信号 ｜ 3362 条规则全枚举 ｜ 打乱重跑 200 次 ｜ 台彩/港彩 独立验证</div>

<div class="lead" id="lead"></div>

<h2>一、先说我自己的翻车</h2>
<div class="warn" id="leak"></div>
<div class="sub">这条规则叫「+上上期肖 −转移计数」。转移计数本该只数 t 期之前的转移，我第一次把当期也算进去了——正确的那一个肖因此多拿 1 分，于是"选低计数" 等于在躲答案。修掉这一行，85.05% 掉到 78.4%。<b>凡是突然多出 6 个点的"发现"，先怀疑泄漏，不是先高兴。</b></div>

<h2>二、3362 条规则跑完，第一名长这样</h2>
<table><thead><tr><th>规则</th><th>命中</th><th>码数</th><th>每元</th><th>最长连错</th></tr></thead><tbody id="t5"></tbody></table>
<div class="sub">信号库：生肖/号码模 12 类 的 5→300 期冷热、遗漏、动量、上期/上上期/上三期、转移计数与转移率、相位距离；规则：单信号正反 + 任意两信号四组合，共 3362 条。全部只用 t 期之前的数据。</div>

<h2>三、把开奖序列打乱 200 次，看纯噪音能刷多高</h2>
<div class="kv" id="permkv"></div>
<div class="bar" id="hist"></div>
<div id="permp"></div>

<h2>四、最狠的一招：把同一组 9 肖搬到别的盘</h2>
<table><thead><tr><th>盘口</th><th>用谁的规则</th><th>期数</th><th>命中</th><th>保本线</th></tr></thead><tbody id="cx"></tbody></table>
<div class="sub">同一组 9 肖、同一个日期，台彩和澳彩当晚各自独立开奖。如果 78.5% 是真规律，搬到台彩也该有 78%；实际 71.1%，比随机基线 74.7% 还低。</div>

<h2>五、但台彩自己有它自己的周期</h2>
<table><thead><tr><th>盘口</th><th>最优窗口</th><th>全样本命中</th><th>前半选窗→后半验证</th></tr></thead><tbody id="own"></tbody></table>
<div class="sub">每个盘自己扫窗口：前半 150 期挑最好的 w，再去后面 150+ 期验证。台彩 w=30 在前半 81.05%、后半 81.50%，跨过保本线 79.8%，是目前唯一"换盘还能站住"的一段。</div>

<h2>六、所以下一步是什么</h2>
<div class="card" id="next"></div>
</div>
<script>
var D='''+DATA+''' ;
var pct=function(x){return (x*100).toFixed(2)+'%'};
(function(){
 var P=D.perm;
 var lead=document.getElementById('lead');
 var p=P?P.p:null;
 lead.innerHTML=
  '<p>① 全枚举 3362 条规则，第一名 <b>'+pct(D.top5[0].rate)+'</b>（同一条规则换成精确排序 78.44%，差的 0.25 点是并列名次的取舍），没有能打的"神规则"。</p>'+
  '<p>② 把开奖序列打乱 '+ (P?P.rep:0) +' 次重跑同一套搜索，纯噪音最高能刷到 <b>'+(P?pct(P.p95):'-')+'</b>（95 分位），实测落在里面 → <b>p = '+(P?P.p.toFixed(3):'-')+'</b>。</p>'+
  '<p>③ 同一组 9 肖搬到台彩 <b class="r">'+pct(D.cross.tw.rate)+'</b>、港彩 '+pct(D.cross.hk.rate)+'，而澳彩自己 80.35% → <b>规则不能跨盘照搬</b>。</p>'+
  '<p>④ 换成各盘各算：台彩冷 30 九肖 <b>'+pct(D.cross3.tw.test_rate)+'</b>（后半段 173 期），跨过保本线。</p>';
 var lk=document.getElementById('leak');
 lk.innerHTML='<b>第一次跑出来的第一名是 85.05%</b>——快得不像真的。查了 20 分钟，发现「转移计数」这一列把当期的转移也累加进去了：选"最低计数"的时候，正确答案刚好多拿了 1，等于半个答案摆在桌上。';
 var t5=document.getElementById('t5');
 D.top5.forEach(function(x){
  var tr=document.createElement('tr');
  tr.innerHTML='<td>'+x.lab+'</td><td>'+pct(x.rate)+'</td><td>'+x.nc.toFixed(2)+'</td><td class="r">'+(x.ret*100).toFixed(2)+'%</td><td>'+x.mx+'</td>';
  t5.appendChild(tr)});
 if(P){
  document.getElementById('permkv').innerHTML=
   '<div><b>'+pct(P.best)+'</b><span>实测第一名（3362 条里）</span></div>'+
   '<div><b>'+pct(P.med)+'</b><span>置换噪音中位数</span></div>'+
   '<div><b>'+pct(P.p95)+'</b><span>噪音 95 分位</span></div>'+
   '<div><b>'+pct(P.mx)+'</b><span>噪音 200 次最高</span></div>';
  var h=document.getElementById('hist'), mx=Math.max.apply(null,P.bins.map(function(b){return b[2]}));
  P.bins.forEach(function(b){
   if(!b[2])return;
   h.innerHTML+='<div class="brow"><i>'+b[0].toFixed(1)+'%</i><u style="width:'+(b[2]/mx*100)+'%"></u><b>'+b[2]+'</b></div>';
  });
  document.getElementById('permp').innerHTML='<div class="sub">条形＝200 次置换里，每轮「最高规则命中率」落在这个区间的次数。实测 '+pct(P.best)+' 只站在噪音分布的第 '+((1-P.p)*100).toFixed(1)+' 百分位（p = '+P.p.toFixed(3)+'）——也就是说，随便打乱一遍再搜一遍，有 '+Math.round((1-P.p)*100)+'% 的概率也能刷到同样甚至更高。</div>';
 }
 var cx=document.getElementById('cx');
 var rows=[['澳彩 2026','澳彩自己的规则',D.cross.mo.n,D.cross.mo.rate,0.7955],
           ['台彩 2026','澳彩规则搬过去',D.cross.tw.n,D.cross.tw.rate,0.7489],
           ['港彩 2026','澳彩规则搬过去',D.cross.hk.n,D.cross.hk.rate,0.7510]];
 rows.forEach(function(r){
  var tr=document.createElement('tr');
  tr.innerHTML='<td>'+r[0]+'<br><span class="sub">'+r[1]+'</span></td><td>'+r[2]+'</td><td class="'+(r[3]>=r[4]?'g':'r')+'">'+pct(r[3])+'</td><td>'+pct(r[4])+'</td>';
  cx.appendChild(tr)});
 var own=document.getElementById('own');
 [['台彩',D.cross3.tw],['澳彩 2026',D.cross3.mo2026],['港彩',D.cross3.hk]].forEach(function(k){
  var v=k[1],tr=document.createElement('tr');
  tr.innerHTML='<td>'+k[0]+'</td><td>w='+v.best_w+'</td><td class="'+(v.best_rate>=0.798?'g':'r')+'">'+pct(v.best_rate)+'</td><td>'+pct(v.test_rate)+'<br><span class="sub">'+v.test_n+' 期</span></td>';
  own.appendChild(tr)});
 document.getElementById('next').innerHTML=
  '<p><b>1. 澳彩照旧</b>：冷 50 + 概率名次和，9 肖 36 码，连错 2 期停一期（最长连错锁 2）。</p>'+
  '<p><b>2. 台彩单独开一条线</b>：冷 30 九肖，实测 81.0%（前半）/81.5%（后半），保本 79.9%，是现在唯一正期望的一段；样本只有 306 期，先用小注验证。</p>'+
  '<p><b>3. 别再把澳彩规则搬去别的盘</b>：71.1% 已经说明跨盘无效。想要通用模型，得先把三盘的期数并成一张表重训（现在港彩只有 131 期、台彩 346 期，还太少），或者从港彩官网补 2000 期以上。</p>'+
  '<p><b>4. 继续做的事</b>：把「打乱重跑」当成出厂检验——任何新规则先过这一关，过不了就不上线。</p>';
})();
</script></body></html>'''
open('机器级自证.html','w').write(HTML)
print('written',len(HTML))
