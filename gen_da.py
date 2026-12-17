# -*- coding: utf-8 -*-
B="#5b8def"; R="#ff6b7a"; G="#58d68d"; O="#ffb347"; GRID="#252b36"; TXT="#7d8494"
single=[("本肖",1,7.72,8.33),("＋六合",2,15.73,16.67),("＋六冲",2,16.26,16.67),
        ("三合局",3,25.12,25.00),("六合+冲",3,24.26,25.00),("六合+害",3,23.33,25.00),
        ("六合+三合",4,33.13,33.33),("冲+三合",4,33.66,33.33),
        ("合+三合+冲",5,41.67,41.67),("再加六害",6,49.26,50.00)]
two=[("本肖",1,14.62),("＋六合",2,29.25),("＋六冲",2,29.49),("三合局",3,42.89),
     ("六合+冲",3,42.65),("六合+三合",4,54.74),("冲+三合",4,55.15),
     ("合+三合+冲",5,65.52),("再加六害",6,73.37)]

# 图1 单期：横向条形
W,H=340,224; L,T=62,10; RF=46; rh=19
maxv=55
s=[f'<svg viewBox="0 0 {W} {H}" width="100%" style="display:block">']
for i,(nm,k,p,e) in enumerate(single):
    y=T+i*rh
    w=(p/maxv)*(W-L-RF); xe=L+(e/maxv)*(W-L-RF)
    s.append(f'<text x="{L-5}" y="{y+11}" fill="#a8afbe" font-size="8.6" text-anchor="end">{nm}</text>')
    s.append(f'<rect x="{L}" y="{y}" width="{w:.1f}" height="14" fill="{B}" rx="2" opacity=".85"/>')
    s.append(f'<line x1="{xe:.1f}" y1="{y-2}" x2="{xe:.1f}" y2="{y+16}" stroke="{O}" stroke-width="1.8"/>')
    s.append(f'<text x="{max(w,xe-L)+L+5:.1f}" y="{y+11}" fill="#e8eaf0" font-size="8.6" font-weight="600">{p:.2f}</text>')
s.append(f'<text x="{L}" y="{H-4}" fill="#4d5361" font-size="8">蓝条＝实测　橙线＝按肖数折算理论</text>')
s.append("</svg>"); CH1="".join(s)

# 图2 两期：x=肖数
W2,H2=340,192; L2,R3,T2,B2=40,18,16,34
def fy2(v): return H2-B2-(v-10)/(80-10)*(H2-B2-T2)
def fx2(k): return L2+(k-1)/5*(W2-L2-R3)
pt=[(2,29.25),(2,29.49),(3,42.89),(3,42.65),(4,54.74),(4,55.15)]
best={1:14.62,2:29.49,3:42.89,4:55.15,5:65.52,6:73.37}
s=[f'<svg viewBox="0 0 {W2} {H2}" width="100%" style="display:block">']
for gv in [20,40,60,80]:
    s.append(f'<line x1="{L2}" y1="{fy2(gv):.1f}" x2="{W2-R3}" y2="{fy2(gv):.1f}" stroke="{GRID}"/>')
    s.append(f'<text x="{L2-5}" y="{fy2(gv)+3.5:.1f}" fill="{TXT}" font-size="9" text-anchor="end">{gv}</text>')
pts=" ".join(f"{fx2(k):.1f},{fy2(best[k]):.1f}" for k in sorted(best))
s.append(f'<polyline points="{pts}" fill="none" stroke="{R}" stroke-width="2"/>')
for k,v in pt:
    s.append(f'<circle cx="{fx2(k):.1f}" cy="{fy2(v):.1f}" r="2.4" fill="#7a3d45"/>')
for k in sorted(best):
    s.append(f'<circle cx="{fx2(k):.1f}" cy="{fy2(best[k]):.1f}" r="3.4" fill="{R}"/>')
    tx, anc = (fx2(k)+7, "start") if k==1 else (fx2(k), "middle")
    s.append(f'<text x="{tx:.1f}" y="{fy2(best[k])-8 if k!=1 else fy2(best[k])+4:.1f}" fill="#e8eaf0" font-size="9" font-weight="600" text-anchor="{anc}">{best[k]:.1f}</text>')
    s.append(f'<text x="{fx2(k):.1f}" y="{H2-12}" fill="{TXT}" font-size="9" text-anchor="middle">{k}肖</text>')
s.append(f'<text x="{W2/2}" y="{H2-1}" fill="#4d5361" font-size="8" text-anchor="middle">暗点＝同肖数的另一个组合</text>')
s.append("</svg>"); CH2="".join(s)

# 图3 补肖序
orders=[("固定序",90.60),("环形·不含锚",91.42),("环形∩日支",90.69),
        ("环形·含锚",90.20),("日支·第1期",89.87),("日支·第2期",89.71)]
W3,H3=340,178; L3,R4,T3,B3=74,44,10,12
def fx3(v): return L3+(v-89)/(92-89)*(W3-L3-R4)
s=[f'<svg viewBox="0 0 {W3} {H3}" width="100%" style="display:block">']
for i,(nm,v) in enumerate(orders):
    y=T3+i*25
    s.append(f'<text x="{L3-5}" y="{y+11}" fill="#a8afbe" font-size="9" text-anchor="end">{nm}</text>')
    w=max(3,fx3(v)-L3)
    s.append(f'<rect x="{L3}" y="{y}" width="{w:.1f}" height="15" fill="{R if v>=91 else B if v>=90 else "#3a4150"}" rx="2.5" opacity=".9"/>')
    s.append(f'<text x="{L3+w+5:.1f}" y="{y+11}" fill="#e8eaf0" font-size="9" font-weight="600">{v:.2f}%</text>')
s.append("</svg>"); CH3="".join(s)

html=f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>日支锚点</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;padding:14px 12px 36px;background:#0f1116;color:#e8eaf0;line-height:1.55;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}}
.wrap{{max-width:880px;margin:0 auto}}h1{{font-size:17px;margin:0 0 3px}}
.sub{{font-size:12px;color:#7d8494;margin-bottom:12px}}
.card{{background:#171a21;border:1px solid #232833;border-radius:12px;padding:13px;margin-bottom:11px}}
.ttl{{font-size:13px;font-weight:600;margin-bottom:2px}}.desc{{font-size:11px;color:#767d8d;margin-bottom:8px}}
.note{{font-size:11px;color:#6b7280;margin-top:9px;line-height:1.75}}
.kpi{{display:flex;gap:8px;margin-bottom:10px}}
.kpi div{{flex:1;background:#12151b;border-radius:8px;padding:9px 5px;text-align:center}}
.kpi b{{display:block;font-size:15px;font-variant-numeric:tabular-nums}}
.kpi span{{font-size:9.5px;color:#6f7686}}
table{{width:100%;border-collapse:collapse;font-size:11px}}
th,td{{padding:5px 3px;text-align:center;border-bottom:1px solid #20252f}}
th{{color:#7d8494;font-weight:500;font-size:10px}}
td.eq{{color:#ffb347;font-weight:700}}
td.lo{{color:#6b7280}}
</style></head><body><div class="wrap">
<h1>日支锚点</h1>
<div class="sub">当天开奖日的日支 · 2448 期</div>

<div class="kpi">
<div><b style="color:#6b7280">7.72%</b><span>日支本肖（理论 8.33）</span></div>
<div><b style="color:#ffb347">41.67%</b><span>合+三合+冲 5 肖</span></div>
<div><b style="color:#6b7280">89.71%</b><span>接补肖后最好</span></div>
</div>

<div class="card">
<div class="ttl">一、日辰当值肖，先塌了</div>
<div class="desc">当天日支是什么肖，就买那个肖，看中不中</div>
{CH1}
<div class="note">本肖 7.72%，比平均 8.33% 还低。这是整个体系里第一个"低于理论"的单肖。<br><br>往后每加一层关系（六合、六冲、三合、六害），命中率就贴着理论值走一格。十种组合里最刺眼的是"六合+三合+冲"这一档——5 肖实测 <b style="color:#ffb347">41.67%</b>，理论 41.67%，小数点后两位都没差。</div>
</div>

<div class="card">
<div class="ttl">二、两期</div>
<div class="desc">每期各用自己当天的日支做锚</div>
{CH2}
<div class="note">六肖档（加六害）73.37%，跟固定六肖 77.70% 差 4.33 个点，还多花 0.05 肖。</div>
</div>

<div class="card">
<div class="ttl">三、接到补肖上，全部低于固定序</div>
<div class="desc">k=3，第 1 期空才补</div>
{CH3}
<div class="note">固定序 90.60%。用日支关系排补肖序，第 1 期排 89.87、第 2 期排 89.71，分别低 0.73 和 0.89 个点。<br><br>反倒"环形但不补锚自己"的 91.42% 是这堆里最高的——它的逻辑恰恰是反的：<b style="color:#e8eaf0">不是补有关系的，是躲开上期那个</b>。连肖 7.68% 本来就低于平均，补它等于买了个偏冷的位置。</div>
</div>

<div class="card">
<div class="ttl">四、单期明细</div>
<table>
<tr><th>组合</th><th>肖数</th><th>实测</th><th>理论</th><th>差</th></tr>
<tr><td>日支本肖</td><td>1</td><td>7.72%</td><td>8.33%</td><td class="lo">−0.61</td></tr>
<tr><td>＋六合</td><td>2</td><td>15.73%</td><td>16.67%</td><td class="lo">−0.94</td></tr>
<tr><td>＋六冲</td><td>2</td><td>16.26%</td><td>16.67%</td><td class="lo">−0.41</td></tr>
<tr><td>三合局</td><td>3</td><td>25.12%</td><td>25.00%</td><td>+0.12</td></tr>
<tr><td>六合+冲</td><td>3</td><td>24.26%</td><td>25.00%</td><td class="lo">−0.74</td></tr>
<tr><td>六合+害</td><td>3</td><td>23.33%</td><td>25.00%</td><td class="lo">−1.67</td></tr>
<tr><td>六合+三合</td><td>4</td><td>33.13%</td><td>33.33%</td><td class="lo">−0.20</td></tr>
<tr><td>冲+三合</td><td>4</td><td>33.66%</td><td>33.33%</td><td>+0.33</td></tr>
<tr><td>合+三合+冲</td><td>5</td><td class="eq">41.67%</td><td>41.67%</td><td class="eq">0.00</td></tr>
<tr><td>再加六害</td><td>6</td><td>49.26%</td><td>50.00%</td><td class="lo">−0.74</td></tr>
</table>
</div>

<div class="card">
<div class="ttl">五、顺手测的两个</div>
<div class="note" style="margin-top:0;color:#8b93a3">
日干五行同气肖：均 2.40 肖，单期 18.79%，理论 20.00%，低 1.21。<br>
日支五行同气肖：均 2.67 肖，单期 21.90%，理论 22.22%，低 0.32。<br><br>
都在理论线下方。到这个份上，"当天"这两个字能给的锚点，已经全部试完了。
</div>
</div>

<div class="card">
<div class="ttl">六、下期</div>
<div class="note" style="margin-top:2px">
334 期 · 11-30 周一 · 戊申日（申＝猴，日支锚是猴）<br>
<b style="color:#e8eaf0">7 肖：鼠 牛 虎 兔 龙 猪 马</b><br><br>
日支锚给的 5 肖是 猴 鼠 龙（三合）、虎（冲）、蛇（害）。鼠龙虎本来就在这 7 肖里，只剩 猴 蛇 是新的。回测里这条路 89.71%，比固定序低，不建议用。
</div>
</div>
</div></body></html>"""
open("日支锚点.html","w",encoding="utf-8").write(html)
print("ok",len(html))
