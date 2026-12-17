# -*- coding: utf-8 -*-
import json, math
d=json.load(open("rel.json"))
rows=[]
for tag,lst in [("A",d["a"]),("B",d["b"])]:
    for o in lst:
        if o["p"] is not None: rows.append((tag,o["k"],o["stat"],o["df"],o["p"]))
rows.sort(key=lambda r:r[4])
n=len(rows)
W=340; L=118; Rr=42; T=16; rh=17
H=T+rh*n+22
def X(p):
    lg=max(-3.0,min(0.0,math.log10(max(p,1e-3))))
    return L+(lg+3)/3*(W-L-Rr)
s=[f'<svg viewBox="0 0 {W} {H}" width="100%" style="display:block">']
for gv,lab in [(0.001,".001"),(0.01,".01"),(0.05,".05"),(0.5,".5"),(1,"1")]:
    s.append(f'<line x1="{X(gv):.1f}" y1="{T-6}" x2="{X(gv):.1f}" y2="{T+rh*n-4}" stroke="{"#7a3038" if gv==0.05 else "#232833"}" stroke-width="{1.2 if gv==0.05 else 1}" stroke-dasharray="{"3 3" if gv==0.05 else "0"}"/>')
    s.append(f'<text x="{X(gv):.1f}" y="{T-9}" fill="{"#c96a76" if gv==0.05 else "#4d5361"}" font-size="8" text-anchor="middle">{lab}</text>')
for i,(tag,k,stat,df,p) in enumerate(rows):
    y=T+i*rh+rh/2
    x=X(p)
    col="#ff6b7a" if p<0.05 else "#5b8def"
    s.append(f'<text x="{L-5}" y="{y+3.5}" fill="#a8afbe" font-size="8.4" text-anchor="end">{tag}·{k}</text>')
    s.append(f'<line x1="{L}" y1="{y}" x2="{x:.1f}" y2="{y}" stroke="{col}" stroke-width="1.2" opacity=".35"/>')
    s.append(f'<circle cx="{x:.1f}" cy="{y}" r="3.4" fill="{col}"/>')
    s.append(f'<text x="{x+6:.1f}" y="{y+3.2}" fill="{"#ff8b98" if p<0.05 else "#6f7686"}" font-size="7.6">{p:.3f}</text>')
s.append(f'<text x="{W/2}" y="{H-4}" fill="#4d5361" font-size="7.6" text-anchor="middle">对数轴 · 虚线 0.05 · 只有 1 个点在左侧</text>')
s.append("</svg>"); CH="".join(s)

trs=""
for tag,k,stat,df,p in rows:
    cls="warn" if p<0.05 else "ok"
    trs+=f'<tr><td class="a"><span class="tag">{tag}</span>{k}</td><td>{stat}</td><td>{df}</td><td class="{cls}">{p:.4f}</td></tr>'

html=f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>两彩关联</title>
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
td.a{{text-align:left;color:#b9c0cf}}.tag{{display:inline-block;width:11px;height:11px;line-height:11px;text-align:center;border-radius:3px;font-size:7.5px;margin-right:4px;background:#232833;color:#8b93a3}}
td.ok{{color:#58d68d;font-variant-numeric:tabular-nums}}
td.warn{{color:#ff6b7a;font-weight:700;font-variant-numeric:tabular-nums}}
.big{{font-size:12px;color:#c9d0dd;line-height:1.85}}.big b{{color:#ff6b7a}}
</style></head><body><div class="wrap">
<h1>港彩 vs 澳彩 · 关联检验</h1>
<div class="sub">798 对 · 2020-09 至 2026-11 · 20 个维度</div>

<div class="kpi">
<div><b style="color:#5b8def">0 / 20</b><span>显著关联（校正后）</span></div>
<div><b style="color:#ff6b7a">0.018</b><span>最小 p 值</span></div>
<div><b>798</b><span>对齐样本</span></div>
</div>

<div class="card">
<div class="ttl">一、怎么对<i style="font-style:normal;color:#767d8d;font-size:11px">（两种对齐）</i></div>
<div class="big">
<b style="color:#e8eaf0">A · 同日对齐</b>：同一天两边都开的，798 对。<br>
<b style="color:#e8eaf0">B · 港→澳次日</b>：港彩某期开完，看澳彩第二天，798 对。
</div>
</div>

<div class="card">
<div class="ttl">二、20 个维度的 p 值</div>
<div class="desc">A=同日对齐　B=港期→澳次日　对数轴，越靠左越像有关联</div>
{CH}
</div>

<div class="card">
<div class="ttl">三、全表</div>
<table>
<tr><th style="text-align:left">A同日 / B次日</th><th>统计量</th><th>df/n</th><th>p</th></tr>
{trs}
</table>
<div class="note">20 次检验，Bonferroni 阈值 0.05/20 = <b style="color:#e8eaf0">0.0025</b>。最小那个 0.0182 是“大小”，出现一个低于 0.05 的结果本来就是 20 次的期望值（1 个）。</div>
</div>

<div class="card">
<div class="ttl">四、逐项看</div>
<div class="big">
<b style="color:#e8eaf0">特肖</b>：同日 p=0.73、次日 p=0.61。两张 12×12 表都跟随机生成的一样。<br><br>
<b style="color:#e8eaf0">特码数值</b>：r=−0.007 和 +0.025。一个几乎为零，一个弱到没有。同日差值均值 16.92，理论 16.33。<br><br>
<b style="color:#e8eaf0">波色</b>：同日 p=0.12、次日 p=0.053。次日那个差一点，但 3×3 表只有 4 个自由度，一两个格子抖一下就到 0.05。<br><br>
<b style="color:#e8eaf0">单双 / 大小</b>：0.73 / 0.99 和 0.35 / 0.018。同上，20 次里必有一个撞线。<br><br>
<b style="color:#e8eaf0">交叉落号</b>：澳彩特码落进港彩 6 个平码的 11.03%（理论 12.24），港彩落进澳彩的 12.03%。两边都略低，说明连“互相蹭号”都没有。
</div>
</div>

<div class="card">
<div class="ttl">五、结论</div>
<div class="big">
20 个维度、两种对齐、1596 个配对，<b>没有一个维度在多重比较后站得住</b>。<br><br>
唯一能说的是：两彩的特码落在对方平码里的比例都低于理论值（11.0% 和 12.0% vs 12.24%），方向一致地偏“互斥”——但 p 分别是 0.33 和 0.91，纯噪声。<br><br>
港彩开马、尾 3 也好，开什么也好，澳彩那边该开什么开什么。
</div>
</div>
</div></body></html>"""
open("两彩关联检验.html","w",encoding="utf-8").write(html)
print("ok",len(html))
