import json
D=json.load(open('opt3_data.json'))
first=D['first']
recs=D['recs']
def nsz(h): return 9 if h==0 else 10
# 每港头 首期 命中率矩阵
mat={}
for h in range(5):
    sub=[r for r in first if r['hh']==h]
    mat[h]={str(k):sum(1 for r in sub if r['ah']==k)*100.0/len(sub) for k in range(5)}
    mat[h]['n']=len(sub)
# 原/优化 逐行
MAPO={1:[0,4],2:[0,1],3:[1,2],4:[2,3],0:[3,4]}
MAPN={1:[0],2:[0,2],3:[0,3],0:[],4:[]}
rowstat={}
for h in range(5):
    sub=[r for r in first if r['hh']==h]
    d={'n':len(sub)}
    for tag,mp in [('o',MAPO),('n',MAPN)]:
        S=mp[h]
        if not S: d[tag]=None; continue
        k=sum(nsz(x) for x in S)
        hit=sum(1 for r in sub if r['ah'] in S)
        d[tag]=dict(S=S,k=k,hr=hit*100.0/len(sub),ev=(47*hit-k*len(sub))*1.0/len(sub))
    rowstat[str(h)]=d
data=dict(first=first,recsBm=recs['B-'],recsB=recs['B'],recsO=recs['ORIG'],mat=mat,rowstat=rowstat)

html = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>港头映射优化统计</title>
<style>
:root{--bg:#0d1117;--card:#161b22;--line:#232b36;--tx:#c9d1d9;--dim:#8b949e;--up:#3fb950;--dn:#f85149;--hi:#e3b341;--ac:#58a6ff}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--tx);font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;font-size:14px;line-height:1.6}
.wrap{max-width:900px;margin:0 auto;padding:14px}
h1{font-size:19px;margin:6px 0 4px;color:#fff}
h2{font-size:15px;margin:22px 0 8px;color:var(--ac);border-left:3px solid var(--ac);padding-left:8px}
.note{color:var(--dim);font-size:12px;margin-bottom:10px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px;margin-bottom:12px}
.kpi{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
.k{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 12px}
.k .lb{color:var(--dim);font-size:12px}
.k .vl{font-size:20px;font-weight:700;margin-top:2px}
.up{color:var(--up)}.dn{color:var(--dn)}.hi{color:var(--hi)}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{padding:7px 6px;border-bottom:1px solid var(--line);text-align:center;color:var(--tx)}
th{color:var(--dim);font-weight:500;font-size:12px}
td.l,th.l{text-align:left}
.big{font-weight:700}
.cell{border-radius:4px;padding:4px 0;display:block}
.pager{display:flex;justify-content:space-between;align-items:center;margin-top:10px;gap:8px}
.pager button{background:#21262d;color:var(--tx);border:1px solid var(--line);border-radius:8px;padding:8px 14px;font-size:13px}
.pager button:disabled{opacity:.35}
.tag{display:inline-block;padding:1px 7px;border-radius:6px;font-size:11px;border:1px solid var(--line);color:var(--dim)}
.ok{background:rgba(63,185,80,.15);color:var(--up);border-color:rgba(63,185,80,.4)}
.no{background:rgba(248,81,73,.15);color:var(--dn);border-color:rgba(248,81,73,.4)}
.sm{font-size:12px;color:var(--dim)}
</style></head><body><div class="wrap">

<h1>港头映射 · 优化统计</h1>
<div class="note">判定基准：特码 47 倍 · 保本线 = 码数/47 · 只用港彩窗口首期 · 2020-03 至 2026-12</div>

<div class="kpi">
  <div class="k"><div class="lb">你原映射（往下两头）</div><div class="vl dn">−809 注</div><div class="sm">804 期 · 命中 39.55% · 月净 −10.5</div></div>
  <div class="k"><div class="lb">优化后映射</div><div class="vl up">+1438 注</div><div class="sm">460 期 · 命中 40.00% · 月净 +18.7</div></div>
</div>

<h2>一、你的映射为什么亏</h2>
<div class="note">首期 港头 × 澳头 实测矩阵（行=港彩头，列=澳彩首期头）。基准：澳0头 18.37%，澳1–4头各 20.41%</div>
<div class="card"><table id="mtx"><thead><tr><th class="l">港头＼澳首位</th><th>澳0头</th><th>澳1头</th><th>澳2头</th><th>澳3头</th><th>澳4头</th><th>样本</th></tr></thead><tbody></tbody></table></div>
<div class="card">
  <div class="sm">结论：<b class="hi">0 头这一列五个格子全部高于基准</b>（20.9 / 32.0 / 22.1 / 23.7 / 25.0），而你的映射里第二个头（h−2）几乎全在基准以下：4头19.6 / 1头15.7 / 1头14.1 / 2头16.3。拖累的是第二个头，不是头位映射本身。</div>
</div>

<h2>二、逐格对照：原映射 vs 优化</h2>
<div class="card"><table id="cmp"><thead><tr><th class="l">港彩头</th><th>原：买两头</th><th>原 命中</th><th>原 每期</th><th>优化：买</th><th>优化 命中</th><th>优化 每期</th></tr></thead><tbody></tbody></table></div>

<h2>三、五档对比（月错 / 月净）</h2>
<div class="card"><table id="lv"><thead><tr><th class="l">方案</th><th>出手</th><th>命中</th><th>均码</th><th>月出手</th><th>月中</th><th>月错</th><th>月净</th></tr></thead><tbody></tbody></table></div>

<h2>四、B− 逐年</h2>
<div class="card"><table id="yr"><thead><tr><th>年</th><th>出手</th><th>中</th><th>命中</th><th>净</th><th>每期</th></tr></thead><tbody></tbody></table></div>

<h2>五、B− 逐期明细（最近在上，10 期一面）</h2>
<div class="card"><table id="dt"><thead><tr><th>日期</th><th>期</th><th>港特</th><th>港头</th><th>码数</th><th>澳特</th><th>结果</th></tr></thead><tbody></tbody>
</tbody></table><div class="pager"><button id="pv">上一面</button><span class="sm" id="pg"></span><button id="nx">下一面</button></div></div>

</div>
<script>
var D=__DATA__;
var mat=D.mat,rst=D.rowstat;
(function(){
  var tb=document.querySelector('#mtx tbody');
  for(var h=0;h<5;h++){
    var tr='<tr><td class="l">港'+h+'头</td>';
    for(var k=0;k<5;k++){
      var v=mat[h][''+k];
      var base=(k===0)?18.37:20.41;
      var cls=v>base?'up':(v<base?'dn':'');
      tr+='<td><span class="'+cls+'">'+v.toFixed(1)+'%</span></td>';
    }
    tr+='<td class="sm">'+mat[h].n+'</td></tr>';
    tb.innerHTML+=tr;
  }
})();
(function(){
  var tb=document.querySelector('#cmp tbody');
  for(var h=0;h<5;h++){
    var r=rst[''+h];var o=r.o,n=r.n;
    var os=o?o.S.map(function(x){return x+'头';}).join('+'):'—';
    var ns=n?(n.S.map(function(x){return x+'头';}).join('+')+'（'+n.k+'码）'):'不出手';
    var tr='<tr><td class="l">港'+h+'头</td><td>'+os+'</td>';
    tr+='<td>'+(o?((o.hr.toFixed(1)+'%')):'—')+'</td>';
    tr+='<td>'+(o?'<span class="'+(o.ev>0?'up':'dn')+'">'+(o.ev>0?'+':'')+o.ev.toFixed(2)+'</span>':'—')+'</td>';
    tr+='<td>'+ns+'</td>';
    tr+='<td>'+(n?n.hr.toFixed(1)+'%':'—')+'</td>';
    tr+='<td>'+(n?'<span class="'+(n.ev>0?'up':'dn')+'">'+(n.ev>0?'+':'')+n.ev.toFixed(2)+'</span>':'—')+'</td></tr>';
    tb.innerHTML+=tr;
  }
})();
(function(){
  var L=[['你原映射（往下两头）',804,39.55,19.6,-809,-10.5,6.31],
         ['B 优化映射（含港4头→0头）',632,35.92,13.9,1911,24.8,5.26],
         ['B− 优化映射（港4头不出手）',460,40.0,15.7,1438,18.7,3.58],
         ['C 全部首期一律买 0头9码',804,24.63,9.0,2070,26.9,7.87],
         ['A 只做港1头→0头9码',153,32.03,9.0,926,14.0,1.58]];
  var tb=document.querySelector('#lv tbody');
  for(var i=0;i<L.length;i++){
    var x=L[i];var nm=77,n=x[1];
    var tr='<tr><td class="l">'+x[0]+'</td><td>'+n+'</td><td>'+x[2].toFixed(2)+'%</td><td>'+x[3].toFixed(1)+'</td>';
    tr+='<td>'+(n/nm).toFixed(2)+'</td><td>'+(x[2]*n/100/nm).toFixed(2)+'</td><td>'+(n*(1-x[2]/100)/nm).toFixed(2)+'</td>';
    tr+='<td><span class="'+(x[4]>0?'up':'dn')+'">'+(x[4]>0?'+':'')+x[4]+'</span></td></tr>';
    tb.innerHTML+=tr;
  }
})();
(function(){
  var R=D.recsBm,by={};
  R.forEach(function(r){var y=r.d.slice(0,4);by[y]=by[y]||[0,0,0];by[y][0]++;by[y][1]+=r.hit;by[y][2]+=47*r.hit-r.k;});
  var tb=document.querySelector('#yr tbody');
  Object.keys(by).sort().forEach(function(y){
    var x=by[y];
    var tr='<tr><td>'+y+'</td><td>'+x[0]+'</td><td>'+x[1]+'</td><td>'+(x[1]*100/x[0]).toFixed(2)+'%</td>';
    tr+='<td class="'+(x[2]>0?'up':'dn')+'">'+(x[2]>0?'+':'')+x[2]+'</td><td class="'+(x[2]>0?'up':'dn')+'">'+(x[2]/x[0]>0?'+':'')+(x[2]/x[0]).toFixed(2)+'</td></tr>';
    tb.innerHTML+=tr;
  });
})();
(function(){
  var R=D.recsBm.slice().sort(function(a,b){return a.d<b.d?1:-1;});
  var per=10,pg=0;
  function draw(){
    var tb=document.querySelector('#dt tbody');
    tb.innerHTML='';
    var s=pg*per,e=Math.min(s+per,R.length);
    for(var i=s;i<e;i++){
      var r=R[i];
      var tr='<tr><td class="sm">'+r.d+'</td><td>'+r.p+'</td><td>'+r.hk+'</td><td>'+r.hh+'头</td><td>'+r.k+'</td><td>'+r.a+'</td><td>';
      tr+=r.hit?'<span class="tag ok">中</span>':'<span class="tag no">未中</span>';
      tr+='</td></tr>';tb.innerHTML+=tr;
    }
    document.getElementById('pg').textContent=(pg+1)+' / '+Math.ceil(R.length/per)+'　共'+R.length+'期';
    document.getElementById('pv').disabled=(pg===0);
    document.getElementById('nx').disabled=(e>=R.length);
  }
  document.getElementById('pv').onclick=function(){if(pg>0){pg--;draw();}};
  document.getElementById('nx').onclick=function(){if((pg+1)*per<R.length){pg++;draw();}};
  draw();
})();
</script></body></html>"""

html = html.replace('__DATA__', json.dumps(data, ensure_ascii=False, default=int))
open('港头映射优化统计.html','w').write(html)
print('bytes', len(html))
