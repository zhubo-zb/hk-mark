import json
import numpy as np
from collections import Counter
from scipy.stats import chi2_contingency
rows=json.load(open("ao_all.json")); rows.sort(key=lambda r:(int(r["year"]),int(r["period"])))
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]; zi={z:i for i,z in enumerate(ALL)}
zs=np.array([zi[r["numberList"][6]["shengXiao"]] for r in rows]); n=len(zs)
pa=np.arange(0,n-1,2); pb=pa+1; G=len(pa)
d=(zs[1:]-zs[:-1])%12; span=np.minimum(d,12-d)
cs=Counter(span.tolist()); tot=len(span)
dist=[{"k":k,"cnt":cs[k],"pct":round(cs[k]/tot*100,2),"theo":round([1,2,2,2,2,2,1][k]/12*100,2)} for k in range(7)]

def eval_set(lo,hi):
    ok=np.zeros(n,bool)
    for i in range(1,n):
        c=int(zs[i-1]); s=set()
        for k in range(lo,hi+1): s.add((c+k)%12); s.add((c-k)%12)
        ok[i]=zs[i] in s
    return round(ok[1:].mean()*100,2), round((ok[pa]|ok[pb]).mean()*100,2)

INTERVALS=[(0,0),(1,1),(0,1),(1,2),(0,2),(1,3),(2,3),(0,3),(1,4),(2,4),(0,4),(1,5)]
tbl=[]
for lo,hi in INTERVALS:
    cnt=len({(0+k)%12 for k in range(lo,hi+1)}|{(0-k)%12 for k in range(lo,hi+1)})
    s,t=eval_set(lo,hi); tbl.append({"lo":lo,"hi":hi,"n":cnt,"s":s,"t":t})

tr=np.zeros((7,7),int)
for i in range(len(span)-1): tr[span[i],span[i+1]]+=1
chi2,pv,_,_=chi2_contingency(tr[tr.sum(axis=1)>0])

last=int(zs[-1])
conv=[]
for k in range(7):
    mem=sorted({(last+k)%12,(last-k)%12})
    conv.append({"k":k,"z":"、".join(ALL[m] for m in mem)})

recent=[]
for i in range(max(1,n-70),n):
    dd=int((zs[i]-zs[i-1])%12); s=int(min(dd,12-dd))
    recent.append({"p":rows[i]["period"],"d":rows[i]["lotteryDate"][5:],"n":rows[i]["numberList"][6]["number"],
                   "z":ALL[zs[i]],"prev":ALL[zs[i-1]],"s":s,"dir":("+" if dd<=6 else "-")+str(min(dd,12-dd)) if dd!=0 else "0"})
recent.reverse()

payload={"last":{"p":rows[-1]["period"],"d":rows[-1]["lotteryDate"],"n":rows[-1]["numberList"][6]["number"],"z":ALL[last]},
         "dist":dist,"tbl":tbl,"conv":conv,"recent":recent,
         "chi2":round(chi2,1),"p":round(pv,3),"n":n,
         "base6":77.70,"base7":85.05}

html = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>生肖跨度</title>
<style>
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body{margin:0;padding:14px 12px 40px;background:#0f1116;color:#e8eaf0;line-height:1.5;
 font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}
.wrap{max-width:880px;margin:0 auto}
h1{font-size:17px;margin:0 0 4px;font-weight:600}
.sub{font-size:12px;color:#7d8494;margin-bottom:12px}
.card{background:#171a21;border:1px solid #232833;border-radius:12px;padding:14px;margin-bottom:12px}
.ttl{font-size:12px;color:#767d8d;margin-bottom:9px}
.conv{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:7px}
.cv{background:#12151b;border-radius:8px;padding:8px 10px;display:flex;justify-content:space-between;align-items:center;gap:6px}
.cv b{color:#8fb6ff;font-size:12px;font-weight:600;flex:none}
.cv span{font-size:13px;text-align:right}
.bar{display:flex;align-items:center;gap:8px;margin:6px 0;font-size:12px}
.bar .y{width:52px;color:#8a91a0;flex:none}
.bar .track{flex:1;height:15px;background:#12151b;border-radius:5px;overflow:hidden;min-width:0}
.bar .fill{display:block;height:100%;border-radius:5px;background:linear-gradient(90deg,#2f4a7a,#5b8def)}
.bar .val{width:112px;text-align:right;color:#c3c9d6;flex:none;white-space:nowrap;font-size:11.5px}
table{width:100%;border-collapse:collapse;font-size:12.5px}
th,td{padding:7px 4px;text-align:left;border-bottom:1px solid #1e232d}
th{color:#767d8d;font-weight:400;font-size:11px}
td.n{font-variant-numeric:tabular-nums}
.hi{color:#ff6b7a;font-weight:600}
.lo{color:#8a91a0}
.rgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(76px,1fr));gap:6px}
.rc{background:#171a21;border:1px solid #232833;border-radius:8px;padding:6px 4px;text-align:center}
.rc .pp{font-size:10px;color:#6f7686}
.rc .zz{font-size:13px;font-weight:600;margin:1px 0}
.rc .ss{font-size:10.5px;color:#8fb6ff}
.rc.s0 .ss,.rc.s6 .ss{color:#c9a0ff}
.note{font-size:11px;color:#666d7d;margin-top:12px;line-height:1.75}
</style></head><body><div class="wrap">
<h1>生肖跨度</h1>
<div class="sub" id="sub"></div>

<div class="card">
  <div class="ttl" id="cttl"></div>
  <div class="conv" id="conv"></div>
  <div class="note">跨度＝两期特肖在生肖环上的最短距离（0–6）。跨度 0 只有自己，跨度 6 只有对面那个肖，跨度 1–5 各含两个肖。</div>
</div>

<div class="card">
  <div class="ttl">跨度分布（全样本，括号内为按肖数比例的理论值）</div>
  <div id="dist"></div>
</div>

<div class="card">
  <div class="ttl">按跨度选肖的实测命中（以上一期特肖为中心）</div>
  <table><thead><tr><th>跨度区间</th><th>肖数</th><th>单期</th><th>两期</th></tr></thead>
  <tbody id="tb"></tbody></table>
  <div class="note" id="cmp"></div>
</div>

<div class="card">
  <div class="ttl">最近 70 期跨度</div>
  <div class="rgrid" id="recent"></div>
</div>

<div class="note" id="concl"></div>
</div>
<script>
const D=__DATA__;
document.getElementById('sub').textContent='最新 '+D.last.p+' 期 '+D.last.d+' 特 '+D.last.n+' '+D.last.z+' · 全样本 '+D.n+' 期';
document.getElementById('cttl').textContent='以 '+D.last.z+' 为中心，各跨度对应的肖';
document.getElementById('conv').innerHTML=D.conv.map(c=>'<div class="cv"><b>跨度'+c.k+'</b><span>'+c.z+'</span></div>').join('');
document.getElementById('dist').innerHTML=D.dist.map(x=>
 '<div class="bar"><span class="y">跨度'+x.k+'</span><span class="track"><span class="fill" style="width:'+(x.pct/20*100)+'%"></span></span>'+
 '<span class="val">'+x.pct.toFixed(2)+'% ('+x.theo.toFixed(2)+'%)</span></div>').join('');
document.getElementById('tb').innerHTML=D.tbl.map(t=>
 '<tr><td>跨度 '+t.lo+'-'+t.hi+'</td><td class="n">'+t.n+'</td><td class="n '+(t.s>53?'hi':'lo')+'">'+t.s.toFixed(2)+'%</td>'+
 '<td class="n '+(t.t>78?'hi':'lo')+'">'+t.t.toFixed(2)+'%</td></tr>').join('');
document.getElementById('cmp').textContent='对照：固定六肖最优 单期 51.84% / 两期 77.70%；固定七肖 单期 58.99% / 两期 85.05%。跨度法做 6 肖（1-3 或 2-4）两期只有 74–76%，低于固定六肖。';
document.getElementById('recent').innerHTML=D.recent.map(x=>
 '<div class="rc s'+x.s+'"><div class="pp">'+x.p+'期</div><div class="zz">'+x.n+' '+x.z+'</div><div class="ss">跨'+x.s+'</div></div>').join('');
document.getElementById('concl').textContent='结论：跨度分布基本等于「该跨度含几个肖 ÷ 12」的理论值，没有明显偏向；跨度和下一跨度之间的卡方 χ²='+D.chi2+'（p='+D.p+'），无记忆。所以「上期是什么跨度、下期就押哪几个跨度」这条路走不通，跨度只能当作把肖按圆形排布的说法，不构成独立信号。';
</script></body></html>"""
html=html.replace("__DATA__", json.dumps(payload,ensure_ascii=False))
open("生肖跨度.html","w",encoding="utf-8").write(html)
print("written",len(html),"chi2",round(chi2,1),"p",round(pv,3))
