# -*- coding: utf-8 -*-
import json
d=json.load(open("d86b.json")); m=json.load(open("d86bmeta.json"))
ok=sum(1 for x in d if x["ok"]); tot=len(d)
yrrows=""
for y in sorted(m["yr"]):
    t,c=m["yr"][y]; w=c/t*100
    col="#58d68d" if w>=86 else ("#e0b341" if w>=80 else "#ff6b7a")
    yrrows+='<tr><td class="l">%s</td><td>%d/%d</td><td class="v" style="color:%s">%.2f%%</td><td class="bar"><span style="width:%.0f%%;background:%s"></span></td></tr>'%(y,c,t,col,w,(w-72)/20*100,col)
rows=[]
for idx,x in enumerate(reversed(d),1):
    a="".join(x["a"]); b="".join(x["b"])
    if x["h1"]:
        cls="g1" if x["h2"] else "g0"
        s=('<div class="gl">第1期 <i>%s</i> → 特<b>%s</b> <em class="hit">中</em></div>'
           '<div class="gl dim">第2期 %s（冷肖+补2·8肖）→ 特%s %s</div>')%(a,x["t1"],b,x["t2"],
           '<em class="hit2">也中</em>' if x["h2"] else '<em class="mis">未中</em>')
    elif x["ok"]:
        cls="g2"
        s=('<div class="gl dim">第1期 %s → 特%s</div>'
           '<div class="gl">第2期 %s（换热2+补2·8肖）→ 特%s <em class="hit">中</em></div>')%(a,x["t1"],b,x["t2"])
    else:
        cls="g3"
        s=('<div class="gl dim">第1期 %s → 特%s</div>'
           '<div class="gl">第2期 %s（换热2+补2·8肖）→ 特%s <em class="mis">未中</em></div>')%(a,x["t1"],b,x["t2"])
    rows.append('<div class="gp %s"><div class="gh"><span class="no">%d</span><span class="dt">%s → %s</span></div>%s</div>'%(
        cls,tot-idx+1,x["r1"][5:],x["r2"][5:],s))
body="".join(rows)
html="""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>只中一期优化</title>
<style>
*{box-sizing:border-box}body{margin:0;padding:14px 10px 40px;background:#0f1116;color:#e8eaf0;line-height:1.5;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}
.wrap{max-width:900px;margin:0 auto}h1{font-size:17px;margin:0 0 3px}
.sub{font-size:12px;color:#7d8494;margin-bottom:12px}
.hero{background:linear-gradient(135deg,#1a2330,#161a20);border:1px solid #2a3548;border-radius:14px;padding:15px;margin-bottom:12px;text-align:center}
.hero .n{font-size:22px;font-weight:800;color:#58d68d;font-variant-numeric:tabular-nums;line-height:1.25}
.hero .t{font-size:11px;color:#8fa3bf;margin-top:5px;line-height:1.7}
.hero .k{display:flex;gap:6px;margin-top:11px}
.hero .k div{flex:1;background:#12161b;border-radius:8px;padding:8px 3px}
.hero .k b{display:block;font-size:15px;font-variant-numeric:tabular-nums}
.hero .k span{font-size:9px;color:#6f7686}
.card{background:#171a21;border:1px solid #232833;border-radius:12px;padding:12px;margin-bottom:11px}
.ttl{font-size:13px;font-weight:600;margin-bottom:7px}
table{width:100%;border-collapse:collapse;font-size:10.5px}
th,td{padding:5px 3px;border-bottom:1px solid #1c2029;text-align:center}
th{color:#7d8494;font-weight:500;font-size:9px}
td.l{text-align:left;color:#c9d0dd}td.v{font-weight:700;font-variant-numeric:tabular-nums;text-align:right;width:58px}
td.bar{width:38%;padding-left:6px}td.bar span{display:block;height:5px;border-radius:3px;opacity:.8}
.hi{background:#1b2f22 !important}
.next{background:linear-gradient(135deg,#241f14,#171a21);border:1px solid #4a3c1e;border-radius:12px;padding:13px;margin-bottom:11px;text-align:center}
.next .t{font-size:10px;color:#b9a06a;letter-spacing:1px;margin-bottom:6px}
.next .x{font-size:24px;font-weight:800;color:#ffd166;letter-spacing:3px}
.next .s{font-size:10px;color:#8a8272;margin-top:7px;line-height:1.8}
.lst{background:#171a21;border:1px solid #232833;border-radius:12px;padding:6px 8px}
.gp{padding:6px 5px;border-bottom:1px solid #1a1e26;border-left:2px solid transparent}
.gp:last-child{border-bottom:none}
.gp.g1{border-left-color:#58d68d;background:#131a16}
.gp.g0{border-left-color:#3fb8af;background:#131c1b}
.gp.g2{border-left-color:#4a9eda;background:#131820}
.gp.g3{border-left-color:#ff6b7a;background:#1a1416}
.gh{display:flex;justify-content:space-between;font-size:9px;color:#5f6776;margin-bottom:2px}
.gh .no{font-variant-numeric:tabular-nums}
.gl{font-size:10.5px;color:#c9d0dd;line-height:1.65}
.gl.dim{color:#767d8d}
.gl i{font-style:normal;color:#e8eaf0;letter-spacing:.5px}
.gl b{color:#ffd166;font-weight:600}
em.hit{font-style:normal;color:#58d68d;font-weight:700;font-size:9.5px;background:#1b2f22;padding:0 4px;border-radius:3px}
em.hit2{font-style:normal;color:#8fd694;font-weight:600;font-size:9px;background:#182a1c;padding:0 3px;border-radius:3px}
em.mis{font-style:normal;color:#ff6b7a;font-weight:700;font-size:9.5px;background:#2a1a1c;padding:0 4px;border-radius:3px}
.note{font-size:10px;color:#6b7280;margin-top:8px;line-height:1.75}
.big{font-size:12px;color:#c9d0dd;line-height:1.85}.big b{color:#ff6b7a}
</style></head><body><div class="wrap">
<h1>只中一期，从 296 组压到 184 组</h1>
<div class="sub">第 1 期中之后，第 2 期怎么买的问题</div>

<div class="hero">
<div class="n">296 → 184</div>
<div class="t">"只第 1 期中、第 2 期不中"的组数<br>降了 112 组，全部转成两期都中</div>
<div class="k">
<div><b style="color:#58d68d">34.6%</b><span>两期都中</span></div>
<div><b>16.4%</b><span>只 1 期中</span></div>
<div><b>13.8%</b><span>都不中</span></div>
<div><b>86.21%</b><span>总命中</span></div>
</div>
</div>

<div class="card">
<div class="ttl">一、病根：第 1 期中之后，第 2 期换了热肖</div>
<div class="desc">在"第 1 期中"的 573 组里，第 2 期各种买法的命中率</div>
<table>
<tr><th style="text-align:left">第 1 期中之后，第 2 期怎么买</th><th>命中</th><th>命中率</th></tr>
<tr><td class="l">换热2 · 6肖（原方案）</td><td>277/573</td><td class="v" style="color:#ff6b7a">48.34%</td></tr>
<tr class="hi"><td class="l">冷肖不换 · 6肖</td><td>295/573</td><td class="v" style="color:#58d68d">51.48%</td></tr>
<tr><td class="l">冷肖 + 补1 · 7肖</td><td>341/573</td><td class="v" style="color:#58d68d">59.51%</td></tr>
<tr class="hi"><td class="l"><b>冷肖 + 补2 · 8肖</b></td><td>387/573</td><td class="v" style="color:#58d68d">67.54%</td></tr>
<tr><td class="l">沿用第 1 期的冷肖组</td><td>299/573</td><td class="v">52.18%</td></tr>
<tr><td class="l">换热2 剔除上期特肖</td><td>261/573</td><td class="v" style="color:#ff6b7a">45.55%</td></tr>
</table>
<div class="note">第 1 期既然中了，说明冷肖方向是对的。这时候再去"换掉热肖"，等于把自己的正确判断推翻——命中率从 51.48% 掉到 48.34%。<br>
再剔除上期特肖更差，45.55%。</div>
</div>

<div class="card">
<div class="ttl">二、四类分布：一批"只中一期"变成"两期都中"</div>
<table>
<tr><th style="text-align:left"></th><th>原方案</th><th>优化后</th></tr>
<tr><td class="l">两期都中</td><td>277（24.6%）</td><td class="v" style="color:#58d68d">389（34.6%）</td></tr>
<tr><td class="l">只第 1 期中</td><td>296（26.3%）</td><td class="v" style="color:#58d68d">184（16.4%）</td></tr>
<tr><td class="l">只第 2 期中</td><td>396（35.2%）</td><td>396（35.2%）</td></tr>
<tr><td class="l">两期都不中</td><td>155（13.8%）</td><td>155（13.8%）</td></tr>
<tr><td class="l">总命中</td><td>86.21%</td><td>86.21%</td></tr>
<tr><td class="l">每期均肖数</td><td>6.49</td><td>7.00</td></tr>
</table>
<div class="note">总命中率没变——因为这 296 组本来就已经算在 86.21% 里了。<br>
变的是：其中 112 组从"只中一期"变成了"两期都中"。代价是每期多 0.51 个肖。</div>
</div>

<div class="card">
<div class="ttl">三、规则（下一组就按这个走）</div>
<div class="big">
<b>第 1 期</b>：冷肖 6 肖，换掉最热的 2 个 → 24 号<br><br>
<b>第 1 期中了</b> → 第 2 期用<b style="color:#58d68d">冷肖 + 补 2</b>（8 肖，33 号），<u>不要再换热肖</u><br><br>
<b>第 1 期没中</b> → 第 2 期用<b>换热2 + 补 2</b>（8 肖，33 号）
</div>
<div class="note">两条分支都是 8 肖，区别只在"换热2 还是冷肖"。第 1 期中了就信冷肖，没中就换热。</div>
</div>

<div class="card">
<div class="ttl">四、分年实际</div>
<table>
<tr><th style="text-align:left">年</th><th>中/总</th><th>命中率</th><th></th></tr>
""" + yrrows + """
</table>
<div class="note">最长连中 42 组 · 最长连败 3 组（2026-07-27 ~ 08-01）· 第 1 期单期 50.98% · 第 2 期 69.84%</div>
</div>

<div class="next">
<div class="t">下 一 组 · 第 334 期起</div>
<div class="x">""" + " ".join(m["nxt"]) + """</div>
<div class="s">第 1 期 6 肖（换热2）· 24 号<br>
中了 → 第 2 期：""" + " ".join(m["nxt_cold"]) + """<br>
没中 → 第 2 期：""" + " ".join(m["nxt_hot"]) + """</div>
</div>

<div class="card" style="padding:10px 11px">
<div class="ttl">逐组明细 · """ + str(tot) + """ 组</div>
<div class="note" style="margin:0 0 6px">绿＝两期都中 · 青＝只第 1 期中 · 蓝＝只第 2 期中 · 红＝都没中</div>
</div>
<div class="lst">""" + body + """</div>
</div></body></html>"""
open("只中一期优化.html","w",encoding="utf-8").write(html)
print("ok",tot,ok)
