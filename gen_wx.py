# -*- coding: utf-8 -*-
B="#5b8def"; R="#ff6b7a"; G="#58d68d"; O="#ffb347"; GRID="#252b36"; TXT="#7d8494"
def svg_body(inner,W,H): return f'<svg viewBox="0 0 {W} {H}" width="100%" style="display:block">'+inner+'</svg>'

# 图1 五行关系命中率
rels=[("生我",8.74),("我克",8.58),("我生",8.44),("克我",8.08),("比和",7.83)]
W,H=340,150; L,T=64,14; BW=W-L-40; rh=22
s=[]
for i,(k,v) in enumerate(rels):
    y=T+i*rh
    w=(v-7.5)/(9.2-7.5)*BW
    s.append(f'<text x="{L-6}" y="{y+13}" fill="#a8afbe" font-size="10" text-anchor="end">{k}</text>')
    s.append(f'<rect x="{L}" y="{y}" width="{w:.1f}" height="16" fill="{B if v>=8.33 else "#3a4150"}" rx="3"/>')
    s.append(f'<text x="{L+w+6:.0f}" y="{y+12}" fill="#e8eaf0" font-size="10" font-weight="600">{v:.2f}%</text>')
x8=L+(8.33-7.5)/(9.2-7.5)*BW
s.append(f'<line x1="{x8:.0f}" y1="{T-6}" x2="{x8:.0f}" y2="{T+rh*5-4}" stroke="{O}" stroke-dasharray="3 3"/>')
s.append(f'<text x="{x8:.0f}" y="{H-6}" fill="{O}" font-size="9" text-anchor="middle">理论 8.33%</text>')
CH1=svg_body("".join(s),W,H)

# 图2 阶梯双线
fix=[80.39,83.66,86.85,90.60,93.79,97.47]; wx=[80.39,84.40,87.91,90.93,94.44,97.96]
W2,H2=340,210; L2,R2,T2,B2=36,14,16,32
def fy(v): return H2-B2-(v-78)/(100-78)*(H2-B2-T2)
def fx(i): return L2+i/5*(W2-L2-R2)
s=[f'<svg viewBox="0 0 {W2} {H2}" width="100%" style="display:block">']
for gv in [80,85,90,95,100]:
    s.append(f'<line x1="{L2}" y1="{fy(gv):.1f}" x2="{W2-R2}" y2="{fy(gv):.1f}" stroke="{GRID}"/>')
    s.append(f'<text x="{L2-6}" y="{fy(gv)+3.5:.1f}" fill="{TXT}" font-size="9" text-anchor="end">{gv}</text>')
s.append(f'<line x1="{L2}" y1="{fy(90):.1f}" x2="{W2-R2}" y2="{fy(90):.1f}" stroke="{O}" stroke-dasharray="3 3" opacity=".5"/>')
for arr,col,wdt,op in [(fix,"#6b7280",1.6,.85),(wx,R,2.4,1)]:
    p=" ".join(f"{fx(i):.1f},{fy(v):.1f}" for i,v in enumerate(arr))
    s.append(f'<polyline points="{p}" fill="none" stroke="{col}" stroke-width="{wdt}" opacity="{op}"/>')
for i,v in enumerate(wx):
    s.append(f'<circle cx="{fx(i):.1f}" cy="{fy(v):.1f}" r="3.4" fill="{R}"/>')
    s.append(f'<text x="{fx(i):.1f}" y="{fy(v)-9:.1f}" fill="#e8eaf0" font-size="9" font-weight="600" text-anchor="middle">{v:.1f}</text>')
    s.append(f'<text x="{fx(i):.1f}" y="{H2-12}" fill="{TXT}" font-size="9" text-anchor="middle">{i}</text>')
s.append(f'<text x="{W2/2}" y="{H2-1}" fill="#4d5361" font-size="8" text-anchor="middle">k = 第 1 期空时第 2 期补几个肖</text>')
s.append("</svg>"); CH2="".join(s)

# 图3 分年 k=3
yr=[2020,2021,2022,2023,2024,2025,2026]; v3=[88.97,89.56,88.52,91.76,86.34,96.17,95.18]
W3,H3=340,180; L3,R3,T3,B3=36,12,14,34
gw=(W3-L3-R3)/7
def fy3(v): return H3-B3-(v-84)/(98-84)*(H3-B3-T3)
s=[f'<svg viewBox="0 0 {W3} {H3}" width="100%" style="display:block">']
for gv in [85,90,95]:
    s.append(f'<line x1="{L3}" y1="{fy3(gv):.1f}" x2="{W3-R3}" y2="{fy3(gv):.1f}" stroke="{GRID}"/>')
    s.append(f'<text x="{L3-6}" y="{fy3(gv)+3.5:.1f}" fill="{TXT}" font-size="9" text-anchor="end">{gv}</text>')
for i,v in enumerate(v3):
    x=L3+gw*i+gw/2-11
    s.append(f'<rect x="{x:.1f}" y="{fy3(v):.1f}" width="22" height="{H3-B3-fy3(v):.1f}" fill="{G if v>=90 else B}" rx="2.5" opacity=".9"/>')
    s.append(f'<text x="{x+11:.1f}" y="{fy3(v)-4:.1f}" fill="#c8cdd8" font-size="8.5" text-anchor="middle">{v:.1f}</text>')
    s.append(f'<text x="{x+11:.1f}" y="{H3-18}" fill="{TXT}" font-size="8.5" text-anchor="middle">{str(yr[i])[2:]}</text>')
s.append(f'<text x="{W3/2}" y="{H3-4}" fill="#4d5361" font-size="8" text-anchor="middle">k=3 · 七年最低 86.34%</text>')
s.append("</svg>"); CH3="".join(s)

html=f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>五行检验</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;padding:14px 12px 36px;background:#0f1116;color:#e8eaf0;line-height:1.55;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}}
.wrap{{max-width:880px;margin:0 auto}}h1{{font-size:17px;margin:0 0 3px}}
.sub{{font-size:12px;color:#7d8494;margin-bottom:12px}}
.card{{background:#171a21;border:1px solid #232833;border-radius:12px;padding:13px;margin-bottom:11px}}
.ttl{{font-size:13px;font-weight:600;margin-bottom:2px}}.desc{{font-size:11px;color:#767d8d;margin-bottom:8px}}
.lg{{display:flex;gap:14px;font-size:10.5px;color:#7d8494;margin:4px 0}}
.lg i{{display:inline-block;width:10px;height:3px;border-radius:2px;margin-right:4px;vertical-align:middle}}
.note{{font-size:11px;color:#6b7280;margin-top:9px;line-height:1.75}}
.kpi{{display:flex;gap:8px;margin-bottom:10px}}
.kpi div{{flex:1;background:#12151b;border-radius:8px;padding:9px 6px;text-align:center}}
.kpi b{{display:block;font-size:16px;font-variant-numeric:tabular-nums}}
.kpi span{{font-size:10px;color:#6f7686}}
table{{width:100%;border-collapse:collapse;font-size:11.5px}}
th,td{{padding:5px 4px;text-align:center;border-bottom:1px solid #20252f}}
th{{color:#7d8494;font-weight:500;font-size:10.5px}}
td.hi{{color:#ff6b7a;font-weight:700}}
.bad{{color:#6b7280}}.ok{{color:#ff6b7a}}
</style></head><body><div class="wrap">
<h1>每日五行 · 检验结果</h1>
<div class="sub">2448 期 · 日柱干支 · 60 甲子</div>

<div class="kpi">
<div><b style="color:#6b7280">p=0.47</b><span>日干五行→特肖</span></div>
<div><b style="color:#6b7280">p=0.89</b><span>日支五行→特肖</span></div>
<div><b style="color:#ff6b7a">90.93%</b><span>补肖 k=3 · 6.98 肖</span></div>
</div>

<div class="card">
<div class="ttl">一、五行关系单独看：没信号</div>
<div class="desc">特肖落在五类关系里的比例，虚线是 8.33% 理论值</div>
{CH1}
<div class="note">生我 8.74% 是最高的一格，也只到 +1.1σ，卡方 p=0.47。62 种关系组合穷举下来，5 肖的只有 66%，7 肖的 83.74%，全都低于同肖数的固定组合。</div>
</div>

<div class="card">
<div class="ttl">二、唯一用上的地方：排补肖顺序</div>
<div class="desc">第 1 期空于第 2 期补 k 个，补谁按日干五行的「生我」优先</div>
<div class="lg"><span><i style="background:#6b7280"></i>固定顺序</span><span><i style="background:#ff6b7a"></i>五行顺序</span></div>
{CH2}
<div class="note">五行序比固定序高 0.33 个点，逐组比对是五行独中 46 组、固定独中 42 组，z=+0.43。这个差在噪声里，不能说五行有用。真正的提升来自 k=3 这个补肖机制本身——7 肖以内第一次过 90%。</div>
</div>

<div class="card">
<div class="ttl">三、k=3 分年</div>
<div class="desc">七年全部 86% 以上</div>
{CH3}
</div>

<div class="card">
<div class="ttl">四、阶梯全表</div>
<table>
<tr><th>k</th><th>固定序</th><th>五行序</th><th>均肖</th></tr>
<tr><td>0</td><td>80.39%</td><td>80.39%</td><td>6.29</td></tr>
<tr><td>1</td><td>83.66%</td><td>84.40%</td><td>6.52</td></tr>
<tr><td>2</td><td>86.85%</td><td>87.91%</td><td>6.75</td></tr>
<tr><td>3</td><td>90.60%</td><td class="hi">90.93%</td><td class="hi">6.98</td></tr>
<tr><td>4</td><td>93.79%</td><td>94.44%</td><td>7.21</td></tr>
<tr><td>5</td><td>97.47%</td><td>97.96%</td><td>7.44</td></tr>
</table>
<div class="note">k=0 是只买底组+本命肖。k=3 是两期一组、第 1 期没中就第 2 期补 3 个肖，第 1 期中了不补。</div>
</div>

<div class="card">
<div class="ttl">五、下期</div>
<div class="note" style="margin-top:2px">
334 期 · 11-30 周一 · 戊申日（土）<br>
<b style="color:#e8eaf0">7 肖：鼠 牛 虎 兔 龙 猪 马</b><br><br>
这期是组内第 1 期，只买这 7 个。若 334 期空，335 期（12-01 己酉日）补 蛇 羊 狗，变 10 肖。
</div>
</div>

<div class="note">五行这条线是走不通的。但沿着它算出来的 k=3 阶梯是实打实的：6.98 肖 90.93%，比固定 8 肖的 90.77% 少买一个肖还高一点。</div>
</div></body></html>"""
open("五行检验.html","w",encoding="utf-8").write(html)
print("ok",len(html))
