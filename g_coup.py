# -*- coding: utf-8 -*-
import json
C=json.load(open('coupling.json')); B=json.load(open('coup_big.json'))
N9=json.load(open('final9.json'))['next9']
D=dict(mo_d=C['mo_hist.json'],hk_d=C['hk_hist.json'],mo=B['mo'],hk=B['hk'],next=N9)
DATA=json.dumps(D,ensure_ascii=False)

H='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>号码与期号的耦合</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0f14;color:#e6edf3;font:14px/1.6 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:14px 10px 44px}
.wrap{max-width:760px;margin:0 auto}
h1{font-size:18px;line-height:1.4}
.sub{color:#8b98a5;font-size:12px;margin-top:6px}
h2{font-size:15px;margin:26px 0 8px;padding-left:8px;border-left:3px solid #f0b429}
.lead{background:linear-gradient(135deg,#16202b,#0d151d);border:1px solid #23384c;border-radius:12px;padding:14px;margin-top:12px}
.lead p{margin:8px 0;font-size:13.5px}
.card{background:#0f1a25;border:1px solid #1c2c3a;border-radius:12px;padding:12px;margin-top:10px}
table{width:100%;border-collapse:collapse;font-size:12px;margin-top:8px}
th,td{padding:6px 4px;border-bottom:1px solid #1a2633;text-align:right}
th:first-child,td:first-child{text-align:left}
th{color:#7d8b99;font-size:11px;font-weight:500}
.g{color:#5ce1a4}.r{color:#ff6b6b}.y{color:#f0b429}.dim{color:#7d8b99}
.hm{display:grid;gap:1px;margin-top:8px}
.cell{height:11px;border-radius:1px}
.axis{display:flex;justify-content:space-between;font-size:9px;color:#5d6b78;margin-top:3px}
.legend{display:flex;gap:14px;font-size:11px;color:#7d8b99;margin-top:8px;flex-wrap:wrap}
.legend i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:4px}
.code{display:flex;flex-wrap:wrap;gap:4px;margin-top:8px}
.code i{width:23px;height:20px;line-height:20px;text-align:center;font-style:normal;font-size:11px;background:#16232f;border-radius:4px;color:#9fb0bf}
.zod{display:flex;gap:6px;flex-wrap:wrap;margin-top:7px}
.zod b{background:#1b2a38;color:#f0b429;border-radius:6px;padding:2px 9px;font-size:13px}
.bars{display:flex;align-items:flex-end;gap:1px;height:64px;margin-top:8px}
.bar{flex:1;background:#33506b;border-radius:1px 1px 0 0}
</style></head><body><div class="wrap">
<h1>号码与期号的耦合：2461 期 × 49 码全表摊开</h1>
<div class="sub">期号末位 × 特码 联合表 · 差模 49 分布 · 六项检验 + 置换校正</div>
<div class="lead" id="lead"></div>

<h2>一、联合表：期号末位 × 特码（490 格全摊开）</h2>
<div class="card"><div class="sub">澳彩 2461 期：空格 <span id="e1"></span>/490</div><div id="hm_mo"></div>
<div class="axis"><span>号码 1</span><span>号码 49</span></div></div>
<div class="card"><div class="sub">港彩 814 期：空格 <span id="e2"></span>/490</div><div id="hm_hk"></div>
<div class="axis"><span>号码 1</span><span>号码 49</span></div></div>
<div class="legend"><span><i style="background:#f0b429"></i>出现多</span><span><i style="background:#243040"></i>出现少</span><span><i style="background:#ff6b6b"></i>红框 = 一次都没出（空档）</span></div>
<div class="sub">每行是期号末位 0~9，每列是特码 1~49。澳彩 490 格里只有 2 格是空的（平均每格出现 5 次）；港彩 814 期摊 490 格，平均每格 1.7 次，空 107 格——<b>这不是规律，这是样本不够分</b>。</div>

<h2>二、特码与期号后三位的差（模 49，共 49 个桶）</h2>
<div class="card"><div class="sub">澳彩：每桶期望 50 次</div><div class="bars" id="b_mo"></div></div>
<div class="card"><div class="sub">港彩：每桶期望 17 次</div><div class="bars" id="b_hk"></div></div>
<div class="sub">如果号码真能从期号"算出来"（比如固定加减一个常数），这根柱子里会有一根特别高。实际是平的。</div>

<h2>三、六项检验，全部做了置换校正</h2>
<table><thead><tr><th>检验</th><th>澳彩 p</th><th>港彩 p</th><th>结论</th></tr></thead><tbody id="t1"></tbody></table>
<div class="sub" id="adjtxt"></div>

<h2>四、结论</h2>
<div class="card" id="end"></div>

<h2>五、澳彩 347 期（今晚 21:32）</h2>
<div class="card" id="c1"></div>
</div>
<script>
var D=''' + DATA + ''';
function heat(id,d,emax){
 var big=d.big,el=document.getElementById(id);
 el.className='hm'; el.style.gridTemplateColumns='16px repeat(49,1fr)';
 var html='';
 for(var r=0;r<10;r++){
  html+='<div style="font-size:9px;color:#7d8b99;line-height:11px">'+r+'</div>';
  for(var c=0;c<49;c++){
   var v=big[r][c]/(emax||5.0);
   var bg=(big[r][c]===0)?'#243040':'rgba(240,180,41,'+(0.10+0.80*Math.min(1,v))+')';
   var style='background:'+bg+(big[r][c]===0?';box-shadow:inset 0 0 0 1px #ff6b6b':'');
   html+='<div class="cell" style="'+style+'"></div>';
  }
 }
 el.innerHTML=html;
}
function bars(id,d){
 var diff=d.diff,mx=Math.max.apply(null,diff),el=document.getElementById(id),html='';
 for(var i=0;i<diff.length;i++){
  var h=diff[i]/mx*100;
  html+='<div class="bar" style="height:'+Math.max(3,h)+'%;opacity:'+(0.45+0.55*diff[i]/mx)+'"></div>';
 }
 el.innerHTML=html;
}
(function(){
 var mo=D.mo,hk=D.hk,md=D.mo_d,hd=D.hk_d;
 document.getElementById('lead').innerHTML=
  '<p>① 期号末位 × 特码 10×49 大表：澳彩 488/490 格有料，只有 2 格空；港彩空 107 格，但那是 814 期摊 490 格的结果，不是"某期号不出某号"。</p>'+
  '<p>② 特码 − 期号（模 49）：49 个桶全平，澳彩 p=<b class="g">0.839</b>、港彩 p=<b class="g">0.301</b>。</p>'+
  '<p>③ 六项检验里最好的一项是期号 %5 × 特码 %5（澳彩 p=0.108）；置换校正后 <b class="r">0.482 / 0.203</b>，两边都不成立。</p>'+
  '<p>④ 期号尾 == 特码尾 的一致率：澳彩 8.90%、港彩 10.93%，随机是 10%。</p>';
 document.getElementById('e1').textContent=mo.empty;
 document.getElementById('e2').textContent=hk.empty;
 heat('hm_mo',mo,12); heat('hm_hk',hk,7);
 bars('b_mo',mo); bars('b_hk',hk);
 var names={diff49:'特码−期号（模 49，49 桶）',sum49:'特码+期号（模 49，49 桶）',
   tail10:'期号尾 × 特码尾（10×10）',m7:'期号%7 × 特码%7（49 格）',
   m5:'期号%5 × 特码%5（25 格）',big:'49 码 × 10 尾大表（490 格）'};
 var t1=document.getElementById('t1');
 Object.keys(names).forEach(function(k){
  var a=md.p[k],b=hd.p[k];
  var tr=document.createElement('tr');
  tr.innerHTML='<td style="font-size:11.5px">'+names[k]+'</td><td class="'+(a<0.05?'g':'dim')+'">'+a.toFixed(3)+'</td><td class="'+(b<0.05?'g':'dim')+'">'+b.toFixed(3)+'</td><td class="'+(Math.min(a,b)<0.05?'y':'r')+'">'+(Math.min(a,b)<0.05?'单看擦边':'不显著')+'</td>';
  t1.appendChild(tr)});
 document.getElementById('adjtxt').innerHTML='六项一起做，不是挑最小的那个说事。真实最小 p：澳彩 0.108、港彩 0.050；把号码序列打乱 400 次、每次也取六项里最小的 p，噪音中位 0.113 / 0.170 → 校正后 <b>0.482 / 0.203</b>。';
 document.getElementById('end').innerHTML=
  '<p><b>1. 期号与特码之间没有耦合。</b>差、和、模 5、模 7、尾对尾、490 格大表，六项全部落在随机区间。</p>'+
  '<p><b>2. "空档"是样本被摊薄的结果。</b>814 期分到 490 格里，每格 1.7 次，空 107 格是必然而不是规律；要判定一个格子"从来不出"，至少得每格 20 次以上，也就是 9800 期——现在没有，也没有第二个盘能给。</p>'+
  '<p><b>3. 这条线到这儿也关上了。</b>环、矩阵、期号耦合三种"图形派"思路，机器都把边界摸到了：数据里没有可被提取的结构。</p>'+
  '<p><b>4. 剩下的只有赔率差。</b>46 倍是这里的地板价，任何模型 75~78% 的命中率都过不了 79.6% 的保本线；只有找到 50 倍以上的盘口，数学才会翻正。</p>';
 var z=D.next.zs.map(function(x){return '<b>'+x+'</b>'}).join('');
 var c=D.next.codes.map(function(x){return '<i>'+(x<10?'0':'')+x+'</i>'}).join('');
 document.getElementById('c1').innerHTML='<div class="sub">冷50+概率名次和 / 连错 2 期停 1 期</div><div class="zod">'+z+'</div><div class="code">'+c+'</div><div class="sub" style="margin-top:8px">共 '+D.next.codes.length+' 码</div>';
})();
</script></body></html>'''
open('号码期号耦合.html','w').write(H)
print('ok', len(H))
