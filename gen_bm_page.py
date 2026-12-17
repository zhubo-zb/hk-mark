import json
yrs=[
 (2020,"鼠","鼠 牛 虎 兔 龙 猪",80.7,80.7,0.0),
 (2021,"牛","鼠 牛 虎 兔 龙 猪",83.0,83.0,0.0),
 (2022,"虎","鼠 牛 虎 兔 龙 猪",76.5,76.5,0.0),
 (2023,"兔","鼠 牛 虎 兔 龙 猪",75.3,75.3,0.0),
 (2024,"龙","鼠 牛 虎 兔 龙 猪",77.0,77.0,0.0),
 (2025,"蛇","鼠 牛 虎 兔 龙 蛇",76.0,79.2,3.3),
 (2026,"马","鼠 牛 虎 兔 龙 马",74.1,80.7,6.6),
]
fut=[(2027,"羊","鼠 牛 虎 兔 龙 羊","去猪"),(2028,"猴","鼠 牛 虎 兔 龙 猴","去猪"),
     (2029,"鸡","鼠 牛 虎 兔 龙 鸡","去猪"),(2030,"狗","鼠 牛 虎 兔 龙 狗","去猪"),
     (2031,"猪","鼠 牛 虎 兔 龙 猪","不用换"),(2032,"鼠","鼠 牛 虎 兔 龙 猪","不用换")]
now=[("鼠 虎 兔 龙 猪 马",83.13,77.21),("鼠 虎 兔 龙 猴 马",82.53,77.21),
     ("鼠 牛 虎 兔 龙 马",78.92,77.29),("鼠 虎 兔 龙 羊 马",78.92,76.63),
     ("鼠 牛 虎 兔 龙 猪（不换）",74.10,77.45)]
D={"yrs":yrs,"fut":fut,"now":now}
html="""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>本命肖优化</title>
<style>
*{box-sizing:border-box}body{margin:0;padding:14px 12px 40px;background:#0f1116;color:#e8eaf0;line-height:1.5;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}
.wrap{max-width:880px;margin:0 auto}h1{font-size:17px;margin:0 0 4px}
.sub{font-size:12px;color:#7d8494;margin-bottom:12px}
.card{background:#171a21;border:1px solid #232833;border-radius:12px;padding:13px;margin-bottom:11px}
.ttl{font-size:13px;font-weight:600;margin-bottom:2px}.desc{font-size:11px;color:#767d8d;margin-bottom:9px}
table{width:100%;border-collapse:collapse;font-size:12px}
th,td{padding:6px 3px;border-bottom:1px solid #1c212b;text-align:left;white-space:nowrap}
th{color:#767d8d;font-weight:400;font-size:10.5px}
td.n{font-variant-numeric:tabular-nums}
.good{color:#ff6b7a}.dim{color:#7f8798}
.up{color:#58d68d}
.tag{background:#3a2416;color:#ffb347;border-radius:5px;padding:1px 5px;font-size:11px}
.note{font-size:11px;color:#666d7d;margin-top:9px;line-height:1.75}
.big{font-size:15px;font-weight:600;color:#ffd479;margin:6px 0}
.num{display:flex;gap:4px;flex-wrap:wrap;margin:6px 0}
.num b{background:#1f2a3d;color:#8fb6ff;border-radius:5px;padding:2px 6px;font-size:13px}
</style></head><body><div class="wrap">
<h1>本命肖：唯一能白拿的提升</h1>
<div class="sub">2448 期 · 1224 组两期 · 2020-03-07 至 2026-11-29</div>

<div class="card">
<div class="ttl">规则只有一句话</div>
<div class="desc">每年六肖里，必须放进「当年农历本命肖」</div>
<div class="num"><b>1</b><b>13</b><b>25</b><b>37</b><b>49</b></div>
<div class="note">号码 1 / 13 / 25 / 37 / 49 永远归本命肖（2026 年是马，所以 1、13、25、37、49 都是马），其余 11 肖各 4 个号。<br>
含本命肖的六肖 = 5 + 4×5 = <span class="hl">25 个号 / 49</span> = 单期 51.02%；<br>
不含本命肖的六肖 = 4×6 = <span class="hl">24 个号 / 49</span> = 单期 48.98%。<br>
差的 2.04 个点不是概率，是号码池结构，每年都稳定存在。</div>
</div>

<div class="card">
<div class="ttl">底组：鼠 牛 虎 兔 龙 猪</div>
<div class="desc">只用 2020–2023 数据选出，后三年不再改动</div>
<table><thead><tr><th>年</th><th>本命肖</th><th>当年用</th><th>不换</th><th>换后</th><th>差</th></tr></thead>
<tbody id="yt"></tbody></table>
<div class="note">底组本身就含鼠虎兔龙，所以 2020–2024 换不换没区别；只有 2025（蛇）、2026（马）落在外头，这两年才是白拿的。
2024–2026 三年：不换 75.75% → 换后 <span class="up">78.95%</span>，+3.20。全样本 77.45% → 78.84%，+1.39。</div>
</div>

<div class="card">
<div class="ttl">未来年份已经能算出来</div>
<div class="desc">本命肖按生肖顺序一年一换，没有不确定性</div>
<table><thead><tr><th>年</th><th>本命肖</th><th>六肖</th><th>动作</th></tr></thead>
<tbody id="ft"></tbody></table>
</div>

<div class="card">
<div class="ttl">2026 现役（马年，到 2027 春节）</div>
<div class="desc">含马的几组在今年的实际两期命中</div>
<table><thead><tr><th>六肖</th><th>2026 两期</th><th>全样本</th></tr></thead>
<tbody id="nt"></tbody></table>
<div class="note">今年实绩最高是「鼠 虎 兔 龙 猪 马」83.13%，但这是样本内挑出来的，别当预期。真正可依赖的是：单期 51%、两期 78–79%。</div>
</div>

<div class="note">其余角度也都跑过，结论没变：924 组合穷举上限 77.70%，组合对 78.76% 属过拟合（样本外 74.02%），跨度法同肖数下更差。本命肖是唯一有结构性依据、且样本外不掉的那一条。</div>
</div>
<script>
const D=__DATA__;
document.getElementById('yt').innerHTML=D.yrs.map(r=>
'<tr><td>'+r[0]+'</td><td>'+r[1]+'</td><td>'+r[2]+'</td><td class="n dim">'+r[3].toFixed(1)+'%</td>'+
'<td class="n '+(r[5]>0?'good':'dim')+'">'+r[4].toFixed(1)+'%</td>'+
'<td class="n '+(r[5]>0?'up':'dim')+'">'+(r[5]>0?'+'+r[5].toFixed(1):'—')+'</td></tr>').join('');
document.getElementById('ft').innerHTML=D.fut.map(r=>
'<tr><td>'+r[0]+'</td><td>'+r[1]+'</td><td>'+r[2]+'</td><td class="dim">'+r[3]+'</td></tr>').join('');
document.getElementById('nt').innerHTML=D.now.map(r=>
'<tr><td>'+r[0]+'</td><td class="n good">'+r[1].toFixed(2)+'%</td><td class="n dim">'+r[2].toFixed(2)+'%</td></tr>').join('');
</script></body></html>"""
html=html.replace("__DATA__",json.dumps(D,ensure_ascii=False))
open("本命肖优化.html","w",encoding="utf-8").write(html)
print("ok",len(html))
