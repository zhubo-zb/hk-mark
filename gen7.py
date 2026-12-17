import json
D=json.load(open('gen6_data.json'))
js=json.dumps(D,ensure_ascii=False,separators=(',',':'))

HEAD = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>全量九格 · 期号连续统计</title>
<link rel="stylesheet" href="https://miaoda.feishu.cn/fonts/css2?family=Noto+Sans+SC:wght@400;500;700&display=swap">
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0e14;color:#c9d1d9;font-family:"Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif;padding:14px 12px 40px;font-size:14px;line-height:1.5}
.wrap{max-width:780px;margin:0 auto}
h1{font-size:19px;font-weight:700;color:#e6edf3;margin-bottom:4px}
.sub{font-size:12px;color:#7d8590;margin-bottom:14px}
.kpi{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin-bottom:16px}
.k{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:10px 12px}
.k b{display:block;font-size:22px;font-weight:700;color:#58a6ff;line-height:1.2}
.k b.g{color:#3fb950}
.k b.r{color:#f85149}
.k b.y{color:#d29922}
.k span{font-size:11px;color:#8b949e;display:block;margin-top:2px}
h2{font-size:14px;color:#e6edf3;margin:20px 0 8px;padding-left:8px;border-left:3px solid #1f6feb}
table{width:100%;border-collapse:collapse;font-size:12px;background:#161b22;border-radius:10px;overflow:hidden}
th,td{padding:7px 8px;text-align:center;border-bottom:1px solid #21262d;color:#c9d1d9}
th{background:#1c2128;color:#8b949e;font-weight:500;font-size:11px}
th:first-child,td:first-child{text-align:left}
td.pos{color:#3fb950;font-weight:700}
td.neg{color:#f85149;font-weight:700}
td.hi{color:#58a6ff;font-weight:700}
td.zero{color:#3fb950;font-weight:700}
td.mk{color:#d29922;font-weight:700}
tr.cur td{background:#1c2530}
.pg{background:#10151c;border:1px solid #21262d;border-radius:12px;padding:10px;margin-bottom:12px}
.pgh{display:flex;justify-content:space-between;align-items:center;font-size:11px;color:#7d8590;margin-bottom:8px;padding:0 2px}
.pgh em{font-style:normal;color:#58a6ff;font-weight:700}
.row{background:#161b22;border:1px solid #21262d;border-left:3px solid #30363d;border-radius:8px;padding:8px 9px;margin-bottom:6px}
.row.hit{border-left-color:#f85149;background:#1d1416}
.row .top{display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:11px}
.row .top .dt{color:#8b949e}
.row .top .pd{color:#58a6ff;font-weight:700}
.row .top .gc{background:#21262d;color:#c9d1d9;padding:1px 6px;border-radius:4px}
.row .top .st{margin-left:auto;font-weight:700}
.row .top .st.w{color:#f85149}
.row .top .st.l{color:#6e7681}
.row .top .sp{color:#d29922;font-weight:700}
.codes{display:flex;flex-wrap:wrap;gap:4px;margin-top:6px}
.codes i{font-style:normal;background:#21262d;color:#8b949e;font-size:11px;padding:1px 5px;border-radius:4px;min-width:20px;text-align:center}
.codes i.z{background:#f85149;color:#fff;font-weight:700}
.nt{font-size:10px;color:#6e7681;margin-top:6px}
</style></head><body><div class="wrap">
<h1>全量九格 · 期号连续统计</h1>
<div class="sub">2020-03-07 至 2026-12-13 · 2462 期 · 九格全做、一期不落 · 最近一期在最上 · 每 10 期一面</div>
<div class="kpi" id="kpi"></div>
<h2>码数 → 月错（每月约 30 期）</h2><table id="tt"></table>
<h2>月度明细（82 个月）</h2><table id="mt"></table>
<h2>逐期明细（19 码档）</h2>
<div id="list"></div>
<div class="nt">净赚 = 47 × 命中 − 当期码数（注）。命中 = 该期特码在码单内。</div>
</div>
"""

TAIL = """
<script>
const D = __DATA__;
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!==undefined)e.textContent=x;return e}
var S=D.summ;
(function(){
  var box=document.getElementById('kpi');
  var items=[['总期数',S.n+' 期',''],['命中率',S.rate+'%',''],
             ['平均码',S.codes+' 码',''],['月错中位','18 期','y'],
             ['月错最差','25 期','r'],['覆盖月数',S.months+' 月','']];
  items.forEach(function(it){
    var d=el('div','k');
    var b=el('b',it[2],it[1]);
    d.appendChild(b); d.appendChild(el('span','',it[0]));
    box.appendChild(d);
  });
})();
(function(){
  var t=document.getElementById('tt');
  var hr=el('tr');
  ['档位','码数','命中率','月错中位','月错最差','净赚/期'].forEach(function(x){hr.appendChild(el('th','',x))});
  t.appendChild(hr);
  D.tiers.forEach(function(v,idx){
    var tr=el('tr',idx===5?'cur':'');
    tr.appendChild(el('td','',v.name));
    tr.appendChild(el('td','',v.codes));
    tr.appendChild(el('td','hi',v.rate+'%'));
    tr.appendChild(el('td',v.miss<=10?'pos':'mk',v.miss+' 期'));
    tr.appendChild(el('td','neg',v.missmax+' 期'));
    tr.appendChild(el('td',v.net>0?'pos':'neg',(v.net>0?'+':'')+v.net));
    t.appendChild(tr);
  });
})();
(function(){
  var t=document.getElementById('mt');
  var hr=el('tr');
  ['月份','期数','错期','正确','月净赚'].forEach(function(x){hr.appendChild(el('th','',x))});
  t.appendChild(hr);
  var ms=D.monthly.slice().reverse();
  ms.forEach(function(m,i){
    var tr=el('tr',i===0?'cur':'');
    tr.appendChild(el('td','',m.y));
    tr.appendChild(el('td','',m.n));
    tr.appendChild(el('td',m.miss===0?'zero':'',m.miss===0?'全中':m.miss));
    tr.appendChild(el('td','hi',m.n-m.miss));
    tr.appendChild(el('td',m.net>0?'pos':'neg',(m.net>0?'+':'')+m.net));
    t.appendChild(tr);
  });
})();
(function(){
  var list=document.getElementById('list'), R=D.recs;
  for(var i=0;i<R.length;i+=10){
    var seg=R.slice(i,i+10);
    var pg=el('div','pg'), hd=el('div','pgh');
    hd.appendChild(el('em','','面 '+(i/10+1)));
    hd.appendChild(el('span','',seg[0].d+'  →  '+seg[seg.length-1].d));
    pg.appendChild(hd);
    seg.forEach(function(r){
      var row=el('div','row'+(r.hit?' hit':''));
      var top=el('div','top');
      top.appendChild(el('span','dt',r.d));
      top.appendChild(el('span','pd',r.p+'期'));
      top.appendChild(el('span','gc',r.g));
      top.appendChild(el('span','st'+(r.hit?' w':' l'),r.hit?'中':'未中'));
      top.appendChild(el('span','sp','特 '+r.sp));
      row.appendChild(top);
      var cd=el('div','codes');
      r.c.forEach(function(x){ cd.appendChild(el('i',(x==r.sp?'z':''),(x<10?'0':'')+x)) });
      row.appendChild(cd);
      row.appendChild(el('div','nt','净赚 '+(r.npt>0?'+':'')+r.npt+' 注'));
      pg.appendChild(row);
    });
    list.appendChild(pg);
  }
})();
</script></body></html>
"""

html = HEAD + TAIL.replace('__DATA__', js)
open('全量九格统计.html','w',encoding='utf-8').write(html)
print(len(html))
