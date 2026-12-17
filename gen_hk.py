# -*- coding: utf-8 -*-
B="#5b8def"; R="#ff6b7a"; G="#58d68d"; O="#ffb347"; GRID="#252b36"; TXT="#7d8494"
def th_two(v):
    p=v/12.0; return (1-(1-p)**2)*100
def th_k3(v):
    p=v/12.0; return (p+(1-p)*(v+3)/12)*100
rows=[("澳彩·底组",6.29,80.39,th_two(6.29)),("澳彩·补3",6.29,90.93,th_k3(6.29)),
      ("港彩·底组",6.52,79.24,th_two(6.52)),("港彩·补3",6.52,90.05,th_k3(6.52))]
# 图1 差额
W,H=340,150; L,Rr,T,rh=104,52,10,26
s=[f'<svg viewBox="0 0 {W} {H}" width="100%" style="display:block">']
cx=L+(W-L-Rr)/2
s.append(f'<line x1="{cx:.1f}" y1="{T-4}" x2="{cx:.1f}" y2="{T+rh*4-4}" stroke="#4a5162" stroke-width="1"/>')
for i,(nm,av,act,tw) in enumerate(rows):
    y=T+i*rh; d=act-tw
    w=abs(d)/4*(W-L-Rr)/2
    x = cx if d>=0 else cx-w
    s.append(f'<text x="{L-4}" y="{y+12}" fill="#a8afbe" font-size="8.8" text-anchor="end">{nm}</text>')
    s.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="15" fill="{R if d>0 else B}" rx="2" opacity=".9"/>')
    tx = x+w+5 if d>=0 else x-5
    anc = "start" if d>=0 else "end"
    s.append(f'<text x="{tx:.1f}" y="{y+11}" fill="#e8eaf0" font-size="9" font-weight="600" text-anchor="{anc}">{d:+.2f}</text>')
s.append(f'<text x="{cx:.1f}" y="{H-6}" fill="#4d5361" font-size="8" text-anchor="middle">0 线＝覆盖率算术值</text>')
s.append("</svg>"); CH1="".join(s)

# 图2 港彩分年
yrs=[("17",80.3),("18",83.8),("19",74.6),("21",68.9),("22",65.5),("23",77.8),("24",79.7),("25",80.3),("26",85.5)]
W2,H2=340,180; L2,R2,T2,B2=34,10,14,30
gw=(W2-L2-R2)/len(yrs)
def fy(v): return H2-B2-(v-60)/(92-60)*(H2-B2-T2)
s=[f'<svg viewBox="0 0 {W2} {H2}" width="100%" style="display:block">']
for gv in [60,70,80,90]:
    s.append(f'<line x1="{L2}" y1="{fy(gv):.1f}" x2="{W2-R2}" y2="{fy(gv):.1f}" stroke="{GRID}"/>')
    s.append(f'<text x="{L2-5}" y="{fy(gv)+3.5:.1f}" fill="{TXT}" font-size="9" text-anchor="end">{gv}</text>')
for i,(y,v) in enumerate(yrs):
    x=L2+gw*i+gw/2-8
    s.append(f'<rect x="{x:.1f}" y="{fy(v):.1f}" width="16" height="{H2-B2-fy(v):.1f}" fill="{R if v>=80 else B}" rx="2" opacity=".88"/>')
    s.append(f'<text x="{x+8:.1f}" y="{fy(v)-4:.1f}" fill="#c8cdd8" font-size="8" text-anchor="middle">{v:.0f}</text>')
    s.append(f'<text x="{x+8:.1f}" y="{H2-14}" fill="{TXT}" font-size="8.5" text-anchor="middle">{y}</text>')
s.append(f'<text x="{W2/2}" y="{H2-2}" fill="#4d5361" font-size="8" text-anchor="middle">底组 两期命中 · 每年 55–76 组，波动本来就大</text>')
s.append("</svg>"); CH2="".join(s)

trs=""
for nm,av,act,tw in rows:
    d=act-tw
    cls="pos" if d>0.5 else "neg" if d<-0.5 else "flat"
    trs+=f'<tr><td class="a">{nm}</td><td>{av:.2f}</td><td class="b">{act:.2f}%</td><td>{tw:.2f}%</td><td class="{cls}">{d:+.2f}</td></tr>'

html=f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>港彩</title>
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
table{{width:100%;border-collapse:collapse;font-size:10.5px}}
th,td{{padding:6px 3px;text-align:center;border-bottom:1px solid #1e232c}}
th{{color:#7d8494;font-weight:500;font-size:9.5px}}
td.a{{text-align:left;color:#b9c0cf;font-size:10px}}
td.b{{color:#ff6b7a;font-weight:700;font-variant-numeric:tabular-nums}}
td.pos{{color:#ff6b7a;font-weight:700}} td.neg{{color:#5b8def;font-weight:700}} td.flat{{color:#58d68d;font-weight:700}}
.big{{font-size:12px;color:#c9d0dd;line-height:1.85}}
.big b{{color:#ff6b7a}}
</style></head><body><div class="wrap">
<h1>港彩</h1>
<div class="sub">6091 期 · 1976-01 至 2026-11-28 · 3045 组</div>

<div class="kpi">
<div><b style="color:#58d68d">+0.09</b><span>港彩底组超出覆盖率</span></div>
<div><b style="color:#ff6b7a">+3.03</b><span>澳彩底组超出覆盖率</span></div>
<div><b style="color:#58d68d">79.24%</b><span>港彩两期 · 6.52 肖</span></div>
</div>

<div class="card">
<div class="ttl">一、把澳彩那套原样搬到港彩</div>
<div class="desc">底组 鼠牛虎兔龙猪，本命肖照加不删</div>
<div class="big" style="margin-bottom:8px">
港彩 <b>79.24%</b>（3045 组，均 6.52 肖）　澳彩 <b>80.39%</b>（1224 组，均 6.29 肖）
</div>
<div class="note" style="margin-top:0">差 1.15 个点，但港彩每期多买 0.23 肖。折算成覆盖率，两边几乎一样。</div>
</div>

<div class="card">
<div class="ttl">二、但减去覆盖率就露馅了</div>
<div class="desc">实测 − 按肖数算出来的理论值</div>
{CH1}
<div class="big" style="margin-bottom:6px">
澳彩两档都是正的（+3.03、+1.68），港彩两档归零（+0.09、−0.51）。
</div>
<div class="note" style="margin-top:0">6.29 肖覆盖 52.4%，两期独立下手就是 77.36%。澳彩实测 80.39，多出来的 3 个点是"底组是在澳彩数据上挑出来的"——挑的时候专挑高频肖，等于提前偷看了答案。<br><br>同一组肖搬到港彩，那 3 个点立刻消失。这才是独立样本该有的样子。</div>
</div>

<div class="card">
<div class="ttl">三、四档全表</div>
<table>
<tr><th style="text-align:left">方案</th><th>基准肖</th><th>实测</th><th>覆盖率理论</th><th>差</th></tr>
{trs}
</table>
<div class="note">补 3 那档港彩还低了 0.51——和理论值差在 0.5 以内就是噪声。两边加起来 8539 期 4269 组，没有一档能稳定跑出覆盖率之上 3 个点。</div>
</div>

<div class="card">
<div class="ttl">四、港彩分年</div>
{CH2}
<div class="note">2021 掉到 68.9、2022 掉到 65.5，2026 又冲到 85.5。每年只有 55–76 组，标准误就有 5 个点，看单年没意义。</div>
</div>

<div class="card">
<div class="ttl">五、这意味着什么</div>
<div class="big">
底组那 6 个肖不是"港彩也灵"，是"在澳彩挑出来当然在澳彩灵"。<br><br>
真正跨彩种站得住的只有一件事：<b>买几个肖就是几成的覆盖，两期一叠就是 1−(1−p)²</b>。澳彩 6.29 肖 → 77.4%，港彩 6.52 肖 → 79.2%，补 3 个 → 89.3% 和 90.6%，全部对上。<br><br>
港彩这 51 年数据最大的用处不是找到新规律，是确认了<b>没有规律可找</b>。
</div>
</div>

<div class="card">
<div class="ttl">六、下期（两彩同一组肖）</div>
<div class="note" style="margin-top:2px">
澳彩 334 期 · 11-30 周一 · 戊申日<br>
港彩 126 期 · 12-01 周二<br><br>
<b style="color:#e8eaf0">7 肖：鼠 牛 虎 兔 龙 猪 马</b>
</div>
</div>
</div></body></html>"""
open("港彩对照.html","w",encoding="utf-8").write(html)
print("ok",len(html))
