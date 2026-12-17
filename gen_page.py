import json
from collections import defaultdict
rows=json.load(open('stat_rows.json'))
yy=defaultdict(lambda:[0,0,0,0.0])
gg=defaultdict(lambda:[0,0,0,0.0])
for r in rows:
    y=r['d'][:4]
    yy[y][0]+=1; yy[y][1]+=r['hit']; yy[y][2]+=r['k']; yy[y][3]+=47*r['hit']-r['k']
    gg[r['g']][0]+=1; gg[r['g']][1]+=r['hit']; gg[r['g']][2]+=r['k']; gg[r['g']][3]+=47*r['hit']-r['k']
n=len(rows); h=sum(x['hit'] for x in rows); tot=sum(x['k'] for x in rows)
net=sum(47*x['hit']-x['k'] for x in rows)
ev=net*1.0/n/tot*100
years=sorted(set(r['d'][:4] for r in rows))
def f2(x): return '{:.2f}'.format(x)
def f1(x): return '{:.1f}'.format(x)
def sg(x): return ('+' if x>=0 else '')+f2(x)
data={}
idx={}
for y in years:
    ys=[r for r in rows if r['d'][:4]==y]
    data[y]=[[r['d'][5:],r['p'],'%02d'%r['sp'],r['hkd'][5:],'%02d'%r['hksp'],r['g'],r['heads'],r['k'],r['hit'],' '.join('%02d'%c for c in r['codes'])] for r in ys[::-1]]
    a,b,c,e=yy[y]
    idx[y]={'n':a,'h':b,'rate':round(b*100.0/a,2),'avg':round(c*1.0/a,2),'net':round(e/a,2)}
CSS='''*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body{margin:0;background:#0d1117;color:#e6edf3;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;font-size:13px;line-height:1.5}
.wrap{max-width:430px;margin:0 auto;padding:0 10px 34px}
header{position:sticky;top:0;z-index:9;background:#0d1117;padding:11px 10px 8px;margin:0 -10px;border-bottom:1px solid #21262d}
h1{margin:0;font-size:16px;font-weight:600;letter-spacing:.5px}
.sub{font-size:11px;color:#8b949e;margin-top:2px}
.kpi{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin:12px 0 4px}
.kpi>div{background:#161b22;border:1px solid #21262d;border-radius:9px;padding:9px 11px}
.kpi b{display:block;font-size:19px;color:#ff7b72;font-weight:700;letter-spacing:-.4px}
.kpi span{font-size:11px;color:#8b949e}
h2{font-size:13px;font-weight:600;margin:20px 0 8px;padding-left:8px;border-left:3px solid #ff7b72}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
th,td{padding:6px 4px;text-align:right;font-size:12px;border-bottom:1px solid #21262d;color:#e6edf3}
th{color:#8b949e;font-weight:500;font-size:11px}
td:first-child,th:first-child{text-align:left}
.pos{color:#3fb950}.neg{color:#ff7b72}
.tabs{display:flex;gap:6px;overflow-x:auto;padding:10px 0 12px}
.tabs::-webkit-scrollbar{display:none}
.tab{flex:0 0 auto;padding:5px 13px;border-radius:14px;background:#161b22;border:1px solid #21262d;font-size:12px;color:#8b949e;white-space:nowrap}
.tab.on{background:#ff7b72;border-color:#ff7b72;color:#0d1117;font-weight:600}
.row{background:#161b22;border:1px solid #21262d;border-radius:9px;margin-bottom:6px;overflow:hidden}
.hd{display:flex;align-items:center;gap:8px;padding:8px 10px}
.hd .left{flex:1;min-width:0}
.hd .dt{font-size:11px;color:#8b949e}
.hd .sp{font-size:17px;font-weight:700;line-height:1.2}
.hd .sp.win{color:#ff7b72}
.hd .mid{flex:0 0 auto;text-align:right;font-size:11px;color:#8b949e;line-height:1.35}
.hd .badge{flex:0 0 auto;padding:3px 9px;border-radius:11px;font-size:11px}
.bhit{background:rgba(255,123,114,.2);color:#ff7b72;border:1px solid rgba(255,123,114,.45)}
.bmiss{background:#21262d;color:#8b949e;border:1px solid #30363d}
.det{display:none;padding:0 10px 9px;border-top:1px dashed #21262d}
.det.on{display:block}
.det .lab{font-size:10px;color:#8b949e;margin:7px 0 5px}
.nums{display:flex;flex-wrap:wrap;gap:4px}
.nums span{display:inline-block;padding:2px 7px;border-radius:5px;background:#0d1117;border:1px solid #30363d;font-size:12px;font-variant-numeric:tabular-nums}
.nums span.hi{background:rgba(255,123,114,.15);border-color:#ff7b72;color:#ff7b72;font-weight:700}
.foot{font-size:11px;color:#484f58;text-align:center;margin-top:24px;line-height:1.8}'''
P=[]
a=P.append
a('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">')
a('<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1">')
a('<title>逐期统计</title><style>'+CSS+'</style></head><body><div class="wrap">')
a('<header><h1>澳彩逐期统计</h1><div class="sub">9 格分流 · 跳过 147/258 与 258/147</div></header>')
a('<div class="kpi">')
a('<div><b>'+f2(h*100.0/n)+'%</b><span>总命中 '+str(h)+'/'+str(n)+' 期</span></div>')
a('<div><b>'+sg(net*1.0/n)+'注</b><span>每期净赚 · EV '+sg(ev)+'%</span></div>')
a('<div><b>'+f2(tot*1.0/n)+' 码</b><span>每期平均投注码数</span></div>')
worst=min(yy[y][3]/yy[y][0] for y in years)
a('<div><b>'+sg(worst)+'注</b><span>七年最差年份仍为正</span></div></div>')
a('<h2>分年</h2><table><tr><th>年份</th><th>期数</th><th>命中</th><th>命中率</th><th>均码</th><th>净赚/期</th></tr>')
for y in years:
    a_,b_,c_,e_=yy[y]
    cls='pos' if e_>=0 else 'neg'
    a('<tr><td>'+y+'</td><td>'+str(a_)+'</td><td>'+str(b_)+'</td><td>'+f2(b_*100.0/a_)+'%</td><td>'+f2(c_*1.0/a_)+'</td><td class="'+cls+'">'+sg(e_/a_)+'</td></tr>')
a('</table><h2>分格 · 按每期净赚排序</h2><table><tr><th>港彩格</th><th>期数</th><th>命中率</th><th>均码</th><th>净赚/期</th></tr>')
for g in sorted(gg,key=lambda x:-gg[x][3]/gg[x][0]):
    a_,b_,c_,e_=gg[g]
    cls='pos' if e_>=0 else 'neg'
    a('<tr><td>'+g+'</td><td>'+str(a_)+'</td><td>'+f2(b_*100.0/a_)+'%</td><td>'+f1(c_*1.0/a_)+'</td><td class="'+cls+'">'+sg(e_/a_)+'</td></tr>')
a('</table><h2>逐期明细</h2><div class="tabs" id="tabs"></div><div id="list"></div>')
a('<div class="foot">数据自 2020-03-07 起 · 最近一期在上<br>点任意一行可展开当期投注码</div></div>')
a('<script>var IDX='+json.dumps(idx,ensure_ascii=False)+';var DATA='+json.dumps(data,ensure_ascii=False)+';</script>')
JS='''var cur=null;
function tabs(){var t=document.getElementById('tabs'),h='';var ks=Object.keys(DATA).sort().reverse();
ks.forEach(function(y){var m=IDX[y];h+='<div class="tab'+(y==cur?' on':'')+'" data-y="'+y+'">'+y+' '+m.h+'/'+m.n+'</div>';});
t.innerHTML=h;Array.prototype.forEach.call(t.children,function(el){el.onclick=function(){cur=el.getAttribute('data-y');tabs();list();};});}
function list(){var L=document.getElementById('list'),h='';(DATA[cur]||[]).forEach(function(r,i){var w=r[8]==1;
h+='<div class="row"><div class="hd"><div class="left"><div class="dt">'+r[0]+' · 第'+r[1]+'期</div><div class="sp'+(w?' win':'')+'">'+r[2]+'</div></div><div class="mid">'+r[6]+'<br>'+r[7]+' 码</div><div class="badge '+(w?'bhit':'bmiss')+'">'+(w?'中':'未')+'</div></div><div class="det"><div class="lab">港彩 '+r[3]+' 特'+r[4]+' · '+r[5]+'</div><div class="nums">'+r[9].split(' ').map(function(c){return '<span'+(w&&c==r[2]?' class="hi"':'')+'>'+c+'</span>';}).join('')+'</div></div></div>';});
L.innerHTML=h;Array.prototype.forEach.call(L.children,function(el){el.querySelector('.hd').onclick=function(){var d=el.querySelector('.det');d.className=d.className.indexOf('on')>=0?'det':'det on';};});}
window.addEventListener('load',function(){var ks=Object.keys(DATA).sort().reverse();cur=ks[0];tabs();list();});'''
a('<script>'+JS+'</script></body></html>')
html=''.join(P)
open('逐期统计.html','w',encoding='utf-8').write(html)
print('bytes',len(html.encode('utf-8')))
