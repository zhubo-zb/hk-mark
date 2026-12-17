# -*- coding: utf-8 -*-
B="#5b8def";R="#ff6b7a";G="#58d68d";TXT="#7d8494";GRID="#252b36"
plan=[("家","牛马羊鸡狗猪",74.10),("野","鼠虎兔龙蛇猴",75.98),
      ("天","牛兔龙马猴猪",74.67),("地","鼠虎蛇羊鸡狗",74.59),
      ("前","鼠牛虎兔龙蛇",76.96),("后","马羊猴鸡狗猪",74.51),
      ("阴","鼠龙蛇马鸡猪",74.51),("阳","牛虎兔羊猴狗",76.39)]
W,H=340,190;L,Rr,Tp,Bt=30,10,16,46
gw=(W-L-Rr)/len(plan)
def Y(v): return H-Bt-(v-70)/(79-70)*(H-Bt-Tp)
s=[f'<svg viewBox="0 0 {W} {H}" width="100%" style="display:block">']
for gv in [70,72,75,78]:
    s.append(f'<line x1="{L}" y1="{Y(gv):.1f}" x2="{W-Rr}" y2="{Y(gv):.1f}" stroke="{"#7a3038" if gv==75 else GRID}" stroke-width="{1.2 if gv==75 else 1}" stroke-dasharray="{"3 3" if gv==75 else "0"}"/>')
    s.append(f'<text x="{L-4}" y="{Y(gv)+3.5:.1f}" fill="{"#c96a76" if gv==75 else TXT}" font-size="8" text-anchor="end">{gv}</text>')
for i,(nm,mem,v) in enumerate(plan):
    x=L+gw*i+gw/2-9
    s.append(f'<rect x="{x:.1f}" y="{Y(v):.1f}" width="18" height="{H-Bt-Y(v):.1f}" fill="{R if v>75 else B}" rx="2" opacity=".88"/>')
    s.append(f'<text x="{x+9:.1f}" y="{Y(v)-3.5:.1f}" fill="#c8cdd8" font-size="7.6" text-anchor="middle">{v:.1f}</text>')
    s.append(f'<text x="{x+9:.1f}" y="{H-Bt+12:.1f}" fill="#c0c6d2" font-size="8.6" text-anchor="middle">{nm}</text>')
    s.append(f'<text x="{x+9:.1f}" y="{H-Bt+24:.1f}" fill="#5b6272" font-size="6.4" text-anchor="middle">{mem[:3]}</text>')
    s.append(f'<text x="{x+9:.1f}" y="{H-Bt+34:.1f}" fill="#4d5361" font-size="6.4" text-anchor="middle">{mem[3:]}</text>')
s.append(f'<text x="{W/2}" y="{H-1}" fill="#4d5361" font-size="7.4" text-anchor="middle">虚线 75% = 6 肖两期覆盖率</text>')
s.append("</svg>");CH="".join(s)

rows=[("家/野",0.6885,0.3783,0.9083),("天/地",0.3219,0.4766,0.1543),
      ("前/后",0.7398,0.2538,1.0000),("阴/阳",0.1459,0.1729,0.9603),
      ("五行",0.4064,0.2094,0.2189),("家野×天地",0.9826,0.6313,0.8436)]
trs="".join(f'<tr><td class="a">{k}</td><td>{a:.3f}</td><td>{b:.3f}</td><td>{c:.3f}</td></tr>' for k,a,b,c in rows)

html=f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>家野天地</title>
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
td.a{{text-align:left;color:#b9c0cf}}
.big{{font-size:12px;color:#c9d0dd;line-height:1.85}}.big b{{color:#ff6b7a}}
.cls{{display:grid;grid-template-columns:1fr 1fr;gap:6px;font-size:10px}}
.cls div{{background:#12151b;border-radius:7px;padding:7px 8px}}
.cls b{{display:block;font-size:10px;color:#8b93a3;margin-bottom:2px}}
.cls span{{color:#c9d0dd;font-size:10.5px}}
</style></head><body><div class="wrap">
<h1>家野 · 天地 · 前后 · 阴阳 · 五行</h1>
<div class="sub">澳彩 2448 期 自身转移 ＋ 港→澳 两套对齐 · 18 次检验</div>

<div class="kpi">
<div><b style="color:#5b8def">0 / 18</b><span>显著</span></div>
<div><b style="color:#58d68d">0.146</b><span>最小 p 值</span></div>
<div><b>75.0%</b><span>6肖两期理论</span></div>
</div>

<div class="card">
<div class="ttl">一、分组怎么划的</div>
<div class="cls">
<div><b>家（六畜）</b><span>牛 马 羊 鸡 狗 猪</span></div>
<div><b>野</b><span>鼠 虎 兔 龙 蛇 猴</span></div>
<div><b>天</b><span>牛 兔 龙 马 猴 猪</span></div>
<div><b>地</b><span>鼠 虎 蛇 羊 鸡 狗</span></div>
<div><b>前</b><span>鼠 牛 虎 兔 龙 蛇</span></div>
<div><b>后</b><span>马 羊 猴 鸡 狗 猪</span></div>
<div><b>阴</b><span>鼠 龙 蛇 马 鸡 猪</span></div>
<div><b>阳</b><span>牛 虎 兔 羊 猴 狗</span></div>
</div>
</div>

<div class="card">
<div class="ttl">二、当 6 肖方案买，两期至少中一期</div>
<div class="desc">澳彩 2448 期 / 1224 组</div>
{CH}
<div class="note">八组全在 74.1–77.0 之间，理论就是 75。前肖那根 76.96 高出来的，是因为 2020–2025 六年的本命肖全在“前”这一侧（鼠牛虎兔龙蛇），那几年前肖是 25/49 而不是 24/49。</div>
</div>

<div class="card">
<div class="ttl">三、转移检验</div>
<table>
<tr><th style="text-align:left">分类</th><th>澳自身<br>上期→本期</th><th>港→澳<br>同日</th><th>港→澳<br>次日</th></tr>
{trs}
</table>
<div class="note">18 个 p 值，最小 0.1459（澳彩自身 阴/阳）。其余全部在 0.15 以上。<br><br>家/野 自身上期转本期：上期家、本期还是家的 48.6%；上期野、本期变家的 49.5%——差 0.9 个点，等于没有记忆。</div>
</div>

<div class="card">
<div class="ttl">四、结论</div>
<div class="big">
家野、天地、前后、阴阳、五行，再加上“家野×天地”四分类，<b>没有一个能预测下一期，也没有一个能从港彩传到澳彩</b>。<br><br>
这些分类跟生肖本身是同一个东西的两种写法——把 12 个肖劈成 6+6，覆盖率天然就是 50%，两期叠起来就是 75%。测出来的 74.1–77.0 全部落在这条线附近。<br><br>
它们唯一的价值是<b>描述</b>：说“这期开野兽”比说“开鼠”省事。拿来<b>选</b>，一分钱都不多。
</div>
</div>
</div></body></html>"""
open("家野天地.html","w",encoding="utf-8").write(html)
print("ok",len(html))
