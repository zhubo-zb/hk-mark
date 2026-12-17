import json
from collections import defaultdict
rows=json.load(open('full_rows.json'))
Z=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
def zof(n,y):
    o=((2026-y)%12+12)%12
    return Z[(n-1+o)%12]
def rt(n):
    t=n%10
    return 147 if t in (1,4,7) else (258 if t in (2,5,8) else 369)
def hd(n): return 0 if n<10 else n//10
S=sorted(n for n in range(1,50) if zof(n,2026) in ('马','兔','鼠','猴'))
W=sorted(n for n in range(1,50) if rt(n)==147)
P17=S
allr=[dict(d=r['d'],p=r['p'],sp=r['sp']) for r in rows]
recs=[]
for i in range(1,len(allr)):
    a=allr[i-1]
    if hd(a['sp'])!=0: continue
    if zof(a['sp'],int(a['d'][:4])) not in ('蛇','虎','猪','羊'): continue
    if rt(a['sp'])!=258: continue
    r=allr[i]
    hit=1 if r['sp'] in P17 else 0
    recs.append(dict(d=r['d'],p=str(r['p']),sp=r['sp'],hit=hit,prev=a['sp'],net=47*hit-17))
n=len(recs);h=sum(x['hit'] for x in recs)
half=n//2
h1=sum(x['hit'] for x in recs[:half])
yy=defaultdict(lambda:[0,0,0])
for x in recs:
    y=x['d'][:4];yy[y][0]+=1;yy[y][1]+=x['hit'];yy[y][2]+=x['net']
ya=[dict(y=k,v=v[0],hit=v[1],miss=v[0]-v[1],rate=round(v[1]*100.0/v[0],1),net=v[2]) for k,v in sorted(yy.items())]
recs.sort(key=lambda x:(x['d'],int(x['p'])),reverse=True)
D=dict(p17=P17,n=n,hit=h,rate=round(h*100.0/n,2),ba=round(17*100.0/47,2),
  net=round(47*h/n-17,2),nettot=47*h-17*n,pm=round(n/82.0,2),nm=round((47*h-17*n)/82.0,0),
  h1=round(h1*100.0/half,2),h2=round((h-h1)*100.0/(n-half),2),
  ya=ya,recs=recs,
  cmp=[dict(k='17码 147肖',c=17,r=round(h*100.0/n,2),b=round(17*100.0/47,2),net=round(47*h/n-17,2)),
       dict(k='7码 交集',c=7,r=22.81,b=round(7*100.0/47,2),net=3.72),
       dict(k='9码 0+4头',c=9,r=19.30,b=round(9*100.0/47,2),net=0.07),
       dict(k='25码 肖∪尾',c=25,r=52.63,b=round(25*100.0/47,2),net=-0.26)])
js=json.dumps(D,ensure_ascii=False,separators=(',',':'))
HEAD="""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>147肖档</title>
<link rel="stylesheet" href="https://miaoda.feishu.cn/fonts/css2?family=Noto+Sans+SC:wght@400;500;700&display=swap">
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0e14;color:#c9d1d9;font-family:"Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif;padding:14px 12px 40px;font-size:14px;line-height:1.5}
.wrap{max-width:780px;margin:0 auto}
h1{font-size:19px;font-weight:700;color:#e6edf3;margin-bottom:4px}
.sub{font-size:12px;color:#7d8590;margin-bottom:14px}
h2{font-size:14px;color:#e6edf3;margin:20px 0 8px;padding-left:8px;border-left:3px solid #1f6feb}
.big{background:#141b26;border:1px solid #1f6feb;border-radius:12px;padding:12px;margin-bottom:12px}
.big .t{font-size:11px;color:#58a6ff;font-weight:700;margin-bottom:6px}
.big .n{font-size:28px;font-weight:700;color:#3fb950;line-height:1.2}
.big .c{font-size:11.5px;color:#8b949e;margin-top:4px;line-height:1.75}
.kpi{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin-bottom:12px}
.k{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:9px 11px}
.k b{display:block;font-size:19px;font-weight:700;color:#58a6ff;line-height:1.2}
.k b.g{color:#3fb950}.k b.y{color:#d29922}.k b.r{color:#f85149}
.k span{font-size:11px;color:#8b949e;display:block;margin-top:2px}
.box{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:10px 11px;font-size:12px;margin-bottom:12px}
.codes{display:flex;flex-wrap:wrap;gap:5px;margin-top:7px}
.codes i{font-style:normal;background:#1c2128;border:1px solid #30363d;border-radius:5px;padding:2px 7px;font-size:12.5px;color:#3fb950;font-weight:700}
.note{background:#161b22;border:1px solid #21262d;border-left:3px solid #d29922;border-radius:8px;padding:9px 11px;font-size:11.5px;color:#9aa5b1;line-height:1.9;margin-bottom:10px}
.note b{color:#d29922}.note em{font-style:normal;color:#3fb950;font-weight:700}
table{width:100%;border-collapse:collapse;font-size:12px;background:#161b22;border-radius:10px;overflow:hidden}
th,td{padding:6px 7px;text-align:center;border-bottom:1px solid #21262d;color:#c9d1d9}
th{background:#1c2128;color:#8b949e;font-weight:500;font-size:11px}
th:first-child,td:first-child{text-align:left}
td.pos{color:#3fb950;font-weight:700}td.neg{color:#f85149;font-weight:700}
td.zero{color:#3fb950;font-weight:700}
.pg{background:#10151c;border:1px solid #21262d;border-radius:12px;padding:10px;margin-bottom:12px}
.pgh{display:flex;justify-content:space-between;font-size:11px;color:#7d8590;margin-bottom:8px;padding:0 2px}
.pgh em{font-style:normal;color:#58a6ff;font-weight:700}
.row{background:#161b22;border:1px solid #21262d;border-left:3px solid #30363d;border-radius:8px;padding:8px 9px;margin-bottom:6px}
.row.hit{border-left-color:#f85149;background:#1d1416}
.row .top{display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:11px}
.row .top .dt{color:#8b949e}.row .top .pd{color:#58a6ff;font-weight:700}
.row .top .pv{color:#6e7681}
.row .top .sp{color:#d29922;font-weight:700}
.row .top .st{margin-left:auto;font-weight:700}
.row .top .st.w{color:#f85149}.row .top .st.l{color:#6e7681}
.nt{font-size:10px;color:#6e7681;margin-top:6px}
</style></head><body><div class="wrap">
<h1>147 肖 · 17 码档</h1>
<div class="sub">触发：上期澳特开 0 头 ＋ 属 258 肖 ＋ 属 258 尾</div>
<div class="big" id="big"></div>
<div class="box"><div style="font-size:11px;color:#8b949e">本期码单（17 码）</div><div class="codes" id="codes"></div></div>
<div class="kpi" id="kpi"></div>
<h2>同一触发下四种切法对比</h2><table id="ct"></table>
<div class="note" id="note"></div>
<h2>逐年</h2><table id="yt"></table>
<h2>逐期（最近在上）</h2><div id="list"></div>
<div class="nt">净赚 = 47 × 命中 − 17。</div>
</div>
"""
TAIL="""
<script>
const D=__DATA__;
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!==undefined)e.textContent=x;return e}
(function(){var b=document.getElementById('big');
 b.appendChild(el('div','t','命中率（57 次触发）'));
 b.appendChild(el('div','n',D.rate+'%'));
 b.appendChild(el('div','c','保本线 '+D.ba+'% ｜ 每期净 +'+D.net+' 注 ｜ 合计 +'+D.nettot+' 注 ｜ 月出手 '+D.pm+' 期'));
 b.appendChild(el('div','c','前半 '+D.h1+'% / 后半 '+D.h2+'%'));
})();
(function(){var c=document.getElementById('codes');
 D.p17.forEach(function(x){c.appendChild(el('i','',String(x).padStart(2,'0')))});
})();
(function(){var box=document.getElementById('kpi'),it=[
 ['触发次数',D.n+' 次',''],['命中',D.hit+' 次','g'],
 ['每期净','+'+D.net+' 注','g'],['月出手',D.pm+' 期','']];
 it.forEach(function(a){var d=el('div','k');d.appendChild(el('b',a[2],a[1]));d.appendChild(el('span','',a[0]));box.appendChild(d)})})();
(function(){var t=document.getElementById('ct'),hr=el('tr');
 ['切法','码数','命中率','保本线','每期净'].forEach(function(x){hr.appendChild(el('th','',x))});t.appendChild(hr);
 D.cmp.forEach(function(m){var tr=el('tr');tr.appendChild(el('td','',m.k));tr.appendChild(el('td','',m.c));
 tr.appendChild(el('td',m.r>=m.b?'pos':'neg',m.r+'%'));tr.appendChild(el('td','',m.b+'%'));
 tr.appendChild(el('td',m.net>0?'pos':'neg',(m.net>0?'+':'')+m.net));t.appendChild(tr)})})();
(document.getElementById('note')).innerHTML='<b>为什么只买肖不买尾：</b>同样这 57 次，把 147 尾也加上变成 25 码，命中 52.63%，保本 53.19% —— 加的那 8 个尾号只贡献 8.77 点，应得 16.3 点，<span style="color:#f85149">纯拖累</span>。只留 147 肖 17 码，43.86%，高出保本 7.7 点。<br><b>为什么不是 0+4 头那 9 码：</b>那 9 码在同一条件下只有 19.30%，刚好贴着保本。所以这格不吃头数，吃肖。<br><b>稳定性：</b>前半 46.43%、后半 41.38%，两段都在保本线上方。';
(function(){var t=document.getElementById('yt'),hr=el('tr');
 ['年份','出手','中','错','命中率','净赚'].forEach(function(x){hr.appendChild(el('th','',x))});t.appendChild(hr);
 D.ya.forEach(function(m){var tr=el('tr');tr.appendChild(el('td','',m.y));tr.appendChild(el('td','',m.v));
 tr.appendChild(el('td','pos',m.hit));tr.appendChild(el('td',m.miss?'neg':'zero',m.miss?m.miss:'全中'));
 tr.appendChild(el('td','',m.rate+'%'));tr.appendChild(el('td',m.net>0?'pos':'neg',(m.net>0?'+':'')+m.net));t.appendChild(tr)})})();
(function(){var L=document.getElementById('list'),R=D.recs;
 for(var i=0;i<R.length;i+=10){var seg=R.slice(i,i+10),pg=el('div','pg'),hh=el('div','pgh');
  hh.appendChild(el('em','','面 '+(i/10+1)));hh.appendChild(el('span','',seg[0].d+' → '+seg[seg.length-1].d));pg.appendChild(hh);
  seg.forEach(function(r){var row=el('div','row'+(r.hit?' hit':''));
   var top=el('div','top');top.appendChild(el('span','dt',r.d));top.appendChild(el('span','pd','第'+r.p+'期'));
   top.appendChild(el('span','pv','上期 '+String(r.prev).padStart(2,'0')));top.appendChild(el('span','sp','开 '+String(r.sp).padStart(2,'0')));
   top.appendChild(el('span','st'+(r.hit?' w':' l'),r.hit?'中':'未中'));row.appendChild(top);pg.appendChild(row)});
  L.appendChild(pg)}})();
</script></body></html>
"""
open('147肖档统计.html','w',encoding='utf-8').write(HEAD+TAIL.replace('__DATA__',js))
print('ok',json.dumps(Dict:=dict(rate=D['rate'],ba=D['ba'],net=D['net'],n=D['n'],h1=D['h1'],h2=D['h2']),ensure_ascii=False))
