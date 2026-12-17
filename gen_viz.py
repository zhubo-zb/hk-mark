import json
D=json.load(open("viz_data.json"))
BLUE="#5b8def"; RED="#ff6b7a"; GRN="#58d68d"; ORG="#ffb347"; GRID="#252b36"; TXT="#7d8494"

# ---------- 图1 阶梯 ----------
W,H=340,205; L,R,T,B=40,16,16,32
xs=[6.0,6.27,7.0,8.0]; ys=[v[2]*100 for v in D["ladder"]]
def fx(v): return L+(v-5.8)/(8.2-5.8)*(W-L-R)
def fy(v): return H-B-(v-70)/(95-70)*(H-B-T)
s=[f'<svg viewBox="0 0 {W} {H}" width="100%" style="display:block">']
for gv in [70,75,80,85,90,95]:
    s.append(f'<line x1="{L}" y1="{fy(gv):.1f}" x2="{W-R}" y2="{fy(gv):.1f}" stroke="{GRID}"/>')
    s.append(f'<text x="{L-6}" y="{fy(gv)+3.5:.1f}" fill="{TXT}" font-size="9" text-anchor="end">{gv}</text>')
s.append(f'<line x1="{L}" y1="{fy(80):.1f}" x2="{W-R}" y2="{fy(80):.1f}" stroke="{ORG}" stroke-dasharray="3 3" opacity=".55"/>')
s.append(f'<text x="{W-R}" y="{fy(80)-4:.1f}" fill="{ORG}" font-size="8.5" text-anchor="end">80%</text>')
pts=" ".join(f"{fx(x):.1f},{fy(y):.1f}" for x,y in zip(xs,ys))
s.append(f'<polyline points="{pts}" fill="none" stroke="{RED}" stroke-width="2"/>')
for x,y,lab in zip(xs,ys,["6.00 肖","6.27 肖","7 肖","8 肖"]):
    s.append(f'<circle cx="{fx(x):.1f}" cy="{fy(y):.1f}" r="3.6" fill="{RED}"/>')
    s.append(f'<text x="{fx(x):.1f}" y="{fy(y)-9:.1f}" fill="#e8eaf0" font-size="9.5" font-weight="600" text-anchor="middle">{y:.2f}%</text>')
    s.append(f'<text x="{fx(x):.1f}" y="{H-12}" fill="{TXT}" font-size="8.5" text-anchor="middle">{lab}</text>')
s.append("</svg>"); CH1="".join(s)

# ---------- 图2 分年柱 ----------
W2,H2=340,215; L2,R2,T2,B2=34,10,14,34
years=[r[0] for r in D["years"]]; gw=(W2-L2-R2)/len(years)
def fy2(v): return H2-B2-(v-68)/(94-68)*(H2-B2-T2)
s=[f'<svg viewBox="0 0 {W2} {H2}" width="100%" style="display:block">']
for gv in [70,75,80,85,90]:
    s.append(f'<line x1="{L2}" y1="{fy2(gv):.1f}" x2="{W2-R2}" y2="{fy2(gv):.1f}" stroke="{GRID}"/>')
    s.append(f'<text x="{L2-5}" y="{fy2(gv)+3.5:.1f}" fill="{TXT}" font-size="9" text-anchor="end">{gv}</text>')
bw=7.2; gap=1.4
cols=[BLUE,GRN,RED]
for i,r in enumerate(D["years"]):
    x0=L2+gw*i+gw/2-(bw*3+gap*2)/2
    for j in range(3):
        v=r[j+1]; bx=x0+j*(bw+gap)
        s.append(f'<rect x="{bx:.1f}" y="{fy2(v):.1f}" width="{bw:.1f}" height="{H2-B2-fy2(v):.1f}" fill="{cols[j]}" rx="1.5" opacity="{0.95 if j==1 else 0.55}"/>')
    s.append(f'<text x="{L2+gw*i+gw/2:.1f}" y="{H2-20}" fill="{TXT}" font-size="8.5" text-anchor="middle">{str(r[0])[2:]}</text>')
    s.append(f'<text x="{L2+gw*i+gw/2:.1f}" y="{H2-8}" fill="#4d5361" font-size="7.5" text-anchor="middle">年</text>')
s.append("</svg>"); CH2="".join(s)

# ---------- 图3 滚动 ----------
W3,H3=340,190; L3,R3,T3,B3=34,10,16,22
rl=D["rolling"]; N=len(rl)
def fy3(v): return H3-B3-(v-65)/(92-65)*(H3-B3-T3)
def fx3(i): return L3+i/(N-1)*(W3-L3-R3)
s=[f'<svg viewBox="0 0 {W3} {H3}" width="100%" style="display:block">']
for gv in [70,75,80,85,90]:
    s.append(f'<line x1="{L3}" y1="{fy3(gv):.1f}" x2="{W3-R3}" y2="{fy3(gv):.1f}" stroke="{GRID}"/>')
    s.append(f'<text x="{L3-5}" y="{fy3(gv)+3.5:.1f}" fill="{TXT}" font-size="9" text-anchor="end">{gv}</text>')
for j,col in [(1,BLUE),(2,RED),(3,GRN)]:
    pts=" ".join(f"{fx3(i):.1f},{fy3(r[j]):.1f}" for i,r in enumerate(rl))
    s.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{2.2 if j==2 else 1.2}" opacity="{1 if j==2 else .5}"/>')
s.append(f'<text x="{W3-R3}" y="{H3-8}" fill="{TXT}" font-size="8.5" text-anchor="end">每 100 组一段 · 共 {N} 段</text>')
s.append("</svg>"); CH3="".join(s)

# ---------- 图4 命中构成 ----------
d2,m1,e0=D["split"]; tot=d2+m1+e0
W4,H4=340,64
x=0; out=[f'<svg viewBox="0 0 {W4} {H4}" width="100%" style="display:block">']
for v,lab,col in [(d2,"双中",GRN),(m1,"中一期",BLUE),(e0,"全空",RED)]:
    w=v/tot*W4
    out.append(f'<rect x="{x:.1f}" y="4" width="{w:.1f}" height="26" fill="{col}" opacity=".85" rx="2"/>')
    pct=v/tot*100
    out.append(f'<text x="{x+w/2:.1f}" y="21" fill="#0f1116" font-size="10" font-weight="700" text-anchor="middle">{pct:.1f}%</text>')
    out.append(f'<text x="{x+w/2:.1f}" y="45" fill="{TXT}" font-size="9" text-anchor="middle">{lab} {v}</text>')
    x+=w
out.append(f'<text x="{W4/2}" y="60" fill="#4d5361" font-size="8.5" text-anchor="middle">新方案 1224 组的命中构成</text>')
out.append("</svg>"); CH4="".join(out)

# ---------- 图5 49 码池 ----------
W5,H5=340,342; cell=40
nm={}
for z,lst in D["poolnums"].items():
    for x_ in lst: nm[x_]=z
sel=set(["鼠","牛","虎","兔","龙","猪"]); bm="马"
s=[f'<svg viewBox="0 0 {W5} {H5}" width="100%" style="display:block">']
for num in range(1,50):
    z=nm[num]; idx=num-1; r=idx//7; c=idx%7
    x=15+c*45; y=8+r*45
    if z==bm: fill="#ffb347"; op="1"; tcol="#1a1206"
    elif z in sel: fill="#5b8def"; op="1"; tcol="#0d1220"
    else: fill="#222732"; op="1"; tcol="#4d5361"
    s.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell-5}" fill="{fill}" opacity="{op}" rx="4"/>')
    s.append(f'<text x="{x+cell/2:.1f}" y="{y+16}" fill="{tcol}" font-size="10.5" font-weight="700" text-anchor="middle">{num:02d}</text>')
    s.append(f'<text x="{x+cell/2:.1f}" y="{y+27}" fill="{tcol}" font-size="8" text-anchor="middle" opacity=".9">{z}</text>')
s.append(f'<text x="{W5/2}" y="{H5-8}" fill="{TXT}" font-size="8.5" text-anchor="middle">橙=本命肖马（5码） · 蓝=底组6肖 · 灰=不买</text>')
s.append("</svg>"); CH5="".join(s)

html=f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>统计数据可视化</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;padding:14px 12px 40px;background:#0f1116;color:#e8eaf0;line-height:1.5;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}}
.wrap{{max-width:880px;margin:0 auto}}h1{{font-size:17px;margin:0 0 4px}}
.sub{{font-size:12px;color:#7d8494;margin-bottom:12px}}
.card{{background:#171a21;border:1px solid #232833;border-radius:12px;padding:13px;margin-bottom:11px}}
.ttl{{font-size:13px;font-weight:600;margin-bottom:2px}}.desc{{font-size:11px;color:#767d8d;margin-bottom:6px}}
.lg{{display:flex;gap:12px;flex-wrap:wrap;font-size:10.5px;color:#7d8494;margin:6px 0 2px}}
.lg i{{display:inline-block;width:9px;height:3px;border-radius:2px;margin-right:4px;vertical-align:middle}}
.note{{font-size:11px;color:#666d7d;margin-top:9px;line-height:1.7}}
.kpi{{display:flex;gap:8px;margin-bottom:10px}}
.kpi div{{flex:1;background:#12151b;border-radius:8px;padding:8px 6px;text-align:center}}
.kpi b{{display:block;font-size:15px;font-variant-numeric:tabular-nums}}
.kpi span{{font-size:10px;color:#6f7686}}
</style></head><body><div class="wrap">
<h1>统计数据</h1>
<div class="sub">2448 期 · 1224 组两期 · 底组 鼠牛虎兔龙猪</div>

<div class="kpi">
<div><b style="color:#ff6b7a">80.39%</b><span>两期至少中一期</span></div>
<div><b style="color:#58d68d">82.52%</b><span>2024-26 样本外</span></div>
<div><b style="color:#ffd479">6.27</b><span>平均肖数 / 期</span></div>
</div>

<div class="card">
<div class="ttl">肖数—命中率曲线</div>
<div class="desc">每多买一点覆盖，命中率怎么涨</div>
{CH1}
<div class="note">6.00 → 6.27 肖只多 0.27，换 2.94 个点；6.27 → 7.00 多 0.73 肖，换 4.33 个点。</div>
</div>

<div class="card">
<div class="ttl">分年对比</div>
<div class="desc">纯底组 / 新方案 / 固定七肖</div>
<div class="lg"><span><i style="background:{BLUE}"></i>纯底组 6 肖</span><span><i style="background:{GRN}"></i>新方案（底组+本命肖）</span><span><i style="background:{RED}"></i>固定七肖</span></div>
{CH2}
<div class="note">2020–2024 本命肖都在底组里，绿柱与蓝柱重合；2025 蛇、2026 马 落到底组外，绿柱才跳起来。红柱（固定七肖）常年更稳，但多花 0.73 肖。</div>
</div>

<div class="card">
<div class="ttl">滚动 100 组命中率</div>
<div class="desc">看新方案是不是靠某一段撑起来的</div>
<div class="lg"><span><i style="background:{RED}"></i>新方案</span><span><i style="background:{BLUE}"></i>纯底组</span><span><i style="background:{GRN}"></i>固定七肖</span></div>
{CH3}
<div class="note">红线全程压在蓝线之上或与之重合，没有靠单段拉高。最后一段（2026 下半年）红线 87.5%。</div>
</div>

<div class="card">
<div class="ttl">命中构成</div>
<div class="desc">新方案的 1224 组怎么分布的</div>
{CH4}
<div class="note">双中 342 组、只中一期 642 组、全空 240 组。对比旧方案的 294 / 657 / 273，全空少了 33 组。</div>
</div>

<div class="card">
<div class="ttl">49 码池</div>
<div class="desc">下期实际买的 29 码</div>
{CH5}
</div>

<div class="note">所有数字都是从 ao_all.json 全量回放算出，没有抽样。图上的线是真实逐期命中率，不是模型拟合值。</div>
</div></body></html>"""
open("统计数据可视化.html","w",encoding="utf-8").write(html)
print("ok",len(html))
