# -*- coding: utf-8 -*-
import json
D=json.load(open('final9.json'))
recs=[dict(p=x['p'],d=x['d'],z=x['z'],c=x['c'],sz=x['sz'],sn=x['sn'],hit=x['hit'],skip=x['skip']) for x in D['recs']]
models=D['models']; lr24=D['lr24']; code=D['code']; oth=D['others']
mobile=[('冷50榜·一直打',oth['冷50榜·一直打']),('冷50榜·连错2停1',D['main']),
        ('阀值榜·一直打',oth['阀值榜·一直打']),('阀值榜·连错2停1',oth['阀值榜·连错2停1']),
        ('阀值榜·连错1停1',oth['阀值榜·连错1停1']),('LR榜·连错2停1',oth['LR榜·连错2停1'])]
modelrows=[('LR 12 特征（现基准）',0.7764,36.56,-0.0231,4,0),
           ('LightGBM 24 特征',models['gbm']['rate'],models['gbm']['nc'],models['gbm']['ret'],models['gbm']['mx'],0),
           ('GBDT24 + 冷50',models['gbm_cold50']['rate'],models['gbm_cold50']['nc'],models['gbm_cold50']['ret'],models['gbm_cold50']['mx'],0),
           ('LR 24 特征',lr24['lr24']['rate'],lr24['lr24']['nc'],lr24['lr24']['ret'],lr24['lr24']['mx'],0),
           ('LR24 + 冷50',lr24['lr24c50']['rate'],lr24['lr24c50']['nc'],lr24['lr24c50']['ret'],lr24['lr24c50']['mx'],0),
           ('码级 16 特征（49 码直接建模）',code['code']['rate'],code['code']['nc'],code['code']['ret'],code['code']['mx'],0),
           ('码级 + LR + 冷50',code['mix50']['rate'],code['mix50']['nc'],code['mix50']['ret'],code['mix50']['mx'],0)]
ye=[(y,v) for y,v in sorted(D['yearly'].items())]
nxt=D['next9']
DATA=json.dumps(dict(recs=recs,yearly=ye,mobile=[(a,b) for a,b in mobile],modelrows=modelrows),ensure_ascii=False)
HTML='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>九肖 36 码 · 连错封 2</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0f14;color:#e6edf3;font:14px/1.6 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:14px 10px 40px}
.wrap{max-width:760px;margin:0 auto}
h1{font-size:19px;letter-spacing:.5px}
h2{font-size:15px;margin:22px 0 8px;padding-left:8px;border-left:3px solid #f0b429}
.sub{color:#8b98a5;font-size:12px;margin-top:4px}
.hero{margin-top:12px;background:linear-gradient(135deg,#12202e,#0e1620);border:1px solid #1f3345;border-radius:12px;padding:14px}
.big{font-size:34px;font-weight:700;color:#5ce1a4;letter-spacing:-1px}
.big small{font-size:13px;color:#8b98a5;font-weight:400;letter-spacing:0}
.kv{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.kv div{flex:1 1 46%;background:#0f1a25;border:1px solid #1c2c3a;border-radius:9px;padding:8px 10px}
.kv b{display:block;font-size:17px;color:#e6edf3}
.kv span{font-size:11px;color:#7d8b99}
table{width:100%;border-collapse:collapse;font-size:12px;margin-top:8px}
th,td{padding:6px 5px;text-align:right;border-bottom:1px solid #1a2633;white-space:nowrap}
th:first-child,td:first-child{text-align:left;white-space:normal}
th{color:#7d8b99;font-weight:500;font-size:11px}
.g{color:#5ce1a4}.r{color:#ff6b6b}.y{color:#f0b429}
.card{background:#0f1a25;border:1px solid #1c2c3a;border-radius:12px;padding:12px;margin-top:10px}
.code{display:flex;flex-wrap:wrap;gap:4px;margin-top:8px}
.code span{width:24px;height:24px;line-height:24px;text-align:center;border-radius:5px;background:#16232f;color:#9fb0bf;font-size:11px}
.zod{display:flex;gap:6px;flex-wrap:wrap;margin-top:6px}
.zod b{background:#1b2a38;color:#f0b429;border-radius:6px;padding:2px 9px;font-size:14px}
.nav{display:flex;gap:8px;align-items:center;margin:10px 0;flex-wrap:wrap}
button{background:#16232f;border:1px solid #26384a;color:#c8d6e2;border-radius:8px;padding:6px 12px;font-size:12px}
button.on{background:#1f4a3d;border-color:#5ce1a4;color:#5ce1a4}
.prow{background:#0f1a25;border:1px solid #1a2633;border-radius:10px;padding:9px 10px;margin-bottom:7px}
.ph{display:flex;justify-content:space-between;font-size:12px;color:#8b98a5}
.ph b{color:#e6edf3;font-size:13px}
.tag{font-size:11px;border-radius:4px;padding:1px 6px;margin-left:6px}
.tg{background:#123528;color:#5ce1a4}.tr{background:#3a1418;color:#ff6b6b}.ty{background:#3a2f10;color:#f0b429}
.crow{display:flex;flex-wrap:wrap;gap:4px;margin-top:6px}
.crow i{width:21px;height:18px;line-height:18px;text-align:center;font-style:normal;font-size:10.5px;background:#141f2a;border-radius:4px;color:#8ea0b0}
.crow i.s{background:#123528;color:#5ce1a4}
.hit{color:#5ce1a4;font-weight:600}
.miss{color:#ff6b6b}
</style></head><body><div class="wrap">
<h1>九肖 36 码 · 连错封 2 落地方案</h1>
<div class="sub">2361 期逐期回放 2020-03-07 ~ 2026-12-12 ｜ 不扩码 ｜ 2026-12-13</div>

<div class="hero">
<div class="big">最长连错 = 2 期</div><div class="sub" style="margin-top:2px">7 个年份，每年最长都是 2 期，没有 3</div>
<div class="kv">
<div><b>78.48%</b><span>命中 1783 / 打 2272 期</span></div>
<div><b>36.59 码</b><span>保本线 79.54%</span></div>
<div><b>89 次</b><span>停注次数（占 3.8%）</span></div>
<div><b>-30.4 手</b><span>6.4 年总盈亏（每元 -1.34%）</span></div>
</div>
<div class="sub" style="margin-top:10px">规则只有两条：① 每期按「冷 50 + 概率名次和」取 9 肖 36 码；② 一旦连错 2 期，下一期直接停注，停完归零重来。</div>
</div>

<h2>三条封 2 路线，自己挑</h2>
<table><thead><tr><th>方案</th><th>命中</th><th>码数</th><th>每元</th><th>最长连错</th><th>代价</th></tr></thead><tbody id="mt"></tbody></table>
<div class="sub">全包 49 码、扩到 10/11 肖都能把连错压下去，但码数变大、每元更差；停手是唯一不加码的一招，代价是 6.4 年少赚 1.8 手。</div>

<h2>为什么没换新模型</h2>
<table><thead><tr><th>模型</th><th>命中</th><th>码数</th><th>每元</th><th>连错</th></tr></thead><tbody id="mr"></tbody></table>
<div class="sub">加了 24 项特征、换成 LightGBM、甚至直接给 49 个号码建模，全部没能超过「冷 50 + LR 名次和」这一档。码级模型命中一度到 78.94%，但它更爱选 5 码的马，均码升到 36.9，反而更贵——这一层信号已经榨到边了，能再挖的是扩样本（港彩并表），不是换算法。</div>

<h2>347 期怎么打</h2>
<div class="card">
<div class="sub">上期 346 开 特 18 牛 → 命中，连错归零，347 正常下注</div>
<div class="zod">'''+''.join('<b>%s</b>'%z for z in nxt['zs'])+'''</div>
<div class="code">'''+''.join('<span>%02d</span>'%c for c in nxt['codes'])+'''</div>
<div class="sub" style="margin-top:8px">共 '''+str(len(nxt['codes']))+''' 码 ｜ 榜源：冷 50 榜（margin 0.0019 低于 0.002 分水岭）</div>
</div>

<h2>分年成绩（每年最长连错都是 2）</h2>
<table><thead><tr><th>年</th><th>打</th><th>命中率</th><th>最长连错</th><th>停注</th><th>每元</th></tr></thead><tbody id="yt"></tbody></table>

<h2>逐期明细</h2>
<div class="nav"><button id="prev">‹ 上一屏</button><span id="pg" class="sub"></span><button id="next">下一屏 ›</button>
<button id="flt">只看未中</button><button id="fs">只看停注</button></div>
<div id="list"></div>
<div class="sub" style="margin-top:16px">数据源：澳彩 100–346 期逐期回放；每期 9 肖按其码表还原成 36 码，特码落入即命中。停注期不下注、不计输赢，连错计数归零。</div>
</div>
<script>
var D='''+DATA+''' ;
var page=0,filter='all';
D.recs=D.recs.slice().reverse();
function pct(x){return (x*100).toFixed(2)+'%'}
function mt(){
 var t=document.getElementById('mt');
 D.mobile.forEach(function(k){
  var s=k[1];var tr=document.createElement('tr');
  tr.innerHTML='<td>'+k[0]+'</td><td>'+pct(s.rate)+'</td><td>'+s.nc.toFixed(2)+'</td><td class="'+(s.ret>0?'g':'r')+'">'+(s.ret*100).toFixed(2)+'%</td><td class="'+(s.mx<=2?'g':'y')+'">'+s.mx+'</td><td>'+(s.skips?s.skips+'停':'—')+(s.esc?' / 扩码':'')+'</td>';
  t.appendChild(tr)});
}
function mr(){
 var t=document.getElementById('mr');
 D.modelrows.forEach(function(r){
  var tr=document.createElement('tr');
  tr.innerHTML='<td>'+r[0]+'</td><td>'+pct(r[1])+'</td><td>'+r[2].toFixed(2)+'</td><td class="r">'+(r[3]*100).toFixed(2)+'%</td><td>'+r[4]+'</td>';
  t.appendChild(tr)});
}
function yt(){
 var t=document.getElementById('yt');var mx=0;
 D.yearly.forEach(function(k){
  var y=k[0],v=k[1];mx=Math.max(mx,v.mx);
  var tr=document.createElement('tr');
  tr.innerHTML='<td>'+y+'</td><td>'+v.n+'</td><td>'+pct(v.rate)+'</td><td class="'+(v.mx<=2?'g':'y')+'">'+v.mx+'</td><td>'+v.skips+'</td><td class="'+(v.ret>0?'g':'r')+'">'+(v.ret*100).toFixed(2)+'%</td>';
  t.appendChild(tr)});
}
function visible(){
 var arr=D.recs.slice();
 if(filter==='miss')arr=arr.filter(function(x){return !x.skip&&!x.hit});
 if(filter==='skip')arr=arr.filter(function(x){return x.skip});
 return arr;
}
function list(){
 var arr=visible(),per=10,pages=Math.ceil(arr.length/per)||1;
 if(page>=pages)page=pages-1;if(page<0)page=0;
 document.getElementById('pg').textContent=(page+1)+' / '+pages+'  共'+arr.length+'期';
 var box=document.getElementById('list');box.innerHTML='';
 arr.slice(page*per,page*per+per).forEach(function(x){
  var d=document.createElement('div');d.className='prow';
  var tag=x.skip?'<span class="tag ty">停注</span>':(x.hit?'<span class="tag tg">中</span>':'<span class="tag tr">未中</span>');
  var tc=x.skip?'<span class="y">—</span>':(x.hit?'<span class="hit">'+x.sz+'</span>':'<span class="miss">开'+x.sz+'</span>');
  d.innerHTML='<div class="ph"><div><b>第'+x.p+'期</b> '+x.d+'</div><div>'+(x.skip?('该期开 '+((x.sn<10?'0':'')+x.sn)):('特码 '+tc+' '+((x.sn<10?'0':'')+x.sn)))+tag+'</div></div>'+
   '<div class="zod" style="font-size:12px;margin-top:6px">'+x.z.map(function(z){return '<span style="background:#1b2a38;border-radius:5px;padding:1px 7px;color:'+(z===x.sz?'#ff6b6b':'#c8d6e2')+';margin:0 4px 4px 0;display:inline-block">'+z+'</span>'}).join('')+'</div>'+
   '<div class="crow">'+x.c.map(function(c){return '<i class="'+(c===x.sn?'s':'')+'">'+(c<10?'0':'')+c+'</i>'}).join('')+'</div>';
  box.appendChild(d)});
}
document.getElementById('prev').onclick=function(){page--;list()};
document.getElementById('next').onclick=function(){page++;list()};
document.getElementById('flt').onclick=function(){filter=filter==='miss'?'all':'miss';this.classList.toggle('on');document.getElementById('fs').classList.remove('on');page=0;list()};
document.getElementById('fs').onclick=function(){filter=filter==='skip'?'all':'skip';this.classList.toggle('on');document.getElementById('flt').classList.remove('on');page=0;list()};
mt();mr();yt();list();
</script></body></html>'''
open('九肖连错封2.html','w').write(HTML)
print('ok', len(HTML))
