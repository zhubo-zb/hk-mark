# -*- coding: utf-8 -*-
import json
d=json.load(open("h8.json"))
T=d["T"]; rows=d["rows"]
base=d["base"];a1=d["a1"];a2=d["a2"];no=d["no"];hit=d["hit"];hitH=d["hitH"]

PORN={"基础组中":0,"补肖1":1,"补肖2":2,"未中":9}
CN={0:"基础组中",1:"补肖1",2:"补肖2",9:"未中"}
CL={0:"#58d68d",1:"#3fb8af",2:"#4a9eda",9:"#ff6b7a"}

def pct(a,b): return a/b*100
def numof(g,y):
    bm={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}[y]
    return sum(5 if x==bm else 4 for x in g)

# 堆叠条
tot=T
seg=[(base,"#58d68d","基础"),(a1,"#3fb8af","补1"),(a2,"#4a9eda","补2")]
bar=['<div style="display:flex;height:26px;border-radius:6px;overflow:hidden;margin:6px 0 4px">']
for v,c,nm in seg:
    bar.append('<div style="width:%.2f%%;background:%s"></div>'%(v/tot*100,c))
bar.append('<div style="flex:1;background:#3a2028"></div></div>')
bar=''.join(bar)

# 分年
yr=d["yr"]; ks=sorted(yr)
X0,Y0,W,H=40,130,296,104
lo,hi=45.0,82.0
def yy(v): return Y0-(v-lo)/(hi-lo)*H
g=['<svg viewBox="0 0 360 172" style="width:100%;height:auto">']
for gv in [50,60,70,80]:
    y=yy(gv); g.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#1e232d" stroke-width="1"/>'%(X0,y,X0+W,y))
    g.append('<text x="%d" y="%.1f" text-anchor="end" fill="#4d5462" font-size="8">%d%%</text>'%(X0-4,y+3,gv))
bw=W/len(ks)*0.54
for i,k in enumerate(ks):
    t,c=yr[k]; v=c/t*100
    cx=X0+W/len(ks)*(i+0.5)
    col="#58d68d" if v>=72 else ("#e0b341" if v>=60 else "#ff6b7a")
    g.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="3" fill="%s" opacity=".9"/>'%(cx-bw/2,yy(v),bw,Y0-yy(v),col))
    g.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="%s" font-size="8" font-weight="700">%.1f</text>'%(cx,yy(v)-4,col,v))
    g.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#6f7686" font-size="8">%s</text>'%(cx,Y0+12,k[2:]))
g.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#e0b341" stroke-width="1" stroke-dasharray="4 3"/>'%(X0,yy(68.08),X0+W,yy(68.08)))
g.append('<text x="%d" y="%.1f" fill="#e0b341" font-size="7">68.08%% 打平</text>'%(X0+2,yy(68.08)-4))
g.append('</svg>')
ysvg="".join(g)

# 明细（倒序）
det=[]
for r in reversed(rows):
    p=r["pos"]; col=CL[p]
    g6="".join('<i style="color:#6f7686;font-style:normal">%s</i>'%x for x in r["g6"])
    ad="".join('<i style="color:#4a9eda;font-style:normal;font-weight:700">%s</i>'%x for x in r["add"])
    det.append('<tr><td class="p">%s</td><td class="dd">%s</td>'
               '<td class="g">%s<span style="color:#4a9eda">%s</span></td>'
               '<td class="tk" style="color:%s">%s%s</td>'
               '<td class="rs"><span style="background:%s22;color:%s">%s</span></td></tr>'
               %(r["p2p"],r["d2"][5:],g6,ad,col,r["te"],r["num"],col,col,CN[p]))
DET="".join(det)

CSS="""
*{box-sizing:border-box}
body{margin:0;padding:14px 11px 40px;background:#0f1116;color:#e8eaf0;line-height:1.5;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}
.wrap{max-width:760px;margin:0 auto}h1{font-size:17px;margin:0 0 3px}
.sub{font-size:12px;color:#7d8494;margin-bottom:12px}
.hero{background:linear-gradient(135deg,#16281f,#161a20);border:1px solid #24402f;border-radius:14px;padding:15px;margin-bottom:11px;text-align:center}
.hero .n{font-size:34px;font-weight:800;color:#58d68d;font-variant-numeric:tabular-nums;letter-spacing:-1.4px;line-height:1.05}
.hero .t{font-size:11px;color:#8fa3bf;margin-top:3px}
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
.warn{background:#241a15;border-color:#3a2a1e}.warn .ttl{color:#f0b27a}
.good{background:#14261c;border-color:#24402f}.good .ttl{color:#58d68d}
.tw{max-height:520px;overflow-y:auto;border-radius:8px;border:1px solid #1c2029;margin-top:8px}
.dt{width:100%;border-collapse:collapse;font-size:9.5px;table-layout:fixed}
.dt th{position:sticky;top:0;background:#14181e;z-index:2;font-size:8.5px;padding:6px 2px}
.dt td{padding:4px 2px;border-bottom:1px solid #171b22}
.dt .p{color:#6f7686;font-variant-numeric:tabular-nums;width:26px;font-size:8.5px}
.dt .dd{color:#4d5462;font-size:8px;width:26px}
.dt .g{text-align:left;font-size:9.5px;letter-spacing:.2px;width:92px;white-space:nowrap;overflow:hidden}
.dt .tk{text-align:left;white-space:nowrap;width:42px;font-size:9.5px;padding-left:6px}
.dt .rs span{display:inline-block;padding:1px 3px;border-radius:3px;font-size:7.5px;white-space:nowrap}
"""

BODY="""
<div class="wrap">
<h1>8 肖 71.87% 是怎么来的</h1>
<div class="sub">第 1 期没中的 551 组 · 逐块拆开</div>

<div class="hero">
<div class="n">71.87%</div>
<div class="t">396/551 · 第 1 期 6 肖没中之后的第 2 期</div>
<div class="k">
<div><b>52.45%</b><span>基础6肖自己中</span></div>
<div><b>28.13%</b><span>补2肖救回</span></div>
<div><b>+6.07</b><span>冷肖超额</span></div>
<div><b>5 期</b><span>最长连败</span></div>
</div>
</div>

<div class="card">
<div class="ttl">一、一句话做法</div>
<div class="key">
把 12 个肖按<b>近 10 期出现次数</b>从少到多排，排除最热的 4 个，剩下 <b style="color:#58d68d">8 个全押</b>。<br><br>
次数相同按固定序（鼠牛虎兔龙蛇马羊猴鸡狗猪）排，保证每期唯一、可复现。<br><br>
32 号（不含本命肖时；含则 33 号）。
</div>
</div>

<div class="card">
<div class="ttl">二、71.87% 的构成</div>
<div class="desc">551 组，第 1 期 6 肖没中之后的第 2 期</div>
@@BAR@@
<table style="margin-top:8px">
<tr><th style="text-align:left">命中来源</th><th>组数</th><th>占比</th></tr>
<tr><td class="l" style="color:#58d68d">基础 6 肖本身命中</td><td>289</td><td class="v" style="color:#58d68d">52.45%</td></tr>
<tr><td class="l" style="color:#3fb8af">靠补肖 1 救回</td><td>46</td><td class="v" style="color:#3fb8af">8.35%</td></tr>
<tr><td class="l" style="color:#4a9eda">靠补肖 2 救回</td><td>61</td><td class="v" style="color:#4a9eda">11.07%</td></tr>
<tr style="background:#14261c"><td class="l" style="font-weight:700">8 肖合计</td><td style="font-weight:700">396</td><td class="v" style="color:#58d68d">71.87%</td></tr>
<tr><td class="l" style="color:#ff6b7a">仍未中</td><td>155</td><td class="v" style="color:#ff6b7a">28.13%</td></tr>
</table>
<div class="note">基础 6 肖自己就有 52.45%。补的 2 个肖救回 107 组（19.42%）。<br>
基础 6 肖没中的 262 组里，补 2 肖的成功率 = 107/262 = <b style="color:#4a9eda">40.84%</b>。</div>
</div>

<div class="card warn">
<div class="ttl">三、关键：哪些是号码堆出来的</div>
<div class="desc">8 肖 = 32 个号，理论 32/49 = 65.31%</div>
<table>
<tr><th style="text-align:left">块</th><th>号数</th><th>理论</th><th>实测</th><th>超额</th></tr>
<tr><td class="l">基础 6 肖</td><td>24.24</td><td>49.47%</td><td>52.45%</td><td class="v" style="color:#58d68d">+2.98</td></tr>
<tr><td class="l">补肖 1</td><td>4</td><td>8.16%</td><td>8.35%</td><td class="v" style="color:#6f7686">+0.19</td></tr>
<tr><td class="l">补肖 2</td><td>4</td><td>8.16%</td><td>11.07%</td><td class="v" style="color:#4a9eda">+2.91</td></tr>
<tr style="background:#1c1a14"><td class="l" style="font-weight:700">8 肖合计</td><td style="font-weight:700">32.24</td><td>65.80%</td><td style="font-weight:700">71.87%</td><td class="v" style="color:#e0b341">+6.07</td></tr>
</table>
<div class="note"><b style="color:#e0b341">补肖 1 的 +0.19 几乎就是纯概率，等于白补。</b><br>
<b style="color:#4a9eda">真正有价值的是补肖 2（+2.91）。</b><br>
所以 8 肖的价值几乎全在"补第 2 个"上——如果只补 1 个（7 肖），等于白花钱。</div>
</div>

<div class="card">
<div class="ttl">四、冷肖到底值多少</div>
<div class="desc">同样 8 肖、同样 551 组，只换补哪两个</div>
<table>
<tr><th style="text-align:left">补法</th><th>中/总</th><th>命中率</th></tr>
<tr style="background:#14261c"><td class="l" style="color:#58d68d;font-weight:700">补最冷 2 个</td><td>396/551</td><td class="v" style="color:#58d68d">71.87%</td></tr>
<tr><td class="l">补最热 2 个</td><td>361/551</td><td class="v">65.52%</td></tr>
</table>
<div class="note">差 <b style="color:#58d68d">+6.35 点</b>。<br><br>
比 9 肖时的 +3.99 还大。原因是 8 肖里补的 2 个占比更重（8/32），冷热差被放大。<br><br>
<b>冷肖效应全部价值就这 6.35 点。</b>不是玄学，是"避开热肖"这一件事。</div>
</div>

<div class="card">
<div class="ttl">五、分年（如实说）</div>
@@YS@@
<div class="note">52.38（2020）/ 67.86 / 78.43 / 68.37 / 70.53 / 74.07 / <b>77.14</b>（2026）<br><br>
<b style="color:#ff6b7a">2020 只有 52.38%</b>，连抛硬币都不如，那年是灾难。<br>
2022 的 78.43% 是最高点。<br>
这个 71.87% 被近三年拉高了，2020–2021 两年只有 62.86%（68/105）。</div>
</div>

<div class="card">
<div class="ttl">六、连败</div>
<div class="key">
最长连败 <b style="color:#ff6b7a">5 期</b>（发生 1 次）。<br>
分布：1 连 ×83、2 连 ×17、3 连 ×7、<b>4 连 ×3、5 连 ×1</b>。<br>
共 111 个连败段。
</div>
<div class="note">8 肖长期单押最长连败 6 期（2248 期全量）。这里 551 组只是第 2 期那一半，所以只到 5。</div>
</div>

<div class="card">
<div class="ttl">七、全部 551 组逐期明细</div>
<div class="desc">最近的在最上面 · <span style="color:#6f7686">灰</span>=基础6肖 <span style="color:#4a9eda">蓝</span>=补的2肖</div>
<div class="desc" style="color:#5f6675">只列"第1期没中"的组，所以期号隔 1 跳（332、328、324…是正常的）</div>
<div class="tw"><table class="dt">
<thead><tr><th>第2期</th><th>日</th><th style="text-align:left">8肖</th><th style="text-align:left">开奖</th><th>来源</th></tr></thead>
<tbody>@@DET@@</tbody></table></div>
<div class="note">每一组都能自己回校验：拿期号去对 8 个肖，看开奖特肖在不在里面，再看它落在基础 6 个还是补的两个。</div>
</div>
</div></body></html>
"""

html=('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
      '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
      '<title>8肖拆解</title><style>'+CSS+'</style></head><body>'+BODY)
html=html.replace("@@BAR@@",bar).replace("@@YS@@",ysvg).replace("@@DET@@",DET)
open("八肖拆解.html","w",encoding="utf-8").write(html)
print("ok",len(html)//1024,"KB","dbl",html.count("%%"),"leftover","@@" in html)
