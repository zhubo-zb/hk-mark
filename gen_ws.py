# -*- coding: utf-8 -*-
one=[("连肖（上期特肖重出）",7.85,7.85-8.33),("上上期特肖重出",8.38,8.38-8.33),("最近10期最热肖",7.96,7.96-8.33),
("最近10期最冷肖",8.94,8.94-8.33),("最近5期最冷肖",8.68,8.68-8.33),("遗漏最久的肖",8.30,8.30-8.33),
("上期特码 +1",7.48,7.48-8.33),("上期特码 ×2",8.09,8.09-8.33),("上期特码 ÷2",7.97,7.97-8.33),
("上期6平码和",8.46,8.46-8.33),("平码最大−最小",8.62,8.62-8.33),("特码+平码最大",8.66,8.66-8.33),
("开奖日期数字和",7.76,7.76-8.33),("日期8位数字",8.50,8.50-8.33)]
one.sort(key=lambda x:x[2])
W,H=340,215;L=126;R=54;T=14;rh=13
cx=L+(W-L-R)/2
s=[f'<svg viewBox="0 0 {W} {H}" width="100%" style="display:block">']
s.append(f'<line x1="{cx:.1f}" y1="{T-4}" x2="{cx:.1f}" y2="{T+rh*len(one)-3}" stroke="#7a3038" stroke-width="1" stroke-dasharray="3 3"/>')
s.append(f'<text x="{cx:.1f}" y="{T-7}" fill="#c96a76" font-size="7.4" text-anchor="middle">8.33%</text>')
mx=1.0
for i,(nm,r,d) in enumerate(one):
    y=T+i*rh
    w=abs(d)/mx*(W-L-R)/2
    x=cx if d>=0 else cx-w
    s.append(f'<text x="{L-5}" y="{y+8.5}" fill="#a8afbe" font-size="8" text-anchor="end">{nm}</text>')
    s.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="11" fill="{"#ff6b7a" if d>0 else "#5b8def"}" rx="1.5" opacity=".9"/>')
    tx=x+w+4 if d>=0 else x-4
    anc="start" if d>=0 else "end"
    s.append(f'<text x="{tx:.1f}" y="{y+8}" fill="#8b93a3" font-size="7.2" text-anchor="{anc}">{d:+.2f}</text>')
s.append(f'<text x="{W/2}" y="{H-2}" fill="#4d5361" font-size="7.2" text-anchor="middle">偏离 8.33% 的百分点</text>')
s.append("</svg>");CH="".join(s)

rows1="".join(f'<tr><td class="a">{n}</td><td>{r:.2f}%</td><td class="{"up" if d>0 else "dn"}">{d:+.2f}</td></tr>' for n,r,d in sorted(one,key=lambda x:-x[1]))
rows2="""<tr><td class="a">波色同上期</td><td>34.98%</td><td>33.33%</td><td class="up">+1.65</td></tr>
<tr><td class="a">大小同上期</td><td>49.20%</td><td>50.00%</td><td class="dn">−0.80</td></tr>
<tr><td class="a">单双同上期</td><td>50.55%</td><td>50.00%</td><td class="up">+0.55</td></tr>
<tr><td class="a">特码尾同上期</td><td>10.67%</td><td>10.00%</td><td class="up">+0.67</td></tr>
<tr><td class="a">最近20期最冷 6 肖</td><td>50.86%</td><td>50.00%</td><td class="up">+0.86</td></tr>
<tr><td class="a">最近20期最热 6 肖</td><td>49.88%</td><td>50.00%</td><td class="dn">−0.12</td></tr>"""

html=f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>全网方法</title>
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
table{{width:100%;border-collapse:collapse;font-size:9.8px}}
th,td{{padding:5px 3px;text-align:center;border-bottom:1px solid #1e232c}}
th{{color:#7d8494;font-weight:500;font-size:9px}}
td.a{{text-align:left;color:#b9c0cf}}
td.up{{color:#ff9aa5;font-variant-numeric:tabular-nums}}
td.dn{{color:#5b8def;font-variant-numeric:tabular-nums}}
.big{{font-size:12px;color:#c9d0dd;line-height:1.85}}.big b{{color:#ff6b7a}}
.tag{{display:inline-block;padding:1px 6px;border-radius:4px;font-size:9px;background:#232833;color:#8b93a3;margin-right:5px}}
.src{{font-size:10px;color:#5b6272;margin-top:10px;line-height:1.7}}
</style></head><body><div class="wrap">
<h1>全网方法实测</h1>
<div class="sub">搜到的每一条，都在 2448 期上跑了一遍</div>

<div class="kpi">
<div><b style="color:#ff6b7a">0</b><span>能用的方法</span></div>
<div><b>30+</b><span>测过的方法数</span></div>
<div><b>2448</b><span>样本期数</span></div>
</div>

<div class="card">
<div class="ttl">一、搜到什么</div>
<div class="big">
网上关于六合彩预测的方法，扒下来大概是四派：
<div style="margin:8px 0"><span class="tag">统计派</span>冷热肖、遗漏值、连肖、重肖、走势图</div>
<div style="margin:8px 0"><span class="tag">运算派</span>上期特码加减乘除、平码和值、最大最小相减</div>
<div style="margin:8px 0"><span class="tag">玄学派</span>六合六冲三合、五行生克、日干支、本命肖、家野天地</div>
<div style="margin:8px 0"><span class="tag">荒诞派</span>码报诗句、天线宝宝、电视台主播领带颜色</div>
</div>
</div>

<div class="card">
<div class="ttl">二、只给 1 肖的方法，14 条</div>
<div class="desc">理论 8.33%，越靠左越差</div>
{CH}
<div class="note">全部落在 7.48%–8.94% 之间，没有一条偏离超过 1 个百分点。<br><br>1 肖的理论标准误是 0.56 个百分点（n=2447），这 14 条里最大的偏离 +0.61 就是 1.1σ——纯噪声。<br><br>轰动性最强的"上期特码 +1"是全场最差的一条：7.48%，比随机还低 0.85。</div>
</div>

<div class="card">
<div class="ttl">三、6 肖和多肖的方法</div>
<table>
<tr><th style="text-align:left">方法</th><th>实测</th><th>理论</th><th>差</th></tr>
{rows2}
</table>
<div class="note">最冷的 6 肖 50.86% 对 50.00%，多 0.86 点——"冷肖该出了"这条流传最广的说法，在 2428 期里只值 0.86 个百分点，标准误就有 1.02，连 1σ 都不到。</div>
</div>

<div class="card">
<div class="ttl">四、1 肖方法逐条</div>
<table>
<tr><th style="text-align:left">方法</th><th>命中率</th><th>偏离</th></tr>
{rows1}
</table>
</div>

<div class="card">
<div class="ttl">五、玄学派（前面几轮已测完）</div>
<div class="big">
六合 7.39%、六冲 9.41%、三合 15.41%（2 肖 16.67）、环形±1 14.79%（2 肖 16.67）——全部等于覆盖率。<br><br>
日干五行 → 特肖 p=0.473、日支五行 p=0.885、日支本肖 7.72%（低于 8.33）。<br><br>
家野、天地、前后、阴阳、五行、家野×天地：18 次检验最小 p=0.1459。<br><br>
最后把 12 个肖的 <b>4096 种分法全试了一遍</b>，Bonferroni 阈值 0.0000122，最小的 0.00464，差 400 倍。
</div>
</div>

<div class="card">
<div class="ttl">六、荒诞派</div>
<div class="big">
码报诗句："兽类之王，不怒而威；弱势社群，审时度势。特码暗语：三五成群。"——有人解成老虎，当期开鼠。<br><br>
天线宝宝：点两下头是 2，转三圈是 3，打 4 次鼾是 4。有人照这个买了 4 号猪，真中了，之后再没中过。<br><br>
这一类没法测，因为它<b>不产生可验证的指令</b>——谜面在开奖后可以随便解释，永远能"解对"。
</div>
</div>

<div class="card">
<div class="ttl">七、结论</div>
<div class="big">
30 多条方法，跑了 2448 期，<b>能用的：0 条</b>。<br><br>
所有方法分两种：<br>
一种是<b>把肖重新分堆</b>（玄学、家野、天地、冷热），命中率永远等于那一堆的大小；<br>
一种是<b>用号码算出一个肖</b>（加减乘除、和值、日期），算出来的东西跟随机数一样。<br><br>
唯一站得住的还是那条：买 6 肖就是 50%，两期叠起来 75%，买 9 肖就是 75%。这不是方法，是算术。
</div>
</div>

<div class="src">方法来源：邯郸日报《拆解生肖预测的常见话术》《多维测评揭开网络神算的真相》、网易《20年前的天线得得B》、搜索引擎"六合彩 规律 方法 口诀"结果页</div>
</div></body></html>"""
open("全网方法实测.html","w",encoding="utf-8").write(html)
print("ok",len(html))
