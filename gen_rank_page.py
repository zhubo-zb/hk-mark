import json, itertools, numpy as np
rows=json.load(open("ao_all.json")); rows.sort(key=lambda r:(int(r["year"]),int(r["period"])))
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]; zi={z:i for i,z in enumerate(ALL)}
zs=np.array([zi[r["numberList"][6]["shengXiao"]] for r in rows]); n=len(zs)
yr=np.array([int(r["year"]) for r in rows])
pa=np.arange(0,n-1,2); pb=pa+1; yra=yr[pa]
combos=list(itertools.combinations(ALL,6)); C=len(combos)
ok=np.zeros((C,n),bool)
for i,c in enumerate(combos):
    m=np.zeros(12,bool); m[[zi[z] for z in c]]=True; ok[i]=m[zs]
grp=ok[:,pa]|ok[:,pb]
years=sorted(set(yra.tolist()))
tot=grp.mean(axis=1)
yrrate=np.stack([grp[:,yra==y].mean(axis=1) for y in years],axis=1)
miny=yrrate.min(axis=1); std=yrrate.std(axis=1)
last3=grp[:,np.isin(yra,[2024,2025,2026])].mean(axis=1)
last500=grp[:,-250:].mean(axis=1)
y26=grp[:,yra==2026].mean(axis=1)

def topn(score,k=5):
    idx=np.argsort(-score)[:k]
    return [{"c":list(combos[i]),"v":round(float(score[i])*100,2),"tot":round(float(tot[i])*100,2),
             "miny":round(float(miny[i])*100,2),"std":round(float(std[i])*100,2)} for i in idx]

_vol=topn(-std)
for _x in _vol: _x["v"]=_x["std"]
ranks=[
 {"name":"全样本命中最高","desc":"六年一起算，谁最高","list":topn(tot)},
 {"name":"最差年最高（抗跌）","desc":"先看最烂那一年有多烂","list":topn(miny)},
 {"name":"年度波动最小","desc":"年度标准差，数字越小越平","list":_vol},
 {"name":"近三年最高","desc":"2024–2026 三年度","list":topn(last3)},
 {"name":"近 500 期最高","desc":"最近约两年半","list":topn(last500)},
 {"name":"2026 当年最高","desc":"只看今年 166 组","list":topn(y26)},
]
idx=np.argsort(-tot)[:100]
cnt=[0]*12
for i in idx:
    for z in combos[i]: cnt[zi[z]]+=1
core=sorted([{"z":z,"c":c} for z,c in zip(ALL,cnt)], key=lambda x:-x["c"])

ylist=[]
for j,y in enumerate(years):
    i=int(np.argmax(yrrate[:,j]))
    ylist.append({"y":y,"c":list(combos[i]),"cur":round(float(yrrate[i,j])*100,1),"all":round(float(tot[i])*100,1)})

oos=json.load(open("combo_oos.json"))
payload={"ranks":ranks,"core":core,"years":ylist,"oos":oos,"G":len(pa),"n":n}

html = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>六年组合榜</title>
<style>
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body{margin:0;padding:14px 12px 40px;background:#0f1116;color:#e8eaf0;line-height:1.5;
 font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}
.wrap{max-width:880px;margin:0 auto}
h1{font-size:17px;margin:0 0 4px;font-weight:600}
.sub{font-size:12px;color:#7d8494;margin-bottom:12px}
.card{background:#171a21;border:1px solid #232833;border-radius:12px;padding:13px;margin-bottom:11px}
.ttl{font-size:13px;font-weight:600;margin-bottom:2px}
.desc{font-size:11px;color:#767d8d;margin-bottom:8px}
.row{display:flex;align-items:center;gap:8px;padding:6px 0;border-bottom:1px solid #1c212b}
.row:last-child{border-bottom:0}
.rk{width:18px;font-size:11px;color:#6f7686;flex:none}
.cmb{display:flex;gap:3px;flex-wrap:wrap;flex:1;min-width:0}
.z{background:#1f2a3d;color:#8fb6ff;border-radius:5px;padding:1px 5px;font-size:12px;font-weight:600}
.v{font-size:13px;font-weight:600;color:#ff6b7a;flex:none;font-variant-numeric:tabular-nums}
.v2{font-size:10.5px;color:#767d8d;flex:none;width:66px;text-align:right;font-variant-numeric:tabular-nums}
.bar{display:flex;align-items:center;gap:8px;margin:5px 0;font-size:12px}
.bar .y{width:26px;color:#8a91a0;flex:none}
.bar .track{flex:1;height:14px;background:#12151b;border-radius:4px;overflow:hidden;min-width:0}
.bar .fill{display:block;height:100%;background:linear-gradient(90deg,#2b4368,#5b8def);border-radius:4px}
.bar .val{width:44px;text-align:right;color:#c3c9d6;flex:none;font-size:11px}
table{width:100%;border-collapse:collapse;font-size:12px}
th,td{padding:6px 3px;border-bottom:1px solid #1c212b;text-align:left}
th{color:#767d8d;font-weight:400;font-size:10.5px}
td.n{font-variant-numeric:tabular-nums}
.good{color:#ff6b7a}.bad{color:#7f8798}
.note{font-size:11px;color:#666d7d;margin-top:10px;line-height:1.75}
.hl{color:#ffd479}
</style></head><body><div class="wrap">
<h1>六年组合榜</h1>
<div class="sub" id="sub"></div>
<div id="ranks"></div>

<div class="card">
  <div class="ttl">高分组合里谁最常出现</div>
  <div class="desc">全样本 Top100 组合，每个肖被选中的次数</div>
  <div id="core"></div>
  <div class="note">兔 85%、鼠 79%、龙 66% 是高分组合的骨架；鸡只有 7%，是六年里最该被排除的肖。</div>
</div>

<div class="card">
  <div class="ttl">各年自己的最优六肖</div>
  <div class="desc">每年单独挑最高的那组，看它们有多不一样</div>
  <table><thead><tr><th>年</th><th>当年最优</th><th>当年</th><th>全样本</th><th>差</th></tr></thead>
  <tbody id="ytb"></tbody></table>
  <div class="note">七年的最优组合互不相同，2022 年是牛虎蛇羊猴鸡，2026 年是鼠虎兔蛇马猪，几乎不重叠。每年最优都比它自己的长期水平高 6–11 个点——这是挑最大值造成的，不是规律。</div>
</div>

<div class="card">
  <div class="ttl">真刀真枪的样本外</div>
  <div class="desc">每年只用之前的数据挑组合，再去押下一年</div>
  <table><thead><tr><th>押的年份</th><th>选出的组合</th><th>训练期</th><th>实际</th></tr></thead>
  <tbody id="otb"></tbody></table>
  <div class="note" id="onote"></div>
</div>

<div class="note" id="concl"></div>
</div>
<script>
const D=__DATA__;
document.getElementById('sub').textContent='2020-03-07 至 2026-11-29 · '+D.n+' 期按两期一组共 '+D.G+' 组 · 924 个固定六肖组合';
document.getElementById('ranks').innerHTML=D.ranks.map(r=>
 '<div class="card"><div class="ttl">'+r.name+'</div><div class="desc">'+r.desc+'</div>'+
 r.list.map((x,i)=>'<div class="row"><span class="rk">'+(i+1)+'</span><span class="cmb">'+
   x.c.map(z=>'<span class="z">'+z+'</span>').join('')+'</span>'+
   '<span class="v">'+(r.name.indexOf('波动')>=0?'±':'')+x.v.toFixed(2)+'%</span><span class="v2">全'+x.tot.toFixed(1)+' 差'+x.miny.toFixed(1)+'</span></div>').join('')+
 '</div>').join('');
document.getElementById('core').innerHTML=D.core.map(x=>
 '<div class="bar"><span class="y">'+x.z+'</span><span class="track"><span class="fill" style="width:'+x.c+'%"></span></span>'+
 '<span class="val">'+x.c+'%</span></div>').join('');
document.getElementById('ytb').innerHTML=D.years.map(y=>
 '<tr><td>'+y.y+'</td><td>'+y.c.join('')+'</td><td class="n good">'+y.cur.toFixed(1)+'%</td>'+
 '<td class="n bad">'+y.all.toFixed(1)+'%</td><td class="n">+'+(y.cur-y.all).toFixed(1)+'</td></tr>').join('');
document.getElementById('otb').innerHTML=D.oos.oos_all.map(x=>
 '<tr><td>'+x.y+'</td><td>'+x.combo+'</td><td class="n">'+x.train.toFixed(1)+'%</td>'+
 '<td class="n '+(x.test>=77?'good':'bad')+'">'+x.test.toFixed(1)+'%</td></tr>').join('');
document.getElementById('onote').textContent='六年样本外合并 '+D.oos.oos_all_rate.toFixed(2)+'%，而直接用全样本最优那组（'+D.oos.fixed_combo+'）是 '+D.oos.fixed_rate.toFixed(2)+'%。也就是说：辛苦滚动挑组合，反而不如一开始就定死。';
document.getElementById('concl').textContent='六年数据能挑出几十套「看着很漂亮」的组合，但它们的漂亮来自挑最大值：同一批数据里，全样本最高 77.70%，各年前视最优平均 83% 以上，而真正押下一年只有 74.88%。组合之间的差别主要来自「含不含兔、鼠、龙」，跟走势无关。';
</script></body></html>"""
html=html.replace("__DATA__", json.dumps(payload,ensure_ascii=False))
open("六年组合榜.html","w",encoding="utf-8").write(html)
print("written",len(html))
