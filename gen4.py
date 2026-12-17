import json
from collections import defaultdict
recs=json.load(open('g2_rows.json'))
recs.sort(key=lambda x:(x['d'],int(x['p'])),reverse=True)
NEW={'0369/0369':(3,'0+4'),'0369/147':(3,'0+2+3+4'),'0369/258':(1,'0+4'),
     '147/0369':(1,'全头'),'147/147':(3,'0+4'),'258/0369':(1,'全头'),'258/258':(2,'0+2+4')}
for x in recs: x['hs']=NEW[x['g']][1]
n=len(recs);h=sum(x['hit'] for x in recs);t=sum(x['k'] for x in recs);net=sum(x['npt'] for x in recs)
yr=[];cur=0
for x in recs[::-1]:
    if x['hit']==0: cur+=1
    else:
        if cur: yr.append(cur); cur=0
if cur: yr.append(cur)
summ=dict(n=n,hit=h,rate=round(h*100.0/n,2),codes=round(t*1.0/n,2),net=round(net*1.0/n,2),ev=round(net*100.0/t,2),maxstreak=max(yr))
Y=defaultdict(lambda:[0,0,0,0]);G=defaultdict(lambda:[0,0,0,0])
for x in recs:
    a=Y[x['d'][:4]];a[0]+=1;a[1]+=x['hit'];a[2]+=x['k'];a[3]+=x['npt']
    b=G[x['g']];b[0]+=1;b[1]+=x['hit'];b[2]+=x['k'];b[3]+=x['npt']
yearly={y:dict(n=a[0],hit=a[1],rate=round(a[1]*100.0/a[0],2),codes=round(a[2]*1.0/a[0],2),net=round(a[3]*1.0/a[0],2)) for y,a in sorted(Y.items())}
grid={g:dict(n=a[0],hit=a[1],rate=round(a[1]*100.0/a[0],2),codes=round(a[2]*1.0/a[0],2),net=round(a[3]*1.0/a[0],2),L=NEW[g][0]+1,hs=NEW[g][1]) for g,a in sorted(G.items(),key=lambda z:-z[1][3]/z[1][0])}
D=dict(summ=summ,yearly=yearly,grid=grid,recs=recs)
js=json.dumps(D,ensure_ascii=False,separators=(',',':'))

HEAD='''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>分格选层+头数剪裁 · 逐期统计</title>
<link rel="stylesheet" href="https://miaoda.feishu.cn/fonts/css2?family=Noto+Sans+SC:wght@400;500;700&display=swap">
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0e14;color:#c9d1d9;font-family:"Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif;padding:14px 12px 40px;font-size:14px;line-height:1.5}
.wrap{max-width:760px;margin:0 auto}
h1{font-size:19px;font-weight:700;color:#e6edf3;margin-bottom:4px}
.sub{font-size:12px;color:#7d8590;margin-bottom:14px}
.kpi{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin-bottom:16px}
.k{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:10px 12px}
.k b{display:block;font-size:22px;font-weight:700;color:#58a6ff;line-height:1.2}
.k b.g{color:#3fb950}.k b.r{color:#f85149}
.k span{font-size:11px;color:#8b949e;display:block;margin-top:2px}
h2{font-size:14px;color:#e6edf3;margin:18px 0 8px;padding-left:8px;border-left:3px solid #1f6feb}
table{width:100%;border-collapse:collapse;font-size:12px;background:#161b22;border-radius:10px;overflow:hidden}
th,td{padding:7px 8px;text-align:center;border-bottom:1px solid #21262d;color:#c9d1d9}
th{background:#1c2128;color:#8b949e;font-weight:500;font-size:11px}
th:first-child,td:first-child{text-align:left}
td.pos{color:#3fb950;font-weight:700}
td.neg{color:#f85149;font-weight:700}
td.hi{color:#58a6ff;font-weight:700}
.pg{background:#10151c;border:1px solid #21262d;border-radius:12px;padding:10px;margin-bottom:12px}
.pgh{display:flex;justify-content:space-between;align-items:center;font-size:11px;color:#7d8590;margin-bottom:8px;padding:0 2px}
.pgh em{font-style:normal;color:#58a6ff;font-weight:700}
.row{background:#161b22;border:1px solid #21262d;border-left:3px solid #30363d;border-radius:8px;padding:8px 9px;margin-bottom:6px}
.row.hit{border-left-color:#f85149;background:#1d1416}
.row .top{display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:11px}
.row .top .dt{color:#8b949e}
.row .top .pd{color:#58a6ff;font-weight:700}
.row .top .gc{background:#21262d;color:#c9d1d9;padding:1px 6px;border-radius:4px}
.row .top .ly{color:#7d8590}
.row .top .st{margin-left:auto;font-weight:700}
.row .top .st.w{color:#f85149}
.row .top .st.l{color:#6e7681}
.row .top .sp{color:#d29922;font-weight:700}
.codes{display:flex;flex-wrap:wrap;gap:4px;margin-top:6px}
.codes i{font-style:normal;background:#21262d;color:#8b949e;font-size:11px;padding:1px 5px;border-radius:4px;min-width:20px;text-align:center}
.codes i.z{background:#f85149;color:#fff;font-weight:700}
.nt{font-size:10px;color:#6e7681;margin-top:6px}
</style></head><body><div class="wrap">
<h1>分格选层 + 头数剪裁 · 逐期统计</h1>
<div class="sub">7 格全做 · 每格先扩层、再按头数裁剪 · 最近一期在最上 · 每 10 期一面</div>
<div class="kpi" id="kpi"></div>
<h2>分年</h2><table id="yt"></table>
<h2>分格（层 + 头集）</h2><table id="gt"></table>
<h2>逐期明细</h2>
<div id="list"></div>
<div class="nt">命中 = 该期特码在当格当层码单内；净赚 = 47×命中 − 当期码数（注）。</div>
</div>
'''
TAIL='''
<script>
const D=__DATA__;
function el(t,c,x){const e=document.createElement(t);if(c)e.className=c;if(x!==undefined)e.textContent=x;return e}
const S=D.summ;
(function(){
  const box=document.getElementById('kpi');
  const items=[['命中率',S.rate+'%','g'],['总期数',S.n+' 期',''],['平均码',S.codes+' 码',''],['净赚/期','+'+S.net+' 注','g'],['EV',S.ev+'%',''],['最长连错',S.maxstreak+' 期','r']];
  items.forEach(function(it){const d=el('div','k');d.appendChild(el('b',it[2],it[1]));d.appendChild(el('span','',it[0]));box.appendChild(d)});
})();
(function(){
  const t=document.getElementById('yt');
  const hr=el('tr');['年份','期数','命中','命中率','均码','净赚/期'].forEach(function(x){hr.appendChild(el('th','',x))});t.appendChild(hr);
  Object.keys(D.yearly).sort().forEach(function(y){
    const v=D.yearly[y];const tr=el('tr');
    tr.appendChild(el('td','',y));tr.appendChild(el('td','',v.n));tr.appendChild(el('td','hi',v.hit));
    tr.appendChild(el('td','',v.rate+'%'));tr.appendChild(el('td','',v.codes));
    tr.appendChild(el('td',v.net>0?'pos':'neg',(v.net>0?'+':'')+v.net));t.appendChild(tr);
  });
})();
(function(){
  const t=document.getElementById('gt');
  const hr=el('tr');['格','层','头集','码数','期数','命中','命中率','净赚/期'].forEach(function(x){hr.appendChild(el('th','',x))});t.appendChild(hr);
  Object.keys(D.grid).forEach(function(g){
    const v=D.grid[g];const tr=el('tr');
    tr.appendChild(el('td','',g));tr.appendChild(el('td','','L'+v.L));tr.appendChild(el('td','',v.hs));
    tr.appendChild(el('td','',v.codes));tr.appendChild(el('td','',v.n));tr.appendChild(el('td','hi',v.hit));
    tr.appendChild(el('td','',v.rate+'%'));tr.appendChild(el('td',v.net>0?'pos':'neg',(v.net>0?'+':'')+v.net));t.appendChild(tr);
  });
})();
(function(){
  const list=document.getElementById('list');const R=D.recs;
  for(let i=0;i<R.length;i+=10){
    const seg=R.slice(i,i+10);
    const pg=el('div','pg');const hd=el('div','pgh');
    hd.appendChild(el('em','','面 '+(i/10+1)));
    hd.appendChild(el('span','',seg[0].d+'  →  '+seg[seg.length-1].d));
    pg.appendChild(hd);
    seg.forEach(function(r){
      const row=el('div','row'+(r.hit?' hit':''));
      const top=el('div','top');
      top.appendChild(el('span','dt',r.d));top.appendChild(el('span','pd',r.p+'期'));
      top.appendChild(el('span','gc',r.g));
      top.appendChild(el('span','ly','L'+r.L+' · '+r.hs+'头 · '+r.k+'码'));
      top.appendChild(el('span','sp','特 '+r.sp));
      top.appendChild(el('span','st'+(r.hit?' w':' l'),r.hit?'中':'未中'));
      row.appendChild(top);
      const cd=el('div','codes');
      r.c.forEach(function(x){cd.appendChild(el('i',(x==r.sp?'z':''),(x<10?'0':'')+x))});
      row.appendChild(cd);
      row.appendChild(el('div','nt','净赚 '+(r.npt>0?'+':'')+r.npt+' 注'));
      pg.appendChild(row);
    });
    list.appendChild(pg);
  }
})();
</script></body></html>
'''
open('分格选层统计.html','w',encoding='utf-8').write(HEAD+TAIL.replace('__DATA__',js))
json.dump(D,open('fgrid2.json','w'),ensure_ascii=False,default=int)
print(json.dumps(summ,ensure_ascii=False))
