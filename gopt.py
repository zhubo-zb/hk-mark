# -*- coding: utf-8 -*-
import json
o=json.load(open("opt26.json"))
KS=["8肖（现状）","第2期9肖（多加1肖）","第2期10肖","全程9肖","全程10肖"]

# 双轴柱：2026未中组数 + 均码
X0,Y0,W,H=40,30,300,120
lo,hi=0,18
yv=lambda v: Y0+H-(v-lo)/(hi-lo)*H
s=['<svg viewBox="0 0 360 186" style="width:100%;height:auto">']
for gv in [0,5,10,15]:
    y=yv(gv); s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#1e232d"/>'%(X0,y,X0+W,y))
    s.append('<text x="%d" y="%.1f" text-anchor="end" fill="#4d5462" font-size="8">%d</text>'%(X0-4,y+3,gv))
step=W/5; bw=step*0.46
for i,k in enumerate(KS):
    r=o[k]["r26"]; nu=r[3]; av=r[6]; mx=r[4]
    cx=X0+step*(i+0.5)
    col="#ff6b7a" if nu>=14 else ("#e0b341" if nu>=8 else "#58d68d")
    s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="3" fill="%s" opacity=".9"/>'%(cx-bw/2,yv(nu),bw,Y0+H-yv(nu),col))
    s.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="%s" font-size="10" font-weight="700">%d</text>'%(cx,yv(nu)-4,col,nu))
    s.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#6f7686" font-size="7.5">%s</text>'%(cx,Y0+H+12,["8肖","9肖","10肖","全9","全10"][i]))
    s.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#5f6675" font-size="7">%.2f码</text>'%(cx,Y0+H+22,av))
s.append('</svg>')
CH="".join(s)

CSS="""
*{box-sizing:border-box}
body{margin:0;padding:14px 11px 40px;background:#0f1116;color:#e8eaf0;line-height:1.5;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}
.wrap{max-width:760px;margin:0 auto}h1{font-size:17px;margin:0 0 3px}
.sub{font-size:12px;color:#7d8494;margin-bottom:12px}
.hero{background:linear-gradient(135deg,#2a1a15,#161a20);border:1px solid #4a2c22;border-radius:14px;padding:15px;margin-bottom:11px;text-align:center}
.hero .n{font-size:32px;font-weight:800;color:#ff8fa0;font-variant-numeric:tabular-nums;letter-spacing:-1.2px;line-height:1.05}
.hero .t{font-size:11px;color:#c9a3a3;margin-top:3px}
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
.row{display:flex;align-items:center;gap:6px;padding:6px 0;border-bottom:1px solid #1c2029;font-size:9.5px}
.row .pp{color:#8a93a6;width:46px;flex:none;font-size:8.5px;line-height:1.3}
.row .blk{flex:1;min-width:0}
.row .lb{font-size:7.5px;color:#5f6675;margin-bottom:1px}
.row .cn{font-size:9.5px;letter-spacing:-.2px;white-space:nowrap;overflow:hidden}
.row .rs{width:22px;flex:none;text-align:center;font-size:8px;border-radius:3px;padding:1px 0}
"""

BODY="""
<div class="wrap">
<h1>那 3 组连败（6 期）怎么补掉</h1>
<div class="sub">2026 年 208–213 期解剖 + 各档对比</div>

<div class="hero">
<div class="n">07-27 ~ 08-01 连丢 6 期</div>
<div class="t">6 期全没中 · 全年唯一的一段连败</div>
</div>

<div class="card warn">
<div class="ttl">一、这段到底怎么丢的</div>
<div class="desc">每行：左边 6 肖（第1期），右边 8/9/10 肖（第2期）</div>
<div class="row" style="border-bottom:1px solid #2a3040;color:#5f6675;font-size:8px">
<div class="pp">期</div><div class="blk">第2期 8肖 / 9肖 / 10肖</div><div class="rs">结果</div></div>
<div class="row"><div class="pp">208<br>07-27</div><div class="blk">
<div class="lb">第1期 6肖：牛蛇鸡狗兔羊 → 开鼠19 <span style="color:#ff8fa0">未</span></div>
<div class="lb">8肖：牛蛇鸡狗兔羊虎马 → 开猪08 <span style="color:#ff8fa0">未</span></div>
<div class="lb">9肖：+猴 → 开猪08 <span style="color:#ff8fa0">未</span></div>
<div class="lb" style="color:#58d68d">10肖：+猪 → 开猪08 <b>中</b></div>
</div><div class="rs" style="background:#58d68d22;color:#58d68d">10中</div></div>

<div class="row"><div class="pp">210<br>07-29</div><div class="blk">
<div class="lb">第1期 6肖：蛇羊鸡狗虎兔 → 开马49 <span style="color:#ff8fa0">未</span></div>
<div class="lb">8肖：蛇羊鸡狗虎兔牛龙 → 开马01 <span style="color:#ff8fa0">未</span></div>
<div class="lb">9肖：+猴 → 开马01 <span style="color:#ff8fa0">未</span></div>
<div class="lb">10肖：+鼠 → 开马01 <span style="color:#ff8fa0">仍未</span></div>
</div><div class="rs" style="background:#ff6b7a22;color:#ff6b7a">全未</div></div>

<div class="row"><div class="pp">212<br>07-31</div><div class="blk">
<div class="lb">第1期 6肖：蛇羊鸡狗虎兔 → 开牛06 <span style="color:#ff8fa0">未</span></div>
<div class="lb">8肖：蛇羊鸡狗牛虎兔龙 → 开猴35 <span style="color:#ff8fa0">未</span></div>
<div class="lb" style="color:#58d68d">9肖：+猴 → 开猴35 <b>中</b></div>
</div><div class="rs" style="background:#58d68d22;color:#58d68d">9中</div></div>

<div class="note"><b>208 期补第 3 个肖（猪）就中了，212 期补第 3 个肖（猴）也中了。</b><br>
只有 210 期无解——马 01 连 10 肖都没覆盖（马是 2026 本命肖，只 5 个号，偏偏开了 01）。<br><br>
<b>所以 8 肖的 16 组里，至少 2 组是"再补 1 个肖就能救"的。</b></div>
</div>

<div class="card">
<div class="ttl">二、加肖之后能降多少</div>
<div class="desc">2026 全年未中组数（柱高）· 括号里是每期均码</div>
@@CH@@
<table style="margin-top:8px">
<tr><th style="text-align:left">方案</th><th>2026</th><th>未中</th><th>最长连</th><th>全量</th><th>均码</th></tr>
<tr><td class="l">8 肖（现状）</td><td>90.36%</td><td class="v" style="color:#ff6b7a">16</td><td>3 组</td><td>86.21%</td><td>7.00</td></tr>
<tr style="background:#1c1a14"><td class="l">第2期 9 肖</td><td>93.98%</td><td class="v" style="color:#e0b341">10</td><td>2 组</td><td>90.48%</td><td>7.50</td></tr>
<tr style="background:#14261c"><td class="l" style="color:#58d68d;font-weight:700">第2期 10 肖</td><td class="v" style="color:#58d68d">96.99%</td><td class="v" style="color:#58d68d">5</td><td style="color:#58d68d">1 组</td><td>93.95%</td><td>8.00</td></tr>
<tr><td class="l">全程 9 肖</td><td>96.99%</td><td class="v">5</td><td>1 组</td><td style="color:#58d68d">95.46%</td><td>9.00</td></tr>
<tr><td class="l">全程 10 肖</td><td>99.40%</td><td class="v">1</td><td>1 组</td><td>98.22%</td><td>10.00</td></tr>
</table>
<div class="note"><b>第 2 期只补到 10 肖（8.00 号），2026 未中从 16 降到 5，连败从 3 组降到 1 组。</b><br><br>
它比"全程 9 肖"省 1 个号（8.00 vs 9.00），2026 完全打平（都是未中 5、连 1），全量只差 1.5 点。<br><br>
<b>所以只要多出 1 个号，那 6 期连丢就没了。</b></div>
</div>

<div class="card good">
<div class="ttl">三、建议</div>
<div class="key">
<b>第 1 期 6 肖不变，第 2 期补到 10 肖。</b><br><br>
每天实际押的：第 1 期 6 肖（24 号）→ 没中就第 2 期 10 肖（40 号）。<br><br>
平均每期 8.00 号，比现在多 1 个号。<br>
2026 一年下来：16 组没中 → 5 组，最长连败 3 组 → 1 组。
</div>
<div class="note">如果你连 1 个号都不想加，那 16 组、最长 3 组（6 期）就是 8 肖的硬边界，改不了。</div>
</div>

<div class="card">
<div class="ttl">四、下期怎么押（334 期）</div>
<div class="key">
第 1 期 6 肖（24 号）：<b style="color:#58d68d">虎 兔 羊 鸡 龙 蛇</b><br><br>
没中 → 第 2 期 10 肖（40 号）：<b style="color:#58d68d">虎 兔 羊 鸡 龙 蛇 牛 猴 狗 猪</b>
</div>
<div class="note">10 肖 = 6 肖 + 补 4 个。补肖池冷热序：牛1 猴1 狗1 猪1 鼠2 马2，取前 4。<br>
不含：鼠、马。</div>
</div>
</div></body></html>
"""

html=('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
      '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
      '<title>补掉连败</title><style>'+CSS+'</style></head><body>'+BODY)
html=html.replace("@@CH@@",CH)
open("补掉连败.html","w",encoding="utf-8").write(html)
print("ok",len(html)//1024,"KB","leftover","@@" in html,"dbl",html.count("%%"))
