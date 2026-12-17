import json
from collections import defaultdict

rows = json.load(open("ao_all.json"))
rows.sort(key=lambda r:(int(r["year"]), int(r["period"])))
COMBO = ["龙","兔","虎","牛","鼠","羊"]
S = set(COMBO)

recs=[]
for r in rows:
    nl=r["numberList"]; sp=nl[6]
    recs.append({"y":int(r["year"]),"p":int(r["period"]),"d":r["lotteryDate"],
                 "n":sp["number"],"z":sp["shengXiao"],"ok":sp["shengXiao"] in S})

n=len(recs); hit=sum(1 for x in recs if x["ok"])
rate=hit/n*100

by=defaultdict(lambda:[0,0])
for x in recs:
    by[x["y"]][1]+=1
    if x["ok"]: by[x["y"]][0]+=1
years=sorted(by)
yrows=[]
for y in years:
    h,t=by[y]; yrows.append({"y":y,"h":h,"t":t,"r":round(h/t*100,1)})

# 当前连中/连不中
cur=recs[-1]["ok"]; cnt=0
for x in reversed(recs):
    if x["ok"]==cur: cnt+=1
    else: break

# 分年最大连不中（当年）
def max_miss(items):
    m=c=0
    for x in items:
        if x["ok"]: c=0
        else:
            c+=1; m=max(m,c)
    return m

data={}
for y in years:
    data[y]=[{"p":x["p"],"d":x["d"][5:],"n":x["n"],"z":x["z"],"ok":1 if x["ok"] else 0}
              for x in recs if x["y"]==y]

payload={"combo":COMBO,"n":n,"hit":hit,"rate":round(rate,2),"years":yrows,
         "curOk":1 if cur else 0,"curCnt":cnt,"data":data,
         "maxMiss":{str(y):max_miss([x for x in recs if x["y"]==y]) for y in years}}

html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>六肖最优 · 逐期统计</title>
<style>
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body{margin:0;padding:14px 12px 40px;background:#0f1116;color:#e8eaf0;
 font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;
 line-height:1.5;overflow-x:hidden}
.wrap{max-width:880px;margin:0 auto}
h1{font-size:17px;margin:0 0 4px;font-weight:600;letter-spacing:.5px}
.sub{font-size:12px;color:#7d8494;margin-bottom:14px}
.card{background:#171a21;border:1px solid #232833;border-radius:12px;padding:14px;margin-bottom:12px}
.combo{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 4px}
.chip{background:#1f2a3d;color:#8fb6ff;border:1px solid #2d3f5c;border-radius:8px;
 padding:5px 12px;font-size:15px;font-weight:600}
.big{font-size:32px;font-weight:700;color:#ff5f6d;letter-spacing:-1px}
.big span{font-size:15px;color:#8a91a0;font-weight:400;margin-left:6px}
.grid2{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin-top:12px}
.kv{background:#12151b;border-radius:9px;padding:10px}
.kv .k{font-size:11px;color:#767d8d}
.kv .v{font-size:17px;font-weight:600;margin-top:2px}
.bars{margin-top:6px}
.bar{display:flex;align-items:center;gap:8px;margin:7px 0;font-size:12px}
.bar .y{width:38px;color:#8a91a0;flex:none}
.bar .track{flex:1;height:16px;background:#12151b;border-radius:5px;overflow:hidden;position:relative;min-width:0}
.bar .fill{height:100%;background:linear-gradient(90deg,#2f4a7a,#5b8def);border-radius:5px}
.bar .val{width:74px;text-align:right;color:#c3c9d6;flex:none;font-variant-numeric:tabular-nums}
.tabs{display:flex;flex-wrap:wrap;gap:7px;margin-bottom:12px}
.tab{padding:6px 13px;border-radius:8px;background:#171a21;border:1px solid #232833;
 color:#9aa1b1;font-size:13px;cursor:pointer;flex:none}
.tab.on{background:#2b4a80;border-color:#3d66ad;color:#fff}
.pgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(88px,1fr));gap:7px}
.cell{background:#171a21;border:1px solid #232833;border-radius:8px;padding:7px 6px;text-align:center;overflow:hidden}
.cell.hit{background:#3a1620;border-color:#7d2436}
.cell .pp{font-size:11px;color:#767d8d}
.cell .mm{font-size:15px;font-weight:600;margin:1px 0;font-variant-numeric:tabular-nums}
.cell .zz{font-size:12px;color:#aab1c0}
.cell.hit .mm{color:#ff6b7a}
.cell.hit .zz{color:#ff8f9b}
.tag{display:inline-block;font-size:11px;border-radius:5px;padding:1px 7px;margin-left:6px;vertical-align:2px}
.tag.ok{background:#3a1620;color:#ff6b7a}
.tag.no{background:#22262f;color:#8a91a0}
.note{font-size:11px;color:#666d7d;margin-top:14px;line-height:1.7}
</style>
</head>
<body><div class="wrap">
<h1>六肖最优 · 逐期统计</h1>
<div class="sub" id="sub"></div>

<div class="card">
  <div style="font-size:12px;color:#767d8d">固定六肖</div>
  <div class="combo" id="combo"></div>
  <div style="margin-top:14px">
    <div class="big" id="rate"></div>
    <div style="font-size:12px;color:#767d8d;margin-top:2px" id="hitline"></div>
  </div>
  <div class="grid2">
    <div class="kv"><div class="k">当年命中率</div><div class="v" id="currate"></div></div>
    <div class="kv"><div class="k">当前状态</div><div class="v" id="curstat"></div></div>
  </div>
</div>

<div class="card">
  <div style="font-size:12px;color:#767d8d;margin-bottom:8px">分年命中率</div>
  <div class="bars" id="bars"></div>
</div>

<div class="tabs" id="tabs"></div>
<div class="pgrid" id="pgrid"></div>

<div class="note" id="note"></div>
</div>
<script>
const D = __DATA__;
document.getElementById('sub').textContent = '全量 ' + D.n + ' 期 · 数据覆盖 ' + D.years[0].y + '–' + D.years[D.years.length-1].y;
document.getElementById('combo').innerHTML = D.combo.map(c=>'<span class="chip">'+c+'</span>').join('');
document.getElementById('rate').innerHTML = D.rate.toFixed(2) + '<span>%</span>';
document.getElementById('hitline').textContent = '中 ' + D.hit + ' 期 · 未中 ' + (D.n - D.hit) + ' 期';
const lastY = D.years[D.years.length-1];
document.getElementById('currate').textContent = lastY.r.toFixed(1) + '%';
document.getElementById('currate').style.color = lastY.r>=50?'#ff6b7a':'#c3c9d6';
document.getElementById('curstat').textContent = D.curOk ? ('连中 '+D.curCnt+' 期') : ('连不中 '+D.curCnt+' 期');
document.getElementById('curstat').style.color = D.curOk?'#ff6b7a':'#8a91a0';

document.getElementById('bars').innerHTML = D.years.map(y=>{
  const w = (y.r/60*100).toFixed(1);
  return '<div class="bar"><span class="y">'+y.y+'</span>'+
    '<span class="track"><span class="fill" style="width:'+w+'%"></span></span>'+
    '<span class="val">'+y.r.toFixed(1)+'% ('+y.h+'/'+y.t+')</span></div>';
}).join('');

const tabs=document.getElementById('tabs');
tabs.innerHTML = D.years.slice().reverse().map((y,i)=>
  '<div class="tab'+(i===0?' on':'')+'" data-y="'+y.y+'">'+y.y+' 年</div>').join('');
function render(y){
  const arr = D.data[y].slice().reverse();
  document.getElementById('pgrid').innerHTML = arr.map(x=>
    '<div class="cell '+(x.ok?'hit':'')+'">'+
      '<div class="pp">'+x.p+'期 · '+x.d+'</div>'+
      '<div class="mm">'+x.n+'</div>'+
      '<div class="zz">'+x.z+(x.ok?' ✓':' ×')+'</div></div>').join('');
  const t = D.years.find(v=>String(v.y)===String(y));
  document.getElementById('note').textContent =
    y+' 年：'+t.h+' 中 / '+t.t+' 期 = '+t.r.toFixed(1)+'%，当年最长连不中 '+D.maxMiss[y]+' 期。';
}
tabs.addEventListener('click',e=>{
  const el=e.target.closest('.tab'); if(!el) return;
  [...tabs.children].forEach(c=>c.classList.remove('on'));
  el.classList.add('on'); render(el.dataset.y);
});
render(lastY.y);
</script>
</body></html>"""

html = html.replace("__DATA__", json.dumps(payload, ensure_ascii=False))
open("六肖最优统计.html","w",encoding="utf-8").write(html)
print("written", len(html), "bytes")
print("全样本", hit, n, round(rate,2))
print("2026", by[2026], round(by[2026][0]/by[2026][1]*100,2))
print("连", cur, cnt)
