# -*- coding: utf-8 -*-
import json
d=json.load(open("final.json"))
H=d["hot"]; C=d["cold"]

KS=[2,3,4,5,6]
# 图：2026未中 + 全量未中（双色柱，左2026右全量）
X0,Y0,W,Hh=40,30,300,120
lo,hi=0,170
yv=lambda v: Y0+Hh-(v-lo)/(hi-lo)*Hh
s=['<svg viewBox="0 0 360 202" style="width:100%;height:auto">']
for gv in [0,40,80,120,160]:
    y=yv(gv); s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#1e232d"/>'%(X0,y,X0+W,y))
    s.append('<text x="%d" y="%.1f" text-anchor="end" fill="#4d5462" font-size="8">%d</text>'%(X0-4,y+3,gv))
step=W/5; bw=step*0.24
for i,k in enumerate(KS):
    a=C[str(k)]["all"]; y26=C[str(k)]["y26"]
    cx=X0+step*(i+0.5)
    for j,(v,col) in enumerate([(y26["miss"],"#58d68d"),(a["miss"],"#ff6b7a")]):
        x=cx-bw*1.15+j*bw*1.25
        s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="2" fill="%s" opacity=".9"/>'%(x,yv(v),bw,Y0+Hh-yv(v),col))
    s.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#6f7686" font-size="8">%d肖</text>'%(cx,Y0+Hh+12,k+6))
    s.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#58d68d" font-size="7">%d</text>'%(cx-bw*0.55,yv(y26["miss"])-3,y26["miss"]))
    s.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#ff6b7a" font-size="7">%d</text>'%(cx+bw*0.6,yv(a["miss"])-3,a["miss"]))
s.append('<rect x="%d" y="176" width="8" height="8" rx="2" fill="#58d68d"/><text x="%d" y="184" fill="#8a93a6" font-size="8">2026 未中</text>'%(X0+4,X0+17))
s.append('<rect x="%d" y="176" width="8" height="8" rx="2" fill="#ff6b7a"/><text x="%d" y="184" fill="#8a93a6" font-size="8">全量 未中</text>'%(X0+92,X0+105))
s.append('</svg>')
CH="".join(s)

CSS="""
*{box-sizing:border-box}
body{margin:0;padding:14px 11px 40px;background:#0f1116;color:#e8eaf0;line-height:1.5;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}
.wrap{max-width:760px;margin:0 auto}h1{font-size:17px;margin:0 0 3px}
.sub{font-size:12px;color:#7d8494;margin-bottom:12px}
.hero{background:linear-gradient(135deg,#16281f,#161a20);border:1px solid #24402f;border-radius:14px;padding:15px;margin-bottom:11px;text-align:center}
.hero .n{font-size:32px;font-weight:800;color:#58d68d;font-variant-numeric:tabular-nums;letter-spacing:-1.2px;line-height:1.05}
.hero .t{font-size:11px;color:#8fa3bf;margin-top:3px}
.hero .k{display:flex;gap:5px;margin-top:9px}
.hero .k div{flex:1;background:#12161b;border-radius:8px;padding:7px 2px}
.hero .k b{display:block;font-size:12px;font-variant-numeric:tabular-nums}
.hero .k span{font-size:8px;color:#6f7686}
.card{background:#171a21;border:1px solid #232833;border-radius:12px;padding:12px;margin-bottom:10px}
.ttl{font-size:13px;font-weight:600;margin-bottom:4px}
.desc{font-size:10.5px;color:#767d8d;margin-bottom:8px}
table{width:100%;border-collapse:collapse;font-size:10px}
th,td{padding:5px 2px;border-bottom:1px solid #1c2029;text-align:center}
th{color:#7d8494;font-weight:500;font-size:8.5px}
td.l{text-align:left;color:#c9d0dd}td.v{font-weight:700;font-variant-numeric:tabular-nums;text-align:right}
.note{font-size:10px;color:#6b7280;margin-top:8px;line-height:1.75}
.key{background:#12161b;border-radius:8px;padding:10px;font-size:11.5px;line-height:1.9;color:#c9d0dd}
.warn{background:#241a15;border-color:#3a2a1e}.warn .ttl{color:#f0b27a}
.good{background:#14261c;border-color:#24402f}.good .ttl{color:#58d68d}
.pick{background:#12161b;border-radius:8px;padding:9px;margin-top:7px;font-size:11.5px}
.pick .r{color:#6f7686;font-size:9.5px;margin-bottom:2px}
.pick .s{font-weight:700;letter-spacing:1.5px;color:#58d68d}
"""

BODY="""
<div class="wrap">
<h1>连败压到极限，代价是多少</h1>
<div class="sub">2026 · 166 组 · 全量 1124 组 · 1:48 盘口</div>

<div class="hero">
<div class="n">补到 11 肖</div>
<div class="t">2026 只剩 1 组没中 · 全量 97.60% · EV 仍为正</div>
<div class="k">
<div><b>99.40%</b><span>2026</span></div>
<div><b>97.60%</b><span>全量</span></div>
<div><b>+0.95</b><span>每组EV</span></div>
<div><b>35 码</b><span>均码</span></div>
</div>
</div>

<div class="card good">
<div class="ttl">一、先说个更重要的发现：底组别换热</div>
<div class="key">
之前一直用「换热 2」（把组内最热的 2 个换掉）。<br><br>
改回<b>纯冷肖 6 肖、不换热</b>，同一套加肖方案，<b>每一档都更赚</b>：
</div>
<table style="margin-top:8px">
<tr><th style="text-align:left">第2期</th><th>换热2 版</th><th>不换热版</th><th>差</th></tr>
<tr><td class="l">9 肖</td><td>+1.19</td><td class="v" style="color:#58d68d">+1.42</td><td style="color:#58d68d">+0.23</td></tr>
<tr><td class="l">10 肖</td><td>+0.84</td><td class="v" style="color:#58d68d">+1.18</td><td style="color:#58d68d">+0.34</td></tr>
<tr style="background:#14261c"><td class="l" style="font-weight:700">11 肖</td><td>+0.32</td><td class="v" style="color:#58d68d">+0.95</td><td style="color:#58d68d">+0.63</td></tr>
</table>
<div class="note">换热那两步，把本命肖和次热肖换来换去，实际是在扔掉冷肖优势。<br>
<b>越往上加肖，换热的损失越大</b>（11 肖时差 0.63）。</div>
</div>

<div class="card warn">
<div class="ttl">二、加肖之后，未中还能剩多少</div>
<div class="desc">底组为纯冷肖（不换热）· 绿柱=2026 未中组数，红柱=全量未中组数</div>
@@CH@@
<table style="margin-top:8px">
<tr><th style="text-align:left">第2期</th><th>均码</th><th>2026</th><th>未中</th><th>连</th><th>全量</th><th>未中</th><th>连</th></tr>
<tr><td class="l">8 肖</td><td>29.00</td><td>87.35%</td><td class="v">21</td><td>2</td><td>86.03%</td><td class="v">157</td><td>4</td></tr>
<tr><td class="l">9 肖</td><td>31.00</td><td>92.17%</td><td class="v">13</td><td>2</td><td>90.84%</td><td class="v">103</td><td>3</td></tr>
<tr><td class="l">10 肖</td><td>33.00</td><td>95.18%</td><td class="v">8</td><td>2</td><td>94.22%</td><td class="v">65</td><td>2</td></tr>
<tr style="background:#14261c"><td class="l" style="color:#58d68d;font-weight:700">11 肖</td><td>35.00</td><td class="v" style="color:#58d68d">99.40%</td><td class="v" style="color:#58d68d">1</td><td>1</td><td>97.60%</td><td class="v" style="color:#58d68d">27</td><td>2</td></tr>
<tr><td class="l">12 肖</td><td>37.00</td><td>100%</td><td class="v">0</td><td>0</td><td>100%</td><td class="v">0</td><td>0</td></tr>
</table>
<div class="note"><b>注意：11 肖的全量最长连败还是 2 组。</b><br><br>
不是方法不够好，是数学决定的：11 肖单组失败率约 2.4%，1124 组里出现一次连续两组都失败是必然的（期望约 0.65 次，实测 2 次）。<br><br>
<b>要让 2 连败彻底消失，只能押满 12 肖。</b>而 12 肖全买的 EV 是 −0.28，必亏。</div>
</div>

<div class="card">
<div class="ttl">三、加肖会吃利润（这是真实取舍）</div>
<table>
<tr><th style="text-align:left">第2期（不换热版）</th><th>每组 EV</th><th>每 100 组</th></tr>
<tr><td class="l">9 肖</td><td class="v" style="color:#58d68d">+1.42</td><td>+142</td></tr>
<tr><td class="l">10 肖</td><td class="v" style="color:#58d68d">+1.18</td><td>+118</td></tr>
<tr style="background:#14261c"><td class="l">11 肖</td><td class="v" style="color:#58d68d">+0.95</td><td>+95</td></tr>
<tr><td class="l">12 肖</td><td class="v" style="color:#ff6b7a">+0.24</td><td>+24</td></tr>
</table>
<div class="note">每加一肖，命中上升但成本也上升，净收益递减。<br>
从 9 肖到 11 肖，全量未中从 103 组降到 27 组（少 74%），EV 从 +1.42 降到 +0.95（少 33%）——<b>用三分之一利润换掉四分之三的失手</b>。</div>
</div>

<div class="card good">
<div class="ttl">四、建议：两档选一</div>
<div class="key">
<b style="color:#58d68d">要稳：第 2 期补到 11 肖（35 码）</b><br>
2026 只 1 组没中，全量 97.60%，EV +0.95 仍为正。<br><br>
<b style="color:#e0b341">要赚：第 2 期补到 9 肖（30 码）</b><br>
全量 92.17%，未中 103 组，但 EV +1.42 最高。
</div>
<div class="note">盘口敏感度差很多：11 肖只在 1:48 及以上为正（1:47 是 −0.03，等于白干）；9 肖能扛到 1:47（+0.51），1:46 才转负。</div>
</div>

<div class="card">
<div class="ttl">五、下期 334 期（11 肖版）</div>
<div class="pick"><div class="r">第 1 期 · 6 肖 · 24 号</div><div class="s">虎 兔 羊 鸡 牛 马</div></div>
<div class="pick"><div class="r">没中 → 第 2 期 · 11 肖 · 44 号</div><div class="s">虎 兔 羊 鸡 牛 马 龙 蛇 猴 狗 猪</div></div>
<div class="note">6 肖是纯冷肖（不换热），含本命肖马。<br>补 5 个：龙 蛇 猴 狗 猪。不押：鼠。</div>
</div>
</div></body></html>
"""

html=('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
      '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
      '<title>连败极限</title><style>'+CSS+'</style></head><body>'+BODY)
html=html.replace("@@CH@@",CH)
open("连败极限.html","w",encoding="utf-8").write(html)
print("ok",len(html)//1024,"KB","leftover","@@" in html,"dbl",html.count("%%"))
