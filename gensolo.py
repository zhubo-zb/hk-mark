# -*- coding: utf-8 -*-
import math
# 数据
rows=[(6,1171,2248,24/49*100,24),(7,1363,2248,28/49*100,28),(8,1549,2248,32/49*100,32),
      (9,1730,2248,36/49*100,36),(10,1921,2248,40/49*100,40),(11,2085,2248,44/49*100,44)]
yrd=[(2020,64,89),(2021,280,365),(2022,274,365),(2023,268,365),(2024,276,366),(2025,302,365),(2026,266,333)]

# 折线：实测 vs 理论
X0,Y0,W,H=40,150,300,120
lo,hi=45.0,95.0
def yy(v): return Y0-(v-lo)/(hi-lo)*H
s=['<svg viewBox="0 0 360 195" style="width:100%;height:auto">']
for gy in [50,60,70,80,90]:
    y=yy(gy); s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#1e232d" stroke-width="1"/>'%(X0,y,X0+W,y))
    s.append('<text x="%d" y="%.1f" text-anchor="end" fill="#4d5462" font-size="8">%d%%</text>'%(X0-4,y+3,gy))
def px(i): return X0+W*i/(len(rows)-1)
pr=[(px(i),yy(r[1]/r[2]*100)) for i,r in enumerate(rows)]
pt=[(px(i),yy(r[3])) for i,r in enumerate(rows)]
s.append('<polyline points="%s" fill="none" stroke="#5f6675" stroke-width="1.4" stroke-dasharray="4 3"/>'%" ".join("%.1f,%.1f"%p for p in pt))
s.append('<polyline points="%s" fill="none" stroke="#58d68d" stroke-width="2"/>'%" ".join("%.1f,%.1f"%p for p in pr))
for i,r in enumerate(rows):
    x,yx=pr[i]; x2,yt=pt[i]
    s.append('<circle cx="%.1f" cy="%.1f" r="3" fill="#58d68d"/>'%(x,yx))
    s.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#58d68d" font-size="8.5" font-weight="700">%.1f</text>'%(x,yx-7,r[1]/r[2]*100))
    s.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#6f7686" font-size="8">%d肖</text>'%(x,Y0+12,r[0]))
    s.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#5f6675" font-size="7">%d号</text>'%(x,Y0+22,r[4]))
s.append('<text x="%d" y="%.1f" fill="#58d68d" font-size="8">实测</text>'%(X0+6,yy(93)))
s.append('<text x="%d" y="%.1f" fill="#5f6675" font-size="8">理论</text>'%(X0+40,yy(93)))
s.append('</svg>')
line="".join(s)

# 三组柱
grp=[("全量每期都押",1730,2248,"#8a93a6"),("上期6肖中了",434,573,"#4a9eda"),("上期6肖没中",444,551,"#58d68d")]
X0b,Y0b,Wb,Hb=40,148,290,116
lo2,hi2=68.0,86.0
def yy2(v): return Y0b-(v-lo2)/(hi2-lo2)*Hb
g=['<svg viewBox="0 0 360 190" style="width:100%;height:auto">']
for gy in [70,75,80,85]:
    y=yy2(gy); g.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#1e232d" stroke-width="1"/>'%(X0b,y,X0b+Wb,y))
    g.append('<text x="%d" y="%.1f" text-anchor="end" fill="#4d5462" font-size="8">%d%%</text>'%(X0b-4,y+3,gy))
for i,(nm,c,t,col) in enumerate(grp):
    v=c/t*100; x=X0b+Wb/3*i+22; w=Wb/3-44
    g.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="4" fill="%s" opacity=".9"/>'%(x,yy2(v),w,Y0b-yy2(v),col))
    g.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="%s" font-size="11" font-weight="800">%.2f%%</text>'%(x+w/2,yy2(v)-6,col,v))
    g.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#8a93a6" font-size="8">%s</text>'%(x+w/2,Y0b+13,nm))
    g.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#5f6675" font-size="7">%d/%d</text>'%(x+w/2,Y0b+23,c,t))
g.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#e0b341" stroke-width="1" stroke-dasharray="3 2"/>'%(X0b,yy2(76.96),X0b+Wb,yy2(76.96)))
g.append('</svg>')
gbars="".join(g)

CSS="""
*{box-sizing:border-box}
body{margin:0;padding:14px 11px 40px;background:#0f1116;color:#e8eaf0;line-height:1.5;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}
.wrap{max-width:760px;margin:0 auto}h1{font-size:17px;margin:0 0 3px}
.sub{font-size:12px;color:#7d8494;margin-bottom:12px}
.hero{background:linear-gradient(135deg,#1d2119,#161a20);border:1px solid #3a3524;border-radius:14px;padding:15px;margin-bottom:11px;text-align:center}
.hero .n{font-size:34px;font-weight:800;color:#e0b341;font-variant-numeric:tabular-nums;letter-spacing:-1.4px;line-height:1.05}
.hero .t{font-size:11px;color:#a89a6f;margin-top:3px}
.hero .k{display:flex;gap:5px;margin-top:10px}
.hero .k div{flex:1;background:#12161b;border-radius:8px;padding:8px 2px}
.hero .k b{display:block;font-size:13px;font-variant-numeric:tabular-nums}
.hero .k span{font-size:8.5px;color:#6f7686}
.card{background:#171a21;border:1px solid #232833;border-radius:12px;padding:12px;margin-bottom:10px}
.ttl{font-size:13px;font-weight:600;margin-bottom:4px}
.desc{font-size:10.5px;color:#767d8d;margin-bottom:8px}
table{width:100%;border-collapse:collapse;font-size:10.5px}
th,td{padding:5px 3px;border-bottom:1px solid #1c2029;text-align:center}
th{color:#7d8494;font-weight:500;font-size:9px}
td.l{text-align:left;color:#c9d0dd}td.v{font-weight:700;font-variant-numeric:tabular-nums;text-align:right}
.note{font-size:10px;color:#6b7280;margin-top:8px;line-height:1.75}
.key{background:#12161b;border-radius:8px;padding:10px;font-size:11.5px;line-height:1.9;color:#c9d0dd}
"""

BODY="""
<div class="wrap">
<h1>9 肖是单独打，还是配 6 肖？</h1>
<div class="sub">直接回答：算法独立，但 80.58% 有前提</div>

<div class="hero">
<div class="n">76.96%</div>
<div class="t">单独押 9 肖 · 每期都押 · 1730/2248</div>
<div class="k">
<div><b>76.96%</b><span>全量无条件</span></div>
<div><b>75.74%</b><span>上期6肖中了</span></div>
<div><b>80.58%</b><span>上期6肖没中</span></div>
<div><b>+3.49</b><span>超理论</span></div>
</div>
</div>

<div class="card">
<div class="ttl">一、结论先说</div>
<div class="key">
<b style="color:#58d68d">9 肖本身不依赖第 1 期</b>，每一期都能独立算出来、独立下注。<br><br>
但 <b style="color:#e0b341">80.58% 不是"随便哪天押 9 肖"的数字</b>。<br>
每期都押，实际是 <b>76.96%</b>。<br><br>
80.58% 只发生在<b>上一期 6 肖失手</b>的那 551 期上。
</div>
</div>

<div class="card">
<div class="ttl">二、三组直接对比</div>
<div class="desc">同样押 9 肖、同样 36 号</div>
@@GRP@@
<div class="note">灰柱 = 每期都押；蓝柱 = 上一期 6 肖中了；绿柱 = 上一期 6 肖没中。<br>
黄虚线是全量 76.96%。<br>
<b style="color:#e0b341">绿柱比灰柱只高 3.62 点，而且 p = 0.0498，卡在显著线边上</b> —— 不能说铁律，只能说有倾向。</div>
</div>

<div class="card">
<div class="ttl">三、冷肖效应到底有多硬</div>
<div class="desc">每个肖数，实测 vs 理论（虚线）</div>
@@LINE@@
<div class="note">绿线整条压在灰虚线之上，<b>每个肖数都高出 3 点左右</b>，不随肖数变化。<br>
这就是冷肖效应的真身：不是某个档位的巧合，是全区间稳定上移。</div>
</div>

<div class="card">
<div class="ttl">四、逐档明细</div>
<table>
<tr><th style="text-align:left">押</th><th>号码</th><th>中/总</th><th>实测</th><th>理论</th><th>超额</th></tr>
@@ROWS@@
</table>
<div class="note">9 肖 76.96% vs 理论 73.47%，z = 3.75，p = 0.00018 —— <b style="color:#58d68d">这个是真的，不是运气</b>。<br>
但要注意：9 肖要到 80 需要 39.2 号，36 号到不了。76.96 就是 36 号的天花板附近。</div>
</div>

<div class="card">
<div class="ttl">五、单押 9 肖 分年</div>
<table>
<tr><th style="text-align:left">年</th><th>中/总</th><th>命中率</th></tr>
@@YR@@
</table>
<div class="note">只有 2025 年过了 80（82.74%）。2023 只有 73.42%，低于理论值 —— 说明冷肖效应有年份波动。</div>
</div>

<div class="card">
<div class="ttl">六、怎么用</div>
<div class="key">
<b style="color:#58d68d">推荐用法</b>：<br>
上一期 6 肖没中 → 这一期加码到 9 肖（历史 80.58%）。<br>
上一期 6 肖中了 → 这一期还是 6 肖（52.45% 那个底），别加。<br><br>
<b style="color:#6f7686">不推荐</b>：不管上期结果一味押 9 肖。那样只有 76.96%，多花 12 个号，不如把号省下来。
</div>
<div class="note">9 肖单押最长连败 4 期（2248 期里只出现 2 次）。连败分布：1 连 ×317、2 连 ×74、3 连 ×15、4 连 ×2。</div>
</div>
</div></body></html>
"""

def pct(a,b): return a/b*100.0
rowh=""
for n,c,t,th,nm in rows:
    v=pct(c,t); ex=v-th
    col="#58d68d" if ex>2.5 else ("#e0b341" if ex>1 else "#8a93a6")
    rowh+='<tr><td class="l">%d 肖</td><td>%d</td><td>%d/%d</td><td class="v" style="color:%s">%.2f%%</td><td class="v" style="color:#6f7686">%.2f%%</td><td class="v" style="color:%s">%+.2f</td></tr>'%(n,nm,c,t,col,v,th,col,ex)
yrh=""
for y,c,t in yrd:
    v=pct(c,t); col="#58d68d" if v>=80 else ("#e0b341" if v>=75 else "#ff6b7a")
    yrh+='<tr><td class="l">%d</td><td>%d/%d</td><td class="v" style="color:%s">%.2f%%</td></tr>'%(y,c,t,col,v)

html=('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
      '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
      '<title>单押九肖</title><style>'+CSS+'</style></head><body>'+BODY)
html=html.replace("@@GRP@@",gbars).replace("@@LINE@@",line).replace("@@ROWS@@",rowh).replace("@@YR@@",yrh)
open("单押九肖.html","w",encoding="utf-8").write(html)
print("ok",len(html),"unrep","@@" in html)
