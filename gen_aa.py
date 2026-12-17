# -*- coding: utf-8 -*-
import numpy as np, json
p1=np.load("p_self.npy"); p2=np.load("p_cross.npy")
NB=20
h1=np.histogram(p1,bins=np.linspace(0,1,NB+1))[0].astype(float)
h2=np.histogram(p2,bins=np.linspace(0,1,NB+1))[0].astype(float)
exp=len(p1)/NB
W,H=340,180;L,R,Tp,B=34,10,14,40
def Y(v): 
    mx=max(h1.max(),h2.max())*1.1
    return H-B-(v/mx)*(H-B-Tp)
gw=(W-L-R)/NB
s=[f'<svg viewBox="0 0 {W} {H}" width="100%" style="display:block">']
s.append(f'<line x1="{L}" y1="{Y(exp):.1f}" x2="{W-R}" y2="{Y(exp):.1f}" stroke="#7a3038" stroke-width="1.2" stroke-dasharray="3 3"/>')
s.append(f'<text x="{W-R}" y="{Y(exp)-4:.1f}" fill="#c96a76" font-size="7.6" text-anchor="end">均匀 {exp:.0f}</text>')
for i in range(NB):
    x=L+gw*i
    s.append(f'<rect x="{x+0.6:.1f}" y="{Y(h1[i]):.1f}" width="{gw/2-1:.1f}" height="{H-B-Y(h1[i]):.1f}" fill="#5b8def" opacity=".85" rx="1.5"/>')
    s.append(f'<rect x="{x+gw/2:.1f}" y="{Y(h2[i]):.1f}" width="{gw/2-1:.1f}" height="{H-B-Y(h2[i]):.1f}" fill="#ff6b7a" opacity=".85" rx="1.5"/>')
for gv in [0,0.25,0.5,0.75,1.0]:
    x=L+gv*(W-L-R)
    s.append(f'<text x="{x:.1f}" y="{H-B+11:.1f}" fill="#7d8494" font-size="7.6" text-anchor="middle">{gv}</text>')
s.append(f'<text x="{(L+W-R)/2:.1f}" y="{H-14}" fill="#5b6272" font-size="8" text-anchor="middle">p 值</text>')
s.append(f'<rect x="{L}" y="{H-6}" width="7" height="7" fill="#5b8def" rx="1"/><text x="{L+10}" y="{H+0.5}" fill="#8b93a3" font-size="7.6">澳彩自身</text>')
s.append(f'<rect x="{L+58}" y="{H-6}" width="7" height="7" fill="#ff6b7a" rx="1"/><text x="{L+68}" y="{H+0.5}" fill="#8b93a3" font-size="7.6">港→澳次日</text>')
s.append("</svg>");CH="".join(s)

d=json.load(open("allattr.json"))
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
rows=""
for tag,lst in [("澳自身",d["self"][:5]),("港→澳",d["cross"][:5])]:
    for p,M in lst:
        g="".join(ALL[i] for i in range(12) if (M>>i)&1)
        rows+=f'<tr><td class="a">{tag}</td><td>{len(g)}肖</td><td class="g">{g}</td><td>{p:.5f}</td></tr>'

html=f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>穷举</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;padding:14px 12px 36px;background:#0f1116;color:#e8eaf0;line-height:1.55;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}}
.wrap{{max-width:880px;margin:0 auto}}h1{{font-size:17px;margin:0 0 3px}}
.sub{{font-size:12px;color:#7d8494;margin-bottom:12px}}
.card{{background:#171a21;border:1px solid #232833;border-radius:12px;padding:13px;margin-bottom:11px}}
.ttl{{font-size:13px;font-weight:600;margin-bottom:2px}}.desc{{font-size:11px;color:#767d8d;margin-bottom:8px}}
.note{{font-size:11px;color:#6b7280;margin-top:9px;line-height:1.8}}
.kpi{{display:flex;gap:8px;margin-bottom:10px}}
.kpi div{{flex:1;background:#12151b;border-radius:8px;padding:9px 4px;text-align:center}}
.kpi b{{display:block;font-size:14px;font-variant-numeric:tabular-nums}}
.kpi span{{font-size:9px;color:#6f7686}}
table{{width:100%;border-collapse:collapse;font-size:10px}}
th,td{{padding:5px 3px;text-align:center;border-bottom:1px solid #1e232c}}
th{{color:#7d8494;font-weight:500;font-size:9px}}
td.a{{text-align:left;color:#8b93a3}}td.g{{color:#b9c0cf;letter-spacing:1px}}
.big{{font-size:12px;color:#c9d0dd;line-height:1.85}}.big b{{color:#ff6b7a}}
</style></head><body><div class="wrap">
<h1>穷举 4096 种生肖分组</h1>
<div class="sub">12 个肖的全部子集 · 澳彩 2447 对 + 港→澳 798 对</div>

<div class="kpi">
<div><b style="color:#5b8def">0</b><span>通过 Bonferroni</span></div>
<div><b>0.0046</b><span>最小 p</span></div>
<div><b style="color:#58d68d">0</b><span>p&lt;0.001 的个数</span></div>
</div>

<div class="card">
<div class="ttl">一、穷举范围</div>
<div class="big">
12 个肖的每一种分法都算了：单肖、双肖、三肖……一直到 11 肖，共 <b>4096 种</b>（含家野、天地、前后、阴阳、五行以及所有没名字的怪组合）。<br><br>
每种都检验同一件事：<span style="color:#e8eaf0">上期落在这一组里，会不会让本期更容易 / 更难落在同一组里</span>。2×2 表，卡方。
</div>
</div>

<div class="card">
<div class="ttl">二、4096 个 p 值的分布</div>
<div class="desc">如果真有规律，左侧应该堆起来</div>
{CH}
<div class="note">左侧不堆，反而比均匀线矮——p<0.05 的只有 124 个（澳自身）和 90 个（港→澳），远少于按 4096 次算的 205。原因不是“更独立”，是这 4096 个分组大量重叠（一个 6 肖组里套着 6 个 5 肖组），真独立的检验数大概只有一两百。</div>
</div>

<div class="card">
<div class="ttl">三、最“像有规律”的 10 个</div>
<table>
<tr><th style="text-align:left">数据</th><th>肖数</th><th>组</th><th>p</th></tr>
{rows}
</table>
<div class="note">最小的 0.00464（牛虎龙）在 4096 次里排名第一，Bonferroni 阈值是 0.05/4096 = 0.0000122，差 400 倍。<br><br>而且它的“本期覆盖率 25.5%、上期覆盖率 25.5%”——两期覆盖率一模一样，说明这一组根本没有倾斜。</div>
</div>

<div class="card">
<div class="ttl">四、结论</div>
<div class="big">
把 12 个肖能做的分法<b>全试了一遍</b>，一个都没过。<br><br>
更关键的是<b>连尾部都没有</b>——p&lt;0.001 的一个都没有（按随机该有 4 个）。真正的信号会在尾部堆起来，这里尾部是空的。<br><br>
六合彩讲的那些属性（家野、天地、前后、阴阳、五行），加上所有没名字的组合，加起来就是一个东西：<b>把 12 个肖重新分堆</b>。分堆之后覆盖率就是那一堆的大小，一分不多。
</div>
</div>
</div></body></html>"""
open("穷举生肖属性.html","w",encoding="utf-8").write(html)
print("ok",len(html))
