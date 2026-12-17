import json
from collections import defaultdict
rows=json.load(open('full_rows.json'))
Z26=['马','蛇','龙','兔','虎','牛','鼠','猪','狗','鸡','猴','羊']
def zoff(y): return ((2026-y)%12+12)%12
def zodiac(n,y): return Z26[(n-1+zoff(y))%12]
def rx(n,y):
    mn=min(m for m in range(1,50) if zodiac(m,y)==zodiac(n,y));t=mn%10
    return '147' if t in (1,4,7) else ('258' if t in (2,5,8) else '0369')
def rt(n):
    t=n%10
    return '147' if t in (1,4,7) else ('258' if t in (2,5,8) else '0369')
def hd(n): return 0 if n<10 else n//10
def P(y):
    return sorted(set(m for m in range(1,50) if rx(m,y)=='147')|set(m for m in range(1,50) if rt(m)=='147')|set(m for m in range(1,50) if rx(m,y)=='0369' and rt(m)=='0369'))
recs=[];mm=defaultdict(lambda:[0,0,0])
for i in range(1,len(rows)):
    if not(hd(rows[i-1]['sp'])==0 and hd(rows[i]['hksp'])==0): continue
    y=int(rows[i]['hkd'][:4]);c=P(y);k=len(c);hit=1 if rows[i]['sp'] in c else 0
    recs.append(dict(d=rows[i]['d'],p=str(rows[i]['p']),k=k,c=c,sp=rows[i]['sp'],hit=hit,
                     npt=47*hit-k,lg=rows[i]['g'],psp=rows[i-1]['sp'],hsp=rows[i]['hksp']))
    a=mm[rows[i]['d'][:7]];a[0]+=1;a[1]+=hit;a[2]+=k
recs.sort(key=lambda x:(x['d'],int(x['p'])),reverse=True)
N=len(recs);H=sum(x['hit'] for x in recs);T=sum(x['k'] for x in recs);NT=sum(x['npt'] for x in recs)
yr=defaultdict(lambda:[0,0,0])
for x in recs: yr[x['d'][:4]][0]+=1; yr[x['d'][:4]][1]+=x['hit']; yr[x['d'][:4]][2]+=x['npt']
S=dict(n=N,rate=round(H*100.0/N,2),codes=round(T*1.0/N,2),net=round(NT*1.0/N,2),
 per_month=round(N/82.0,2),hit_month=round(H/82.0,2),miss_month=round((N-H)/82.0,2),
 bet_month=round(T/82.0,0),ret_month=round(47*H/82.0,0),net_month=round(NT/82.0,0))
yrl=[dict(y=y,v=v[0],hit=v[1],miss=v[0]-v[1],rate=round(v[1]*100.0/v[0],1),net=v[2]) for y,v in sorted(yr.items())]
mon=[dict(y=k,v=a[0],hit=a[1],miss=a[0]-a[1],bet=a[2],ret=47*a[1],net=47*a[1]-a[2]) for k,a in sorted(mm.items()) if a[0]>=1]
last=rows[-1]
D=dict(summ=S,years=yrl,monthly=mon,recs=recs,cur=dict(d=last['d'],p=str(last['p']),sp=last['sp'],hk=last['hkd'],hksp=last['hksp'],g=last['g']))
print(json.dumps(S,ensure_ascii=False))
print(json.dumps(yrl,ensure_ascii=False))
js=json.dumps(D,ensure_ascii=False,separators=(',',':'))
HEAD="""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>狙击优化 · 双0头结构池</title>
<link rel="stylesheet" href="https://miaoda.feishu.cn/fonts/css2?family=Noto+Sans+SC:wght@400;500;700&display=swap">
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0e14;color:#c9d1d9;font-family:"Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif;padding:14px 12px 40px;font-size:14px;line-height:1.5}
.wrap{max-width:780px;margin:0 auto}
h1{font-size:19px;font-weight:700;color:#e6edf3;margin-bottom:4px}
.sub{font-size:12px;color:#7d8590;margin-bottom:14px}
.cur{background:#141b26;border:1px solid #1f6feb;border-radius:12px;padding:11px 12px;margin-bottom:14px}
.cur .t{font-size:11px;color:#58a6ff;font-weight:700;margin-bottom:5px}
.cur .b{font-size:13px;color:#e6edf3;line-height:1.8}
.kpi{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin-bottom:14px}
.k{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:10px 12px}
.k b{display:block;font-size:22px;font-weight:700;color:#58a6ff;line-height:1.2}
.k b.g{color:#3fb950}.k b.r{color:#f85149}.k b.y{color:#d29922}
.k span{font-size:11px;color:#8b949e;display:block;margin-top:2px}
h2{font-size:14px;color:#e6edf3;margin:20px 0 8px;padding-left:8px;border-left:3px solid #1f6feb}
table{width:100%;border-collapse:collapse;font-size:12px;background:#161b22;border-radius:10px;overflow:hidden}
th,td{padding:6px 7px;text-align:center;border-bottom:1px solid #21262d;color:#c9d1d9}
th{background:#1c2128;color:#8b949e;font-weight:500;font-size:11px}
th:first-child,td:first-child{text-align:left}
td.pos{color:#3fb950;font-weight:700}td.neg{color:#f85149;font-weight:700}
td.zero{color:#3fb950;font-weight:700}td.wk{color:#d29922;font-weight:700}
tr.cur td{background:#1c2530}
.note{background:#161b22;border:1px solid #21262d;border-left:3px solid #d29922;border-radius:8px;padding:9px 11px;font-size:11.5px;color:#9aa5b1;line-height:1.75;margin-bottom:6px}
.note b{color:#d29922}
.pg{background:#10151c;border:1px solid #21262d;border-radius:12px;padding:10px;margin-bottom:12px}
.pgh{display:flex;justify-content:space-between;font-size:11px;color:#7d8590;margin-bottom:8px;padding:0 2px}
.pgh em{font-style:normal;color:#58a6ff;font-weight:700}
.row{background:#161b22;border:1px solid #21262d;border-left:3px solid #30363d;border-radius:8px;padding:8px 9px;margin-bottom:6px}
.row.hit{border-left-color:#f85149;background:#1d1416}
.row .top{display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-size:11px}
.row .top .dt{color:#8b949e}.row .top .pd{color:#58a6ff;font-weight:700}
.row .top .lg{background:#21262d;color:#c9d1d9;padding:1px 6px;border-radius:4px}
.row .top .sp{color:#d29922;font-weight:700}
.row .top .st{margin-left:auto;font-weight:700}
.row .top .st.w{color:#f85149}.row .top .st.l{color:#6e7681}
.codes{display:flex;flex-wrap:wrap;gap:4px;margin-top:6px}
.codes i{font-style:normal;background:#21262d;color:#8b949e;font-size:11px;padding:1px 5px;border-radius:4px;min-width:20px;text-align:center}
.codes i.z{background:#f85149;color:#fff;font-weight:700}
.nt{font-size:10px;color:#6e7681;margin-top:6px}
</style></head><body><div class="wrap">
<h1>狙击优化 · 双 0 头 + 结构池</h1>
<div class="sub">触发：上期澳特 0 头 ＋ 当窗港彩特码 0 头 → 固定买 147 肖 ∪ 147 尾 ∪ (0369肖∩0369尾) 33 码</div>
<div class="cur" id="cur"></div>
<div class="kpi" id="kpi"></div>
<div class="note" id="note"></div>
<h2>逐年</h2><table id="yt"></table>
<h2>月度账</h2><table id="mt"></table>
<h2>出手期明细</h2>
<div id="list"></div>
<div class="nt">净赚 = 47 × 命中 − 33。没触发就空仓，不计错。</div>
</div>
"""
TAIL="""
<script>
const D=__DATA__;
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!==undefined)e.textContent=x;return e}
var S=D.summ,C=D.cur;
(function(){
  var b=el('div','b');
  b.appendChild(el('div','t','下一次出手判定 · 上一期 '+C.d+'（第'+C.p+'期，特 '+C.sp+'）｜当前窗口港彩 '+C.hk.slice(5)+'（特 '+C.hksp+'）'));
  var h0=(C.sp<10),hh0=(C.hksp<10);
  var t=el('div','');
  t.appendChild(el('span','','上期澳特 0 头 '+(h0?'✔':'✘')+'　｜　港特 0 头 '+(hh0?'✔':'✘')+'　→　'));
  t.appendChild(el('span','',(h0&&hh0)?'【触发，买 33 码】':'不触发，空仓'));
  t.style.fontSize='13px';
  b.appendChild(t);
  document.getElementById('cur').appendChild(b);
})();
(function(){
  var box=document.getElementById('kpi'), items=[
   ['触发频率',S.per_month+' 期/月',''],['命中率',S.rate+'%','g'],
   ['每月中',S.hit_month+' 期','g'],['每月错',S.miss_month+' 期','r'],
   ['固定码数',S.codes+' 码',''],['每月净赚',(S.net_month>0?'+':'')+S.net_month+' 注',S.net_month>0?'g':'r']];
  items.forEach(function(it){var d=el('div','k');d.appendChild(el('b',it[2],it[1]));d.appendChild(el('span','',it[0]));box.appendChild(d)});
})();
(function(){
  document.getElementById('note').innerHTML='<b>为什么码单不跟当期格走：</b>同样触发条件下，改用「当期格自己的 L2 码单」只有 70.53%（正好等于 33 码保本线）；改用「按历史热号自适应选 33 码」只有 68.75%。只有这套固定的结构池站上 85.26%，说明命中来自 147 肖/147 尾 的结构偏向，不是热号。<br><b>弱点：</b>只有 2025 年掉到 66.7%（12 次中 8，净 −20 注），跌破保本；其余六年 76.9%–100%，七年里六年赚、一年小亏。';
})();
(function(){
  var t=document.getElementById('yt'),hr=el('tr');
  ['年份','触发','中','错','命中率','净赚'].forEach(function(x){hr.appendChild(el('th','',x))});
  t.appendChild(hr);
  D.years.forEach(function(m){
    var tr=el('tr',m.rate<65?'':'');
    tr.appendChild(el('td','',m.y));tr.appendChild(el('td','',m.v));
    tr.appendChild(el('td','pos',m.hit));tr.appendChild(el('td',m.miss?'neg':'zero',m.miss?m.miss:'全中'));
    tr.appendChild(el('td',m.rate<65?'wk':'',m.rate+'%'));
    tr.appendChild(el('td',m.net>0?'pos':'neg',(m.net>0?'+':'')+m.net));
    t.appendChild(tr);
  });
})();
(function(){
  var t=document.getElementById('mt'),hr=el('tr');
  ['月份','出手','中','错','投注','回报','净赚'].forEach(function(x){hr.appendChild(el('th','',x))});
  t.appendChild(hr);
  D.monthly.slice().reverse().forEach(function(m,i){
    var tr=el('tr',i===0?'cur':'');
    tr.appendChild(el('td','',m.y));tr.appendChild(el('td','',m.v));
    tr.appendChild(el('td','pos',m.hit));tr.appendChild(el('td',m.miss?'neg':'zero',m.miss?m.miss:'全中'));
    tr.appendChild(el('td','',m.bet));tr.appendChild(el('td','',m.ret));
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
      top.appendChild(el('span','lg',r.lg));
      top.appendChild(el('span','','上'+r.psp+' / 港'+r.hsp));
      top.appendChild(el('span','sp','开 '+r.sp));
      top.appendChild(el('span','st'+(r.hit?' w':' l'),r.hit?'中':'未中'));
      row.appendChild(top);
      var cd=el('div','codes');
      r.c.forEach(function(x){cd.appendChild(el('i',(x==r.sp?'z':''),(x<10?'0':'')+x))});
      row.appendChild(cd);
      row.appendChild(el('div','nt','净赚 '+(r.npt>0?'+':'')+r.npt+' 注'));
      pg.appendChild(row);
    });
    list.appendChild(pg);
  }
})();
</script></body></html>
"""
open('狙击优化统计.html','w',encoding='utf-8').write(HEAD+TAIL.replace('__DATA__',js))
print('ok')
