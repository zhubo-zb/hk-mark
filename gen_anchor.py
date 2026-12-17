# -*- coding: utf-8 -*-
B="#5b8def"; R="#ff6b7a"; G="#58d68d"; O="#ffb347"; GRID="#252b36"; TXT="#7d8494"
dist=[(0,7.68,8.33,94),(1,15.20,16.67,186),(2,16.01,16.67,196),(3,17.57,16.67,215),(4,18.14,16.67,222),(5,16.34,16.67,200),(6,9.07,8.33,111)]
# 图1 距离分布
dist=[(0,7.68,8.33,94),(1,15.20,16.67,186),(2,16.01,16.67,196),(3,17.57,16.67,215),(4,18.14,16.67,222),(5,16.34,16.67,200),(6,9.07,8.33,111)]
W,H=340,200; L,R2,T,Bm=34,10,18,30
def fy(v): return H-Bm-v/20*(H-Bm-T)
gw=(W-L-R2)/7
s=[f'<svg viewBox="0 0 {W} {H}" width="100%" style="display:block">']
for gv in [0,5,10,15,20]:
    s.append(f'<line x1="{L}" y1="{fy(gv):.1f}" x2="{W-R2}" y2="{fy(gv):.1f}" stroke="{GRID}"/>')
    s.append(f'<text x="{L-5}" y="{fy(gv)+3.5:.1f}" fill="{TXT}" font-size="9" text-anchor="end">{gv}%</text>')
for i,(d,p,e,c) in enumerate(dist):
    x=L+gw*i+gw/2
    s.append(f'<rect x="{x-9:.1f}" y="{fy(p):.1f}" width="18" height="{H-Bm-fy(p):.1f}" fill="{O if abs(p-e)>1.5 else B}" rx="2" opacity=".88"/>')
    s.append(f'<text x="{x:.1f}" y="{fy(p)-4:.1f}" fill="#c8cdd8" font-size="8.5" text-anchor="middle">{p:.1f}</text>')
    s.append(f'<line x1="{x-13:.1f}" y1="{fy(e):.1f}" x2="{x+13:.1f}" y2="{fy(e):.1f}" stroke="#e8eaf0" stroke-width="1.4" opacity=".75"/>')
    s.append(f'<text x="{x:.1f}" y="{H-16}" fill="{TXT}" font-size="9" text-anchor="middle">{d}</text>')
s.append(f'<text x="{W/2}" y="{H-3}" fill="#4d5361" font-size="8" text-anchor="middle">环形跨度（白色短横＝理论值）</text>')
s.append("</svg>"); CH1="".join(s)

# 图2 环形补 k vs 五行补 k
rin=[83.50,86.68,91.42,94.04,96.49]; wx=[84.40,87.91,90.93,94.44,97.96]
W2,H2=340,200; L2,R3,T2,B2=36,12,14,30
def fy2(v): return H2-B2-(v-80)/(100-80)*(H2-B2-T2)
def fx2(i): return L2+i/4*(W2-L2-R3)
s=[f'<svg viewBox="0 0 {W2} {H2}" width="100%" style="display:block">']
for gv in [80,85,90,95,100]:
    s.append(f'<line x1="{L2}" y1="{fy2(gv):.1f}" x2="{W2-R3}" y2="{fy2(gv):.1f}" stroke="{GRID}"/>')
    s.append(f'<text x="{L2-5}" y="{fy2(gv)+3.5:.1f}" fill="{TXT}" font-size="9" text-anchor="end">{gv}</text>')
for arr,col,w,op in [(wx,"#6b7280",1.6,.8),(rin,R,2.4,1)]:
    p=" ".join(f"{fx2(i):.1f},{fy2(v):.1f}" for i,v in enumerate(arr))
    s.append(f'<polyline points="{p}" fill="none" stroke="{col}" stroke-width="{w}" opacity="{op}"/>')
for i,v in enumerate(rin):
    s.append(f'<circle cx="{fx2(i):.1f}" cy="{fy2(v):.1f}" r="3.4" fill="{R}"/>')
    s.append(f'<circle cx="{fx2(i):.1f}" cy="{fy2(wx[i]):.1f}" r="2.2" fill="#6b7280"/>')
    ox = 12 if i==0 else 0
    s.append(f'<text x="{fx2(i)+ox:.1f}" y="{fy2(v)-8:.1f}" fill="#e8eaf0" font-size="9" font-weight="600" text-anchor="{"start" if i==0 else "middle"}">{v:.1f}</text>')
    s.append(f'<text x="{fx2(i):.1f}" y="{H2-12}" fill="{TXT}" font-size="9" text-anchor="middle">{i+1}</text>')
s.append(f'<text x="{W2/2}" y="{H2-1}" fill="#4d5361" font-size="8" text-anchor="middle">k ＝ 空时补几个肖</text>')
s.append("</svg>"); CH2="".join(s)

html=f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>锚点法</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;padding:14px 12px 36px;background:#0f1116;color:#e8eaf0;line-height:1.55;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}}
.wrap{{max-width:880px;margin:0 auto}}h1{{font-size:17px;margin:0 0 3px}}
.sub{{font-size:12px;color:#7d8494;margin-bottom:12px}}
.card{{background:#171a21;border:1px solid #232833;border-radius:12px;padding:13px;margin-bottom:11px}}
.ttl{{font-size:13px;font-weight:600;margin-bottom:2px}}.desc{{font-size:11px;color:#767d8d;margin-bottom:8px}}
.note{{font-size:11px;color:#6b7280;margin-top:9px;line-height:1.75}}
.lg{{display:flex;gap:13px;font-size:10.5px;color:#7d8494;margin:3px 0 6px}}
.lg i{{display:inline-block;width:10px;height:3px;border-radius:2px;margin-right:4px;vertical-align:middle}}
.kpi{{display:flex;gap:8px;margin-bottom:10px}}
.kpi div{{flex:1;background:#12151b;border-radius:8px;padding:9px 5px;text-align:center}}
.kpi b{{display:block;font-size:15px;font-variant-numeric:tabular-nums}}
.kpi span{{font-size:9.5px;color:#6f7686}}
table{{width:100%;border-collapse:collapse;font-size:11px}}
th,td{{padding:5px 3px;text-align:center;border-bottom:1px solid #20252f}}
th{{color:#7d8494;font-weight:500;font-size:10px}}
td.hi{{color:#ff6b7a;font-weight:700}}
td.lo{{color:#6b7280}}
</style></head><body><div class="wrap">
<h1>锚点法</h1>
<div class="sub">以第 1 期特肖为锚 · 1224 组</div>

<div class="kpi">
<div><b style="color:#ffb347">z=1.38</b><span>最大偏离（跨 4）</span></div>
<div><b style="color:#ff6b7a">91.42%</b><span>环形 k=3 · 6.98 肖</span></div>
<div><b style="color:#6b7280">+0.49</b><span>比五行序高</span></div>
</div>

<div class="card">
<div class="ttl">一、先看锚点有没有用</div>
<div class="desc">第 1 期开出某肖，第 2 期离它多远</div>
{CH1}
<div class="note">七个跨度全部贴着理论线走。最高的是跨 4（18.14% vs 理论 16.67%，z=+1.38），最低的是跨 0 连肖（7.68% vs 8.33%，z=-0.83）。七个格子一起看，这个 z 值在多重比较下什么都不是。<br><br>连肖 7.68% 反而比理论低——这不是"上期出的这期还出"，是"上期出的这期换掉"。</div>
</div>

<div class="card">
<div class="ttl">二、纯锚点当第 2 期</div>
<table>
<tr><th>锚点组</th><th>肖数</th><th>第 2 期命中</th><th>理论</th></tr>
<tr><td>六合（合1）</td><td>2</td><td>15.77%</td><td>16.67%</td></tr>
<tr><td>六冲（冲1）</td><td>2</td><td>16.75%</td><td>16.67%</td></tr>
<tr><td>三合（合局）</td><td>3</td><td>25.82%</td><td>25.00%</td></tr>
<tr><td>六合+三合</td><td>4</td><td>33.91%</td><td>33.33%</td></tr>
<tr><td>六合+三合+冲</td><td>5</td><td>42.97%</td><td>41.67%</td></tr>
<tr><td>环形±1</td><td>3</td><td>22.88%</td><td>25.00%</td></tr>
<tr><td>环形±2</td><td>5</td><td>38.89%</td><td>41.67%</td></tr>
<tr><td>环形±3</td><td>7</td><td class="lo">56.45%</td><td>58.33%</td></tr>
<tr><td>环形±4</td><td>9</td><td class="lo">74.59%</td><td>75.00%</td></tr>
</table>
<div class="note">九种锚点组，命中率全等于覆盖率。最接近理论的是六冲 16.75%（理论 16.67%），差 0.08 个点。</div>
</div>

<div class="card">
<div class="ttl">三、接到补肖机制上</div>
<div class="desc">第 1 期买基准，空了第 2 期按环形距离由近到远补 k 个</div>
<div class="lg"><span><i style="background:#6b7280"></i>五行序</span><span><i style="background:#ff6b7a"></i>环形锚点</span></div>
{CH2}
<div class="note">k=3 环形是 91.42%，五行序 90.93%，高 0.49 个点、6 组。<br>
k=1 环形 83.50 &lt; 84.40、k=2 86.68 &lt; 87.91、k=4 94.04 &lt; 94.44、k=5 96.49 &lt; 97.96。<br>
五档里只有一档赢，赢的那档 z≈0.6。这是抖动，不是规律。</div>
</div>

<div class="card">
<div class="ttl">四、结论</div>
<div class="note" style="margin-top:0;color:#8b93a3">
锚点法没有增量。它唯一"有用"的地方是把 k=3 那档从 90.93 挪到 91.42，而 k 的其他四档它都比五行序差。<br><br>
但环形距离这个规则比五行简单得多：<b style="color:#e8eaf0">锚点左三右三，跳过已在组内的，补满 3 个</b>。不用算干支，下注时看一眼上期开什么就行。90.93 和 91.42 的差别不值得为它多背一套干支表。
</div>
</div>

<div class="card">
<div class="ttl">五、下期</div>
<div class="note" style="margin-top:2px">
334 期 · 11-30 周一 · 组内第 1 期<br>
<b style="color:#e8eaf0">7 肖：鼠 牛 虎 兔 龙 猪 马</b><br><br>
这期没有锚（上一组已经走完）。若 334 期空，335 期以 334 的特肖为锚，左右各取 3 个、跳过已有，补 3 个进组。
</div>
</div>
</div></body></html>"""
open("锚点法.html","w",encoding="utf-8").write(html)
print("ok",len(html))
