# -*- coding: utf-8 -*-
CSS="""
*{box-sizing:border-box}
body{margin:0;padding:14px 11px 40px;background:#0f1116;color:#e8eaf0;line-height:1.5;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}
.wrap{max-width:760px;margin:0 auto}h1{font-size:17px;margin:0 0 3px}
.sub{font-size:12px;color:#7d8494;margin-bottom:12px}
.hero{background:linear-gradient(135deg,#1b2130,#161a20);border:1px solid #2a3346;border-radius:14px;padding:15px;margin-bottom:11px;text-align:center}
.hero .n{font-size:19px;font-weight:800;color:#8fb8f0;line-height:1.35}
.hero .t{font-size:11.5px;color:#93a0b5;margin-top:7px;line-height:1.75}
.hero .k{display:flex;gap:5px;margin-top:10px}
.hero .k div{flex:1;background:#12161b;border-radius:8px;padding:7px 2px}
.hero .k b{display:block;font-size:13px;font-variant-numeric:tabular-nums}
.hero .k span{font-size:8px;color:#6f7686}
.card{background:#171a21;border:1px solid #232833;border-radius:12px;padding:12px;margin-bottom:10px}
.ttl{font-size:13px;font-weight:600;margin-bottom:4px}
.desc{font-size:10.5px;color:#767d8d;margin-bottom:8px}
table{width:100%;border-collapse:collapse;font-size:10.5px}
th,td{padding:6px 2px;border-bottom:1px solid #1c2029;text-align:center}
th{color:#7d8494;font-weight:500;font-size:9px}
td.l{text-align:left;color:#c9d0dd}td.v{font-weight:700;font-variant-numeric:tabular-nums;text-align:right}
.note{font-size:10.5px;color:#6b7280;margin-top:9px;line-height:1.85}
.key{background:#12161b;border-radius:8px;padding:10px;font-size:12px;line-height:1.95;color:#c9d0dd}
.warn{background:#241a15;border-color:#3a2a1e}.warn .ttl{color:#f0b27a}
.good{background:#14261c;border-color:#24402f}.good .ttl{color:#58d68d}
.bad{background:#241518;border-color:#3d2028}.bad .ttl{color:#ff6b7a}
.bar{height:20px;border-radius:4px;background:#1e232d;position:relative;margin:3px 0;overflow:hidden}
.bar i{position:absolute;left:0;top:0;bottom:0;border-radius:4px;display:block}
.neg{color:#ff6b7a}.pos{color:#58d68d}.mu{color:#8a93a6}
"""

BODY="""
<div class="wrap">
<h1>近五期太热的肖，该不该排除</h1>
<div class="sub">全量 2443 期实测 · 按号码数校正期望 · 1:48 口径</div>

<div class="hero">
<div class="n">该排除。但你已经在排了</div>
<div class="t">cold6 的 6 个肖里，近 5 期开过 2 次的只占 1.42%<br>每期平均 0.09 个 —— 几乎没有热肖可排</div>
<div class="k">
<div><b>−1.77</b><span>5期2次 低多少</span></div>
<div><b>1.42%</b><span>冷肖里的热肖</span></div>
<div><b>+0.00</b><span>硬过滤效果</span></div>
<div><b>+1.77</b><span>押热时才救得了</span></div>
</div>
</div>

<div class="card warn">
<div class="ttl">一、先说这个信号是真的</div>
<div class="desc">每肖按「近 5 期出现几次」分组，看它下期开出特码的比例（已按本命 5 码 / 其余 4 码校正期望）</div>
<table>
<tr><th style="text-align:left">近5期出现</th><th>样本(肖位)</th><th>实际开出</th><th>该多少</th><th>差</th></tr>
<tr><td class="l">0 次</td><td>18913</td><td>8.51%</td><td>8.31%</td><td class="pos">+0.20</td></tr>
<tr><td class="l">1 次</td><td>8692</td><td>8.33%</td><td>8.37%</td><td class="mu">−0.04</td></tr>
<tr><td class="l">2 次</td><td>1610</td><td>6.65%</td><td>8.41%</td><td class="neg">−1.77</td></tr>
<tr><td class="l">3 次</td><td>101</td><td>1.98%</td><td>8.41%</td><td class="neg">−6.43</td></tr>
</table>
<div class="note">5 期开 2 次的肖，下期只有 6.65%（z≈−2.54，p≈0.011）。<br>
5 期开 3 次的，101 个样本里只开了 2 次，基本是死肖。<br><br>
<b>方向对：热的确实该少押。</b></div>
</div>

<div class="card bad">
<div class="ttl">二、但拿它去过滤你的六肖，效果是 0.00</div>
<div class="desc">在 cold6（近 10 期最冷 6 肖）基础上，剔掉近 5 期 ≥2 次的肖</div>
<div class="key">
命中 53.16% → 53.16%，<b>一点没变。</b>
</div>
<div class="note">原因看下面这张分布：cold6 那 6 个肖，近 5 期出现 ≥2 次的只占 <b>1.42%</b>，平均每期 0.09 个。<br><br>
也就是说——<b>你在选冷肖的那一刻，热肖已经被排掉了。</b>再排一次是空操作。</div>
<div style="margin-top:9px">
<div class="desc" style="margin-bottom:4px">cold6 的 6 个肖，近 5 期出现次数分布</div>
<div class="bar"><i style="width:87.82%;background:#58d68d"></i></div>
<div style="font-size:9.5px;color:#8a93a6">0 次 87.82%</div>
<div class="bar"><i style="width:10.75%;background:#3fb8af"></i></div>
<div style="font-size:9.5px;color:#8a93a6">1 次 10.75%</div>
<div class="bar"><i style="width:1.42%;background:#ff6b7a"></i></div>
<div style="font-size:9.5px;color:#ff6b7a">≥2 次 1.42%</div>
</div>
</div>

<div class="card good">
<div class="ttl">三、它真正能救命的地方：押热肖的时候</div>
<table>
<tr><th style="text-align:left">做法</th><th>命中</th></tr>
<tr><td class="l">押近 5 期最热 6 肖（原）</td><td class="v">50.86%</td></tr>
<tr><td class="l">押近 5 期最热 6 肖，剔掉 ≥2 次的</td><td class="v" style="color:#58d68d">52.63%</td></tr>
<tr><td class="l">对照：cold6 冷肖</td><td class="v">53.16%</td></tr>
</table>
<div class="note">同样一条规则，押热时值 <b>+1.77 点</b>，押冷时值 <b>0.00 点</b>。<br><br>
而且救完也只有 52.63%，还是打不过冷肖 53.16%。<br>
<b>结论：热肖过滤是「押热派」的补丁，不是冷肖派的增益。</b></div>
</div>

<div class="card">
<div class="ttl">四、真正的热度判据是 10 期，不是 5 期</div>
<div class="desc">10 期频次 × 5 期频次交叉，看下期开出率</div>
<table>
<tr><th style="text-align:left">10期</th><th>5期</th><th>样本</th><th>实际</th><th>差</th></tr>
<tr><td class="l">0</td><td>0</td><td>12101</td><td>8.47%</td><td class="pos">+0.18</td></tr>
<tr><td class="l">1</td><td>0</td><td>5557</td><td>8.69%</td><td class="pos">+0.35</td></tr>
<tr style="background:#14261c"><td class="l">1</td><td>1</td><td>5596</td><td class="v" style="color:#58d68d">8.70%</td><td class="pos">+0.36</td></tr>
<tr><td class="l">2</td><td>0</td><td>1141</td><td>7.71%</td><td class="neg">−0.67</td></tr>
<tr><td class="l">2</td><td>2</td><td>1109</td><td>6.94%</td><td class="neg">−1.45</td></tr>
<tr><td class="l">3</td><td>2</td><td>453</td><td>5.96%</td><td class="neg">−2.48</td></tr>
</table>
<div class="note">看两行就懂：<br><br>
<b>10 期 1 次 + 5 期刚开过 → 8.70%，全场最高。</b>刚开完还会再开，不是「该排除」。<br><br>
<b>10 期 2 次以上，才是真热。</b>10期2+5期2 只有 6.94%，10期3+5期2 只有 5.96%。<br><br>
所以判据是「10 期累计 ≥2 次」——这正是 cold6 在用的口径。</div>
</div>
</div></body></html>
"""
html=('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
      '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
      '<title>近五期热肖</title><style>'+CSS+'</style></head><body>'+BODY)
open("近五期热肖该不该排除.html","w",encoding="utf-8").write(html)
print("ok",len(html)//1024,"KB","dbl",html.count("%%"))
