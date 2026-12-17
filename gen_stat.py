# -*- coding: utf-8 -*-
import json
from collections import defaultdict
d=json.load(open("d86b.json")); m=json.load(open("d86bmeta.json")); mo=json.load(open("mo.json"))
n=len(d); ok=sum(1 for x in d if x["ok"])
both=sum(1 for x in d if x["h1"] and x["h2"]); o1=sum(1 for x in d if x["h1"] and not x["h2"])
o2=sum(1 for x in d if not x["h1"] and x["h2"]); nn=n-both-o1-o2
A=[x for x in d if x["h1"]]; B=[x for x in d if not x["h1"]]
a2=sum(1 for x in A if x["h2"]); b2=sum(1 for x in B if x["h2"])
yrrows=""
for y in sorted(m["yr"]):
    t,c=m["yr"][y]; w=c/t*100
    col="#58d68d" if w>=86 else ("#e0b341" if w>=80 else "#ff6b7a")
    yrrows+='<tr><td class="l">%s</td><td>%d/%d</td><td class="v" style="color:%s">%.2f%%</td><td class="bar"><span style="width:%.0f%%;background:%s"></span></td></tr>'%(y,c,t,col,w,(w-72)/20*100,col)
# 滚动
segs=[(0,200),(200,400),(400,600),(600,800),(800,1000),(1000,n)]
srow=""
for s,e in segs:
    seg=d[s:e]; k=sum(1 for x in seg if x["ok"])
    srow+='<tr><td class="l">%d–%d 组</td><td style="font-size:9px;color:#767d8d">%s</td><td class="v">%.2f%%</td></tr>'%(
        s+1,e,seg[0]["r1"][:7]+" ~ "+seg[-1]["r2"][:7],k/len(seg)*100)
# 月度分布
H=mo["hist"]; tot_m=sum(H.values())
hrow=""
lbl={"100%":"100%","90-99%":"90–99%","80-89%":"80–89%","70-79%":"70–79%","60-69%":"60–69"}
colr={"100%":"#58d68d","90-99%":"#6fc78a","80-89%":"#e0b341","70-79%":"#e08a41","60-69%":"#ff6b7a"}
for k in ["100%","90-99%","80-89%","70-79%","60-69%"]:
    v=H[k]
    hrow+='<div class="hb"><span class="hl2">%s</span><span class="hf"><i style="width:%.1f%%;background:%s"></i></span><span class="hn">%d 个月</span></div>'%(
        lbl[k],v/tot_m*100,colr[k],v)
# 最差/最好
mo_items=sorted(mo["mo"].items(), key=lambda kv:kv[1][1]/kv[1][0])
worst="".join('<tr><td class="l">%s</td><td>%d/%d</td><td class="v" style="color:#ff6b7a">%.1f%%</td></tr>'%(k,v[1],v[0],v[1]/v[0]*100) for k,v in mo_items[:8])
best="".join('<tr><td class="l">%s</td><td>%d/%d</td><td class="v" style="color:#58d68d">%.1f%%</td></tr>'%(k,v[1],v[0],v[1]/v[0]*100) for k,v in mo_items[-6:][::-1])
# 连中连败
def neg_runs():
    r=[];c=0
    for x in d:
        if not x["ok"]: c+=1
        else:
            if c: r.append(c)
            c=0
    if c: r.append(c)
    return r
nr=neg_runs()
from collections import Counter
c3=Counter(nr)
beat="  ".join("%d连×%d"%(k,v) for k,v in sorted(c3.items()))

html="""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>具体统计</title>
<style>
*{box-sizing:border-box}body{margin:0;padding:14px 11px 40px;background:#0f1116;color:#e8eaf0;line-height:1.5;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}
.wrap{max-width:900px;margin:0 auto}h1{font-size:17px;margin:0 0 3px}
.sub{font-size:12px;color:#7d8494;margin-bottom:12px}
.hero{background:linear-gradient(135deg,#16281f,#161a20);border:1px solid #24402f;border-radius:14px;padding:15px;margin-bottom:11px;text-align:center}
.hero .n{font-size:32px;font-weight:800;color:#58d68d;font-variant-numeric:tabular-nums;letter-spacing:-1.2px;line-height:1.1}
.hero .t{font-size:11px;color:#8fa3bf;margin-top:3px}
.hero .k{display:flex;gap:5px;margin-top:10px}
.hero .k div{flex:1;background:#12161b;border-radius:8px;padding:8px 2px}
.hero .k b{display:block;font-size:14px;font-variant-numeric:tabular-nums}
.hero .k span{font-size:8.5px;color:#6f7686}
.card{background:#171a21;border:1px solid #232833;border-radius:12px;padding:12px;margin-bottom:10px}
.ttl{font-size:13px;font-weight:600;margin-bottom:6px}
.desc{font-size:10.5px;color:#767d8d;margin-bottom:7px}
table{width:100%;border-collapse:collapse;font-size:10.5px}
th,td{padding:5px 3px;border-bottom:1px solid #1c2029;text-align:center}
th{color:#7d8494;font-weight:500;font-size:9px}
td.l{text-align:left;color:#c9d0dd}td.v{font-weight:700;font-variant-numeric:tabular-nums;text-align:right;width:62px}
td.bar{width:34%;padding-left:6px}td.bar span{display:block;height:5px;border-radius:3px;opacity:.82}
.hb{display:flex;align-items:center;gap:7px;margin-bottom:6px;font-size:10px}
.hb .hl2{width:52px;color:#a8b0be;text-align:right;flex:none}
.hb .hf{flex:1;height:9px;background:#12151b;border-radius:5px;overflow:hidden}
.hb .hf i{display:block;height:100%;border-radius:5px}
.hb .hn{width:50px;color:#8a93a6;font-variant-numeric:tabular-nums;flex:none;font-size:9.5px}
.two{display:flex;gap:7px}
.two>div{flex:1;min-width:0}
.note{font-size:10px;color:#6b7280;margin-top:8px;line-height:1.75}
.big{font-size:11.5px;color:#c9d0dd;line-height:1.85}.big b{color:#ff6b7a}
.pill{display:inline-block;font-size:9px;padding:1px 5px;border-radius:3px;background:#1b2f22;color:#7fd694;margin-left:3px}
</style></head><body><div class="wrap">
<h1>具体统计 · 优化后方案</h1>
<div class="sub">第 1 期换热2·6肖 → 中则冷肖补2 / 不中则换热2补2</div>

<div class="hero">
<div class="n">86.21%</div>
<div class="t">1124 组，中 969，未中 155</div>
<div class="k">
<div><b>42</b><span>最长连中</span></div>
<div><b>3</b><span>最长连败</span></div>
<div><b>7.00</b><span>每期均肖</span></div>
<div><b>74</b><span>覆盖月份</span></div>
</div>
</div>

<div class="card">
<div class="ttl">一、四类分布</div>
<table>
<tr><th style="text-align:left">情况</th><th>组数</th><th>占比</th><th></th></tr>
<tr><td class="l">两期都中</td><td>{{BOTH}}</td><td class="v" style="color:#58d68d">34.61%</td><td class="bar"><span style="width:100%%;background:#58d68d"></span></td></tr>
<tr><td class="l">只第 1 期中</td><td>{{O1}}</td><td class="v">16.37%</td><td class="bar"><span style="width:47%%;background:#3fb8af"></span></td></tr>
<tr><td class="l">只第 2 期中</td><td>{{O2}}</td><td class="v">35.23%</td><td class="bar"><span style="width:100%%;background:#4a9eda"></span></td></tr>
<tr><td class="l">两期都不中</td><td>{{NN}}</td><td class="v" style="color:#ff6b7a">13.79%</td><td class="bar"><span style="width:39%%;background:#ff6b7a"></span></td></tr>
</table>
<div class="note">两期都中占三分之一强。只有 13.79% 的组两期全空。</div>
</div>

<div class="card">
<div class="ttl">二、两条分支的实际表现</div>
<table>
<tr><th style="text-align:left">分支</th><th>组数</th><th>第2期中</th><th>命中率</th></tr>
<tr><td class="l">第 1 期中 → 冷肖+补2（8肖）</td><td>{{NA}}</td><td>{{A2}}</td><td class="v" style="color:#58d68d">{{A2P}}</td></tr>
<tr><td class="l">第 1 期不中 → 换热2+补2（8肖）</td><td>{{NB}}</td><td>{{B2}}</td><td class="v">{{B2P}}</td></tr>
</table>
<div class="note">第 1 期中 573 组（51.0%），第 1 期不中 551 组（49.0%）。<br>
两条分支都是 8 肖 33 号，但"不中时"那条反而略高（71.87% vs 67.89%）——因为第 1 期没中说明冷肖当期不顺，换掉热肖重新排反而对。</div>
</div>

<div class="card">
<div class="ttl">三、分年</div>
<table>
<tr><th style="text-align:left">年</th><th>中/总</th><th>命中率</th><th></th></tr>
{{YR}}
</table>
<div class="note">2020 年只有 45 组（3 月才开始）。2021 之后 6 年全部 82% 以上，2026 年 90.36%。</div>
</div>

<div class="card">
<div class="ttl">四、滚动 200 组（看稳不稳）</div>
<table>
<tr><th style="text-align:left">区间</th><th>时间跨度</th><th>命中率</th></tr>
{{SEG}}
</table>
<div class="note">六个连续窗口：85.00 / 86.00 / 83.50 / 86.50 / 87.50 / 90.32，没有哪一段塌过。</div>
</div>

<div class="card">
<div class="ttl">五、月度分布（74 个月）</div>
{{HIST}}
<div class="note">8 个月做到 100%，26 个月在 90% 以上。低于 80% 的只有 12 个月，占 16%。</div>
</div>

<div class="card">
<div class="ttl">六、最差与最好的月份</div>
<div class="two">
<div><table><tr><th style="text-align:left">最差</th><th>中/总</th><th>率</th></tr>{{WORST}}</table></div>
<div><table><tr><th style="text-align:left">最好</th><th>中/总</th><th>率</th></tr>{{BEST}}</table></div>
</div>
<div class="note">最差是 2020-11 的 60%，但那月只有 15 组。近两年最差月是 2025-05 的 62.5%。</div>
</div>

<div class="card">
<div class="ttl">七、连中 / 连败</div>
<div class="big">
最长连中 <b>42 组</b>（84 期）· 连中段数 131<br>
最长连败 <b>3 组</b>（6 期）· 连败段数 130<br><br>
连败分布：{{BEAT}}
</div>
<div class="note">130 个连败段里，108 个只断 1 组就恢复。断 3 组的只有 3 次（2020-11、2023-06、2026-07）。</div>
</div>
</div></body></html>""" 
html=html.replace("{{BOTH}}",str(both)).replace("{{O1}}",str(o1)).replace("{{O2}}",str(o2)).replace("{{NN}}",str(nn))
html=html.replace("{{NA}}",str(len(A))).replace("{{A2}}",str(a2)).replace("{{A2P}}","%.2f%%"%(a2/len(A)*100))
html=html.replace("{{NB}}",str(len(B))).replace("{{B2}}",str(b2)).replace("{{B2P}}","%.2f%%"%(b2/len(B)*100))
html=html.replace("{{YR}}",yrrows).replace("{{SEG}}",srow).replace("{{HIST}}",hrow).replace("{{WORST}}",worst).replace("{{BEST}}",best).replace("{{BEAT}}",beat)
open("详细统计.html","w",encoding="utf-8").write(html)
print("ok")
