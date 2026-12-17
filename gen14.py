import json
from collections import defaultdict
rows=json.load(open('full_rows.json'))
def hd(n): return 0 if n<10 else n//10
win=defaultdict(list)
for i in range(len(rows)): win[rows[i]['hkd']].append(i)
recs=[];ms=defaultdict(lambda:[0,0,0]);yr=defaultdict(lambda:[0,0,0])
pos_stat=[[0,0] for _ in range(4)]
for d,idxs in win.items():
    if hd(rows[idxs[0]]['hksp'])!=4: continue
    for pos,i in enumerate(idxs):
        code=sorted(x for x in range(1,50) if hd(x) in (0,4))
        hit=1 if rows[i]['sp'] in code else 0
        recs.append(dict(d=rows[i]['d'],p=str(rows[i]['p']),pos=pos+1,sp=rows[i]['sp'],hit=hit,npt=47*hit-19,
                         hk=d,hksp=rows[idxs[0]]['hksp'],c=code))
        if pos<4: pos_stat[pos][0]+=1; pos_stat[pos][1]+=hit
        m=ms[rows[i]['d'][:7]];m[0]+=1;m[1]+=hit
        y=yr[rows[i]['d'][:4]];y[0]+=1;y[1]+=hit;y[2]+=47*hit-19
recs.sort(key=lambda x:(x['d'],int(x['p'])),reverse=True)
N=len(recs);H=sum(x['hit'] for x in recs)
S=dict(n=N,rate=round(H*100.0/N,2),codes=19,per_month=round(N/82.0,2),hit_month=round(H/82.0,2),
 miss_month=round((N-H)/82.0,2),net_month=round((47*H-19*N)/82.0,0),net=round((47*H-19*N)*1.0/N,2))
ps=[dict(pos=p+1,n=v[0],hit=v[1],rate=round(v[1]*100.0/v[0],2),ev=round((47*v[1]-19*v[0])/(19*v[0])*100,1)) for p,v in enumerate(pos_stat) if v[0]>=30]
yl=[dict(y=y,v=v[0],hit=v[1],miss=v[0]-v[1],rate=round(v[1]*100.0/v[0],1),net=v[2]) for y,v in sorted(yr.items())]
ml=[dict(y=k,v=a[0],hit=a[1],miss=a[0]-a[1],net=47*a[1]-19*a[0]) for k,a in sorted(ms.items()) if a[0]>=1]
cur=[d for d in win if hd(rows[win[d][0]]['hksp'])==4]
print(json.dumps(S,ensure_ascii=False)); print(json.dumps(ps,ensure_ascii=False))
D=dict(summ=S,pos=ps,years=yl,monthly=ml,recs=recs)
js=json.dumps(D,ensure_ascii=False,separators=(',',':'))
HEAD="""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>窗口档 · 港4头全窗</title>
<link rel="stylesheet" href="https://miaoda.feishu.cn/fonts/css2?family=Noto+Sans+SC:wght@400;500;700&display=swap">
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0e14;color:#c9d1d9;font-family:"Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif;padding:14px 12px 40px;font-size:14px;line-height:1.5}
.wrap{max-width:780px;margin:0 auto}
h1{font-size:19px;font-weight:700;color:#e6edf3;margin-bottom:4px}
.sub{font-size:12px;color:#7d8590;margin-bottom:14px}
.kpi{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin-bottom:14px}
.k{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:10px 12px}
.k b{display:block;font-size:22px;font-weight:700;color:#58a6ff;line-height:1.2}
.k b.g{color:#3fb950}.k b.r{color:#f85149}
.k span{font-size:11px;color:#8b949e;display:block;margin-top:2px}
h2{font-size:14px;color:#e6edf3;margin:20px 0 8px;padding-left:8px;border-left:3px solid #1f6feb}
.note{background:#161b22;border:1px solid #21262d;border-left:3px solid #d29922;border-radius:8px;padding:9px 11px;font-size:11.5px;color:#9aa5b1;line-height:1.8;margin-bottom:6px}
.note b{color:#d29922}
table{width:100%;border-collapse:collapse;font-size:12px;background:#161b22;border-radius:10px;overflow:hidden}
th,td{padding:6px 7px;text-align:center;border-bottom:1px solid #21262d;color:#c9d1d9}
th{background:#1c2128;color:#8b949e;font-weight:500;font-size:11px}
th:first-child,td:first-child{text-align:left}
td.pos{color:#3fb950;font-weight:700}td.neg{color:#f85149;font-weight:700}
td.zero{color:#3fb950;font-weight:700}td.gap{color:#6e7681}
tr.cur td{background:#1c2530}
.pg{background:#10151c;border:1px solid #21262d;border-radius:12px;padding:10px;margin-bottom:12px}
.pgh{display:flex;justify-content:space-between;font-size:11px;color:#7d8590;margin-bottom:8px;padding:0 2px}
.pgh em{font-style:normal;color:#58a6ff;font-weight:700}
.row{background:#161b22;border:1px solid #21262d;border-left:3px solid #30363d;border-radius:8px;padding:8px 9px;margin-bottom:6px}
.row.hit{border-left-color:#f85149;background:#1d1416}
.row .top{display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:11px}
.row .top .dt{color:#8b949e}.row .top .pd{color:#58a6ff;font-weight:700}
.row .top .ps{background:#238636;color:#fff;padding:1px 6px;border-radius:4px;font-weight:700}
.row .top .sp{color:#d29922;font-weight:700}
.row .top .st{margin-left:auto;font-weight:700}
.row .top .st.w{color:#f85149}.row .top .st.l{color:#6e7681}
.nt{font-size:10px;color:#6e7681;margin-top:6px}
</style></head><body><div class="wrap">
<h1>窗口档 · 港 4 头买满整窗</h1>
<div class="sub">港彩开 4 头 → 从下一期澳彩一直买到下期港彩开之前，全窗每期都买 0 头 + 4 头 共 19 码</div>
<div class="kpi" id="kpi"></div>
<div class="note" id="note"></div>
<h2>窗口内第几期 · 命中率</h2><table id="pt"></table>
<h2>逐年</h2><table id="yt"></table>
<h2>2026 按月（12 个月全有）</h2><table id="mt"></table>
<h2>逐期明细</h2><div id="list"></div>
<div class="nt">净赚 = 47 × 命中 − 19。窗口内第 4 期及以后样本少、EV 转负，按需自己砍。</div>
</div>
"""
TAIL="""
<script>
const D=__DATA__;
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!==undefined)e.textContent=x;return e}
var S=D.summ;
(function(){
  var box=document.getElementById('kpi'), items=[
   ['月投注',S.per_month+' 期',''],['命中率',S.rate+'%','g'],
   ['每月中',S.hit_month+' 期','g'],['每月错',S.miss_month+' 期','r'],
   ['码数','19 码',''],['每月净赚',(S.net_month>0?'+':'')+S.net_month+' 注',S.net_month>0?'g':'r']];
  items.forEach(function(it){var d=el('div','k');d.appendChild(el('b',it[2],it[1]));d.appendChild(el('span','',it[0]));box.appendChild(d)});
})();
(function(){
  document.getElementById('note').innerHTML='<b>这就是「一直到下期港彩开为止」按窗口算：</b>港 4 头一出，整窗 2–3 期澳彩全买，不是只买第一天。<br><b>窗口内第几期命中：</b>第1期 47.09%、第2期 45.35%、第3期 50.00%、第4期 39.39% —— 前三期都在保本线 40.4% 之上，第 4 期开始掉，所以窗口超过 3 期时最后那几天可以不买。<br><b>弱点：</b>2024、2025 两年跌破保本（38.8%、36.9%），其余五年都赚。';
})();
(function(){
  var t=document.getElementById('pt'),hr=el('tr');
  ['窗口内第几期','样本','命中','命中率','保本 40.4%','EV'].forEach(function(x){hr.appendChild(el('th','',x))});
  t.appendChild(hr);
  D.pos.forEach(function(p){
    var tr=el('tr');tr.appendChild(el('td','','第 '+p.pos+' 期'));
    tr.appendChild(el('td','',p.n));tr.appendChild(el('td','pos',p.hit));
    tr.appendChild(el('td','',p.rate+'%'));
    tr.appendChild(el('td',p.ev>0?'pos':'neg',p.rate>=40.4?'过':'未过'));
    tr.appendChild(el('td',p.ev>0?'pos':'neg',(p.ev>0?'+':'')+p.ev+'%'));
    t.appendChild(tr);
  });
})();
(function(){
  var t=document.getElementById('yt'),hr=el('tr');
  ['年份','投注','中','错','命中率','净赚'].forEach(function(x){hr.appendChild(el('th','',x))});
  t.appendChild(hr);
  D.years.forEach(function(m){
    var tr=el('tr');tr.appendChild(el('td','',m.y));tr.appendChild(el('td','',m.v));
    tr.appendChild(el('td','pos',m.hit));tr.appendChild(el('td',m.miss?'neg':'zero',m.miss?m.miss:'全中'));
    tr.appendChild(el('td','',m.rate+'%'));
    tr.appendChild(el('td',m.net>0?'pos':'neg',(m.net>0?'+':'')+m.net));
    t.appendChild(tr);
  });
})();
(function(){
  var t=document.getElementById('mt'),hr=el('tr');
  ['月份','投注','中','错','净赚'].forEach(function(x){hr.appendChild(el('th','',x))});
  t.appendChild(hr);
  D.monthly.slice().reverse().filter(function(m){return m.y>='2026-01'}).forEach(function(m,i){
    var tr=el('tr',i===0?'cur':'');
    tr.appendChild(el('td','',m.y));tr.appendChild(el('td','',m.v));
    tr.appendChild(el('td','pos',m.hit));tr.appendChild(el('td',m.miss?'neg':'zero',m.miss?m.miss:'全中'));
    tr.appendChild(el('td',m.net>0?'pos':'neg',(m.net>0?'+':'')+m.net));
    t.appendChild(tr);
  });
})();
(function(){
  var list=document.getElementById('list'),R=D.recs;
  for(var i=0;i<R.length;i+=10){
    var seg=R.slice(i,i+10),pg=el('div','pg'),hh=el('div','pgh');
    hh.appendChild(el('em','','面 '+(i/10+1)));
    hh.appendChild(el('span','',seg[0].d+' → '+seg[seg.length-1].d));
    pg.appendChild(hh);
    seg.forEach(function(r){
      var row=el('div','row'+(r.hit?' hit':'')),top=el('div','top');
      top.appendChild(el('span','dt',r.d));top.appendChild(el('span','pd','第'+r.p+'期'));
      top.appendChild(el('span','ps','窗内第'+r.pos+'期'));
      top.appendChild(el('span','sp','开 '+r.sp));
      top.appendChild(el('span','st'+(r.hit?' w':' l'),r.hit?'中':'未中'));
      row.appendChild(top);
      row.appendChild(el('div','nt','窗口港彩 '+r.hk+' 特 '+r.hksp+'　｜　净赚 '+(r.npt>0?'+':'')+r.npt+' 注'));
      pg.appendChild(row);
    });
    list.appendChild(pg);
  }
})();
</script></body></html>
"""
open('窗口档统计.html','w',encoding='utf-8').write(HEAD+TAIL.replace('__DATA__',js))
print('ok')
