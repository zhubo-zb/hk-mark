# -*- coding: utf-8 -*-
import json
d=json.load(open("y26.json")); rows=d["rows"]; n=d["n"]; ok=d["ok"]
both=d["both"];o1=d["o1"];o2=d["o2"];nn=d["nn"]; mm=d["mm"]

# 分月柱
ks=sorted(mm); X0,Y0,W,H=36,24,304,110
lo,hi=75.0,102.0
yv=lambda v: Y0+H-(v-lo)/(hi-lo)*H
s=['<svg viewBox="0 0 360 158" style="width:100%;height:auto">']
for gv in [80,90,100]:
    pass
for gv in [80,90,100]:
    y=yv(gv); s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#1e232d"/>'%(X0,y,X0+W,y))
    s.append('<text x="%d" y="%.1f" text-anchor="end" fill="#4d5462" font-size="8">%d</text>'%(X0-4,y+3,gv))
bw=W/len(ks)*0.52
for i,k in enumerate(ks):
    t,c,a=mm[k]; v=c/t*100
    cx=X0+W/len(ks)*(i+0.5)
    col="#58d68d" if v>=90 else ("#e0b341" if v>=85 else "#ff6b7a")
    s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="2" fill="%s" opacity=".9"/>'%(cx-bw/2,yv(v),bw,Y0+H-yv(v),col))
    s.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="%s" font-size="7.5" font-weight="700">%d</text>'%(cx,yv(v)-3,col,v))
    s.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#6f7686" font-size="7.5">%s</text>'%(cx,Y0+H+11,k[5:]))
s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#e0b341" stroke-width="1" stroke-dasharray="4 3"/>'%(X0,yv(86.21),X0+W,yv(86.21)))
s.append('<text x="%d" y="%.1f" text-anchor="end" fill="#e0b341" font-size="7">86.21%%</text>'%(X0+W-2,yv(86.21)-4))
s.append('</svg>')
MON="".join(s)

# 四色条
seg=[(both,"#58d68d"),(o1,"#3fb8af"),(o2,"#4a9eda"),(nn,"#ff6b7a")]
bar=['<div style="display:flex;height:28px;border-radius:6px;overflow:hidden;margin:4px 0">']
for v,c in seg: bar.append('<div style="width:%.2f%%;background:%s"></div>'%(v/n*100,c))
bar=''.join(bar)+'</div>'

# 未中明细
bad=[]
for r in rows:
    if not r["ok"]:
        bad.append('<tr><td class="p">%s<br><span style="color:#4d5462;font-size:7.5px">%s</span></td>'
                   '<td class="g6">%s</td><td class="tk">%s%s</td>'
                   '<td class="g8">%s</td><td class="tk">%s%s</td></tr>'
                   %(r["p1"],r["d1"][5:],"".join(r["g1"]),r["t1"],r["n1"],
                     "".join(r["g2"]),r["t2"],r["n2"]))
BAD="".join(bad)

# 全部明细
det=[]
for r in reversed(rows):
    if r["h1"] and r["h2"]: col,lb="#58d68d","都中"
    elif r["h1"]: col,lb="#3fb8af","只1"
    elif r["h2"]: col,lb="#4a9eda","只2"
    else: col,lb="#ff6b7a","都没"
    det.append('<tr><td class="p">%s</td><td class="dd">%s</td>'
               '<td class="g">%s</td><td class="tk" style="color:%s">%s%s</td>'
               '<td class="g">%s</td><td class="tk" style="color:%s">%s%s</td>'
               '<td class="rs"><span style="background:%s22;color:%s">%s</span></td></tr>'
               %(r["p1"],r["d1"][5:],"".join(r["g1"]),col if r["h1"] else "#5f6675",r["t1"],r["n1"],
                 "".join(r["g2"]),col if r["h2"] else "#5f6675",r["t2"],r["n2"],col,col,lb))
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
.tw{max-height:540px;overflow-y:auto;border-radius:8px;border:1px solid #1c2029;margin-top:8px}
.dt{width:100%;border-collapse:collapse;font-size:9px;table-layout:fixed}
.dt th{position:sticky;top:0;background:#14181e;z-index:2;font-size:8px;padding:6px 1px}
.dt td{padding:4px 1px;border-bottom:1px solid #171b22}
.dt .p{color:#6f7686;width:30px;font-size:8px}
.dt .dd{display:none}
.dt .g{text-align:left;font-size:8.5px;letter-spacing:0;line-height:1.3;white-space:nowrap;overflow:hidden}
.dt .tk{text-align:left;width:32px;font-size:8.5px;white-space:nowrap;padding-left:5px}
.dt .rs{width:40px}.dt .rs span{display:inline-block;padding:1px 3px;border-radius:3px;font-size:7.5px}
.bt{width:100%;border-collapse:collapse;font-size:9px;table-layout:fixed}
.bt .g6{text-align:left;font-size:8.5px;width:76px;color:#c9d0dd;white-space:nowrap;letter-spacing:-.2px}
.bt .g8{text-align:left;font-size:8.5px;width:82px;color:#c9d0dd;white-space:nowrap;letter-spacing:-.2px}
.bt td{padding:5px 1px;border-bottom:1px solid #2a1d20;vertical-align:top}
.bt .p{color:#8a93a6;width:32px;font-size:8px}

.bt .tk{text-align:left;width:32px;color:#ff8fa0;font-size:8.5px;white-space:nowrap;padding-left:4px}
"""

BODY="""
<div class="wrap">
<h1>2026 年 · 86.21% 那套实测</h1>
<div class="sub">1-11 月 · 166 组 · 换热2 六肖 + 第2期补2（8肖）</div>

<div class="hero">
<div class="n">90.36%</div>
<div class="t">150 / 166 组两期至少中一期</div>
<div class="k">
<div><b>57.83%</b><span>第1期6肖</span></div>
<div><b>72.89%</b><span>第2期8肖</span></div>
<div><b>16</b><span>没中的组</span></div>
<div><b>100%</b><span>10月</span></div>
</div>
</div>

<div class="card">
<div class="ttl">一、166 组的四种结果</div>
@@BAR@@
<table style="margin-top:8px">
<tr><th style="text-align:left">结果</th><th>组数</th><th>占比</th></tr>
<tr><td class="l" style="color:#58d68d">两期都中</td><td>67</td><td class="v" style="color:#58d68d">40.36%</td></tr>
<tr><td class="l" style="color:#3fb8af">只第 1 期中</td><td>29</td><td class="v" style="color:#3fb8af">17.47%</td></tr>
<tr><td class="l" style="color:#4a9eda">只第 2 期中</td><td>54</td><td class="v" style="color:#4a9eda">32.53%</td></tr>
<tr><td class="l" style="color:#ff6b7a">两期都没中</td><td>16</td><td class="v" style="color:#ff6b7a">9.64%</td></tr>
</table>
<div class="note">只中第 2 期（32.53%）比只中第 1 期（17.47%）多出近一倍 —— 说明<b>补到 8 肖确实救回来不少</b>。<br>
第 1 期单独只有 57.83%，第 2 期单独 72.89%，两者差 15 点。</div>
</div>

<div class="card">
<div class="ttl">二、分月</div>
<div class="desc">黄线是全量 86.21%，柱子是当月命中率</div>
@@MON@@
<div class="note">10 月 16 组全中（100%）。最低是 7 月 81.25%（16 组中 13）。<br>
11 个月里有 <b>6 个月 ≥90%</b>，只有 7 月掉到 81% 一档。<br>
2026 这一年的表现明显好于全量平均（90.36 vs 86.21）。</div>
</div>

<div class="card warn">
<div class="ttl">三、16 组没中的，全列出来</div>
<div class="desc">左=第1期六肖，右=第2期八肖</div>
<table class="bt">
<tr><th style="text-align:left">期/日</th><th style="text-align:left">第1期6肖</th><th style="text-align:left">开</th><th style="text-align:left">第2期8肖</th><th style="text-align:left">开</th></tr>
@@BAD@@
</table>
<div class="note"><b>16 组里第 2 期开出的肖，全部落在八肖之外</b>——这是"没中"的定义，不是新发现。<br><br>
值得看的是它们是什么肖：<b>猴 3 次、马 3 次、猪 3 次、蛇 2 次、鸡 2 次、羊 1 次、兔 1 次、鼠 1 次</b>。<br><br>
这 16 个肖，没有一个是"极端冷肖"。<b>马是 2026 年的本命肖</b>，猴猪都是 1 次左右的中频肖。<br><br>
所以没中的原因不是"冷肖选反了"，而是<b>八肖只能装 8 个，第 9、第 10 冷的肖必然被排除</b>——而这 16 次的第 2 期，恰好开在那些被挤出去的中频肖上。<br><br>
换句话说：<b>这是 8 肖的物理边界，不是排序技巧能解决的</b>。想覆盖它们，只能加到 9 肖或 10 肖。</div>
</div>

<div class="card">
<div class="ttl">四、全部 166 组明细</div>
<div class="desc">最近的在最上面 · 命中绿、未中灰 · 右侧标结果</div>
<div class="tw"><table class="dt">
<colgroup><col style="width:32px"><col style="width:70px"><col style="width:34px"><col style="width:82px"><col style="width:34px"><col style="width:44px"></colgroup>
<thead><tr><th>期</th><th style="text-align:left">6肖</th><th style="text-align:left">开</th><th style="text-align:left">8肖</th><th style="text-align:left">开</th><th>结果</th></tr></thead>
<tbody>@@DET@@</tbody></table></div>
<div class="note">第 1 期是 6 肖，第 2 期是 8 肖（在第 1 期基础上补 2）。两列都中的标"都中"。</div>
</div>

<div class="card good">
<div class="ttl">五、2026 这一年的结论</div>
<div class="key">
90.36%，比全量 86.21% 高 4.15 点。<br><br>
第 1 期六肖 57.83%，比全量的 51.02% 高 6.8 点 —— 2026 年的冷肖排序特别准。<br><br>
<b>但这是单年样本（166 组），不能当成常态。</b>2020 那一年同样方案只有 75.56%。
</div>
<div class="note">如果按 2026 这 11 个月的状态推 334 期，可信度高于全量；但一旦冷肖排序回到 2020 那种水平，就回落到 75% 一线。</div>
</div>
</div></body></html>
"""

html=('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
      '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
      '<title>2026年86方案</title><style>'+CSS+'</style></head><body>'+BODY)
html=html.replace("@@BAR@@",bar).replace("@@MON@@",MON).replace("@@BAD@@",BAD).replace("@@DET@@",DET)
open("2026年八六.html","w",encoding="utf-8").write(html)
print("ok",len(html)//1024,"KB","leftover","@@" in html,"dbl",html.count("%%"))
