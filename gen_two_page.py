import json
d=json.load(open("two_data.json"))
G=d["G"]; anyc=d["anyc"]; two=d["two"]; one=d["one"]; zero=d["zero"]
years=sorted(d["years"].items(), key=lambda kv:int(kv[0]))
yr=[{"y":int(k),"t":v[3],"any":v[0],"two":v[1],"zero":v[2]} for k,v in years]
g=d["groups"]
for x in g: pass
byyear={}
for x in g: byyear.setdefault(x["y"],[]).append(x)

def year_summary(gy):
    t=len(gy); a=sum(1 for x in gy if x["k"]>0); tw=sum(1 for x in gy if x["k"]==2); z=t-a
    # 最长连空
    best=cur=0
    for x in gy:
        if x["k"]==0: cur+=1; best=max(best,cur)
        else: cur=0
    return {"t":t,"any":a,"two":tw,"zero":z,"r":round(a/t*100,1),"maxzero":best}

ys={str(y):year_summary(v) for y,v in byyear.items()}

payload={"G":G,"anyc":anyc,"two":two,"one":one,"zero":zero,
         "rate":round(anyc/G*100,2),
         "years":ys,
         "data":{str(y):[{"p1":x["p1"],"d1":x["d1"],"n1":x["n1"],"z1":x["z1"],"o1":x["o1"],
                          "p2":x["p2"],"d2":x["d2"],"n2":x["n2"],"z2":x["z2"],"o2":x["o2"],"k":x["k"]}
                     for x in v] for y,v in byyear.items()},
         "maxZero":6,"maxAny":30,"maxTwo":4,"gapAvg":4.40,"gapMax":31}

html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>六肖 · 两期一组统计</title>
<style>
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body{margin:0;padding:14px 12px 40px;background:#0f1116;color:#e8eaf0;
 font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;
 line-height:1.5;overflow-x:hidden}
.wrap{max-width:900px;margin:0 auto}
h1{font-size:17px;margin:0 0 4px;font-weight:600}
.sub{font-size:12px;color:#7d8494;margin-bottom:14px}
.card{background:#171a21;border:1px solid #232833;border-radius:12px;padding:14px;margin-bottom:12px}
.combo{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 2px}
.chip{background:#1f2a3d;color:#8fb6ff;border:1px solid #2d3f5c;border-radius:8px;padding:5px 12px;font-size:15px;font-weight:600}
.big{font-size:32px;font-weight:700;color:#ff5f6d;letter-spacing:-1px}
.big span{font-size:15px;color:#8a91a0;font-weight:400;margin-left:6px}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:12px}
.kv{background:#12151b;border-radius:9px;padding:9px 8px}
.kv .k{font-size:11px;color:#767d8d;white-space:nowrap}
.kv .v{font-size:15px;font-weight:600;margin-top:2px;font-variant-numeric:tabular-nums}
.kv .p{font-size:10.5px;color:#6d7484;margin-top:1px}
.bars{margin-top:4px}
.bar{display:flex;align-items:center;gap:8px;margin:7px 0;font-size:12px}
.bar .y{width:38px;color:#8a91a0;flex:none}
.bar .track{flex:1;height:15px;background:#12151b;border-radius:5px;overflow:hidden;min-width:0}
.bar .fill{display:block;height:100%;background:linear-gradient(90deg,#2f4a7a,#5b8def);border-radius:5px}
.bar .val{width:96px;text-align:right;color:#c3c9d6;flex:none;white-space:nowrap;font-size:11.5px;font-variant-numeric:tabular-nums}
.tabs{display:flex;flex-wrap:wrap;gap:7px;margin-bottom:12px}
.tab{padding:6px 13px;border-radius:8px;background:#171a21;border:1px solid #232833;color:#9aa1b1;font-size:13px;cursor:pointer;flex:none}
.tab.on{background:#2b4a80;border-color:#3d66ad;color:#fff}
.pgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:7px}
.cell{background:#171a21;border:1px solid #232833;border-left:3px solid #2a2f3a;border-radius:8px;padding:7px 8px;overflow:hidden}
.cell.two{border-left-color:#c8324a;background:#2b121a;border-color:#5c1d2b}
.cell.one{border-left-color:#4a6ea8}
.cell.zero{opacity:.72}
.cell .hd{font-size:10.5px;color:#6f7686;display:flex;justify-content:space-between;gap:4px}
.cell .row{font-size:13px;margin-top:2px;display:flex;gap:8px;justify-content:space-between}
.cell .row b{font-weight:600;font-variant-numeric:tabular-nums}
.cell .hit{color:#ff7180}
.cell .miss{color:#8b93a3}
.tag{font-size:10.5px;border-radius:4px;padding:0 6px;line-height:16px;display:inline-block}
.tag.two{background:#c8324a;color:#fff}
.tag.one{background:#2c4a7c;color:#cfe0ff}
.tag.zero{background:#242832;color:#8a91a0}
.note{font-size:11px;color:#666d7d;margin-top:14px;line-height:1.75}
</style>
</head>
<body><div class="wrap">
<h1>六肖 · 两期一组统计</h1>
<div class="sub" id="sub"></div>

<div class="card">
  <div style="font-size:12px;color:#767d8d">固定六肖</div>
  <div class="combo" id="combo"></div>
  <div style="margin-top:14px">
    <div class="big" id="rate"></div>
    <div style="font-size:12px;color:#767d8d;margin-top:2px" id="line"></div>
  </div>
  <div class="grid3">
    <div class="kv"><div class="k">双中</div><div class="v" id="k2"></div><div class="p" id="k2p"></div></div>
    <div class="kv"><div class="k">中一期</div><div class="v" id="k1"></div><div class="p" id="k1p"></div></div>
    <div class="kv"><div class="k">两期全空</div><div class="v" id="k0"></div><div class="p" id="k0p"></div></div>
  </div>
</div>

<div class="card">
  <div style="font-size:12px;color:#767d8d;margin-bottom:8px">分年命中率（两组口径）</div>
  <div class="bars" id="bars"></div>
</div>

<div class="card">
  <div style="font-size:12px;color:#767d8d;margin-bottom:6px">连续与间隔</div>
  <div class="grid3">
    <div class="kv"><div class="k">最长连空</div><div class="v" id="mz"></div></div>
    <div class="kv"><div class="k">最长连续有中</div><div class="v" id="ma"></div></div>
    <div class="kv"><div class="k">空组平均间隔</div><div class="v" id="ga"></div></div>
  </div>
  <div class="note" style="margin-top:10px" id="gapnote"></div>
</div>

<div class="tabs" id="tabs"></div>
<div class="pgrid" id="pgrid"></div>
<div class="note" id="note"></div>
<div class="note">口径：2020-03-07 至 2026-11-29 共 2448 期，按开奖顺序连续两期一组，共 1224 组；其中 3 组跨年（12-31 + 次年 01-01），按起始年归属。命中＝该组两期里特肖落在六肖内。</div>
</div>
<script>
const D = __DATA__;
document.getElementById('sub').textContent = '全量 '+ (D.G*2) +' 期按两期一组 · 共 '+D.G+' 组 · 六肖（龙 兔 虎 牛 鼠 羊）';
document.getElementById('combo').innerHTML = ['龙','兔','虎','牛','鼠','羊'].map(c=>'<span class="chip">'+c+'</span>').join('');
document.getElementById('rate').innerHTML = D.rate.toFixed(2)+'<span>%</span>';
document.getElementById('line').textContent = '至少中一期 '+D.anyc+' / '+D.G+' 组';
const f=x=>(x/D.G*100).toFixed(1)+'%';
document.getElementById('k2').textContent=D.two; document.getElementById('k2p').textContent=f(D.two);
document.getElementById('k1').textContent=D.one; document.getElementById('k1p').textContent=f(D.one);
document.getElementById('k0').textContent=D.zero; document.getElementById('k0p').textContent=f(D.zero);
document.getElementById('mz').textContent=D.maxZero+' 组';
document.getElementById('ma').textContent=D.maxAny+' 组';
document.getElementById('ga').textContent=D.gapAvg.toFixed(1)+' 组';
document.getElementById('gapnote').textContent='空组平均每 '+D.gapAvg.toFixed(1)+' 组出现一次，最长间隔 '+D.gapMax+' 组；最长连续双中 '+D.maxTwo+' 组。';

const ys=Object.keys(D.years).sort();
document.getElementById('bars').innerHTML = ys.map(y=>{
  const v=D.years[y]; const w=(v.r/100*100).toFixed(1);
  return '<div class="bar"><span class="y">'+y+'</span><span class="track"><span class="fill" style="width:'+w+'%"></span></span>'+
    '<span class="val">'+v.r.toFixed(1)+'% ('+v.any+'/'+v.t+')</span></div>';
}).join('');

const tabs=document.getElementById('tabs');
const yl=ys.slice().reverse();
tabs.innerHTML = yl.map((y,i)=>'<div class="tab'+(i===0?' on':'')+'" data-y="'+y+'">'+y+' 年</div>').join('');
function tag(k){ return k===2?'<span class="tag two">双中</span>':(k===1?'<span class="tag one">中一</span>':'<span class="tag zero">全空</span>'); }
function render(y){
  const arr=D.data[y].slice().reverse();
  document.getElementById('pgrid').innerHTML = arr.map(x=>{
    const cls = x.k===2?'two':(x.k===1?'one':'zero');
    return '<div class="cell '+cls+'">'+
      '<div class="hd"><span>'+x.p1+'-'+x.p2+' 期</span><span>'+x.d1.slice(0,3)+x.d1.slice(3)+'/'+x.d2.slice(3)+'</span></div>'+
      '<div class="row"><span class="'+(x.o1?'hit':'miss')+'"><b>'+x.n1+'</b> '+x.z1+(x.o1?' ✓':' ×')+'</span>'+
      '<span class="'+(x.o2?'hit':'miss')+'"><b>'+x.n2+'</b> '+x.z2+(x.o2?' ✓':' ×')+'</span></div>'+
      '<div style="margin-top:4px">'+tag(x.k)+'</div></div>';
  }).join('');
  const v=D.years[y];
  document.getElementById('note').textContent = y+' 年：'+v.t+' 组，至少中一期 '+v.any+' 组 = '+v.r.toFixed(1)+'%，双中 '+v.two+' 组，全空 '+v.zero+' 组，当年最长连空 '+v.maxzero+' 组。';
}
tabs.addEventListener('click',e=>{
  const el=e.target.closest('.tab'); if(!el) return;
  [...tabs.children].forEach(c=>c.classList.remove('on'));
  el.classList.add('on'); render(el.dataset.y);
});
render(yl[0]);
</script>
</body></html>"""
html=html.replace("__DATA__", json.dumps(payload,ensure_ascii=False))
open("六肖两期统计.html","w",encoding="utf-8").write(html)
print("written",len(html))
