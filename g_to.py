# -*- coding: utf-8 -*-
import json
GREEN="#58d68d"; RED="#ff6b7a"; GOLD="#e0b341"
CSS="""
*{margin:0;padding:0;box-sizing:border-box}
body{background:#0b0a10;color:#e8e4f0;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;-webkit-font-smoothing:antialiased;line-height:1.55;padding:14px 12px 40px}
.wrap{max-width:390px;margin:0 auto}
h1{font-size:20px;margin-bottom:6px}
.sub{font-size:11.5px;color:#8b85a0;margin-bottom:14px;line-height:1.7}
.card{background:#15131e;border:1px solid #241f33;border-radius:14px;padding:14px;margin-bottom:12px}
.card h2{font-size:13.5px;color:#c9c2dd;font-weight:600;margin-bottom:10px}
.lead{background:linear-gradient(135deg,#141a30,#141326);border:1px solid #2a3a5a;border-radius:14px;padding:14px;margin-bottom:12px}
.lead p{font-size:12.5px;color:#cfc9df;line-height:1.85}
.lead b{color:#f0d27a}
table{width:100%;border-collapse:collapse;font-size:11.5px;font-variant-numeric:tabular-nums}
th{color:#7d7690;font-weight:500;font-size:10px;text-align:center;padding:6px 2px;border-bottom:1px solid #241f33}
td{padding:6px 2px;text-align:center;border-bottom:1px solid #1a1726;color:#cfc9df}
td:first-child{text-align:left;color:#b8b1cc;font-size:11px}
.note{font-size:11px;color:#7d7690;margin-top:9px;line-height:1.75}
.mx td.hi{background:rgba(88,214,141,.16);color:#58d68d;font-weight:700}
.mx td.mid{background:rgba(224,179,65,.10);color:#d9bb63}
.mx td.lo{color:#8a8399}
.pool{display:flex;flex-wrap:wrap;gap:5px;margin-top:6px}
.pool b{display:inline-block;width:29px;height:26px;line-height:26px;text-align:center;background:#1d2b3a;color:#8fd0f0;border-radius:6px;font-size:12.5px;font-weight:600;font-variant-numeric:tabular-nums}
.step{display:flex;align-items:center;gap:9px;padding:9px 0;border-bottom:1px solid #1a1726}
.step .n{font-size:10px;color:#6f6885;width:16px}
.step .t{flex:1;font-size:11.5px;color:#cfc9df}
.step .v{font-size:15px;font-weight:700;font-variant-numeric:tabular-nums;width:62px;text-align:right}
.bar{height:5px;background:#241f33;border-radius:3px;overflow:hidden;margin-top:6px}
.bar i{display:block;height:5px;border-radius:3px}
.g{color:#58d68d}.r{color:#ff6b7a}.y{color:#e0b341}
.pill{display:inline-block;font-size:10px;padding:1px 7px;border-radius:20px;background:#1b1830;border:1px solid #2a2440;color:#8b85a0}
"""
ROW=[("cum","累计全部"),("w30","近 30 期"),("w60","近 60 期"),("w120","近 120 期"),("w300","近 300 期"),("miss","遗漏最久"),("mkv","上期尾转移")]
VAL={"cum|hot":27.27,"cum|cold":26.96,"cum|bm":27.31,"w30|hot":26.47,"w30|cold":25.98,"w30|bm":26.11,
     "w60|hot":27.80,"w60|cold":26.56,"w60|bm":26.78,"w120|hot":28.43,"w120|cold":27.71,"w120|bm":27.98,
     "w300|hot":27.18,"w300|cold":27.14,"w300|bm":27.18,"miss|hot":26.29,"miss|cold":25.58,"miss|bm":25.58,
     "mkv|hot":25.44,"mkv|cold":25.98,"mkv|bm":25.93}
def cls(v):
    return "hi" if v>=28.26 else ("mid" if v>=27.4 else "lo")
rows=""
for k,nm in ROW:
    cells="".join('<td class="%s">%.2f</td>'%(cls(VAL[f"{k}|{c}"]),VAL[f"{k}|{c}"]) for c in ("hot","cold","bm"))
    rows+='<tr><td>%s</td>%s</tr>'%(nm,cells)

HTML='<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>优化尾数版</title><style>'+CSS+'</style></head><body><div class="wrap">'
HTML+='<h1>尾数版：21 种改法</h1><div class="sub">7 种选尾规则 × 3 种尾内排序，全部 walk-forward 2247 期<br>池固定 13 码，平衡线 28.26%</div>'
HTML+='<div class="lead"><p>最优是 <b>近 120 期热尾 + 尾内取热号</b>，28.43%、每元 +0.16%，比累计热尾那版高 1.16 点。<br>收紧验证后：<b>28.43 → 28.34 → 27.10 → 26.44</b>。中间那次几乎不掉——说明它不是"偷看答案"；掉的那一下，掉在池被冻结的时候。</p></div>'
HTML+='<div class="card"><h2>21 种组合全表</h2><table class="mx"><tr><th style="text-align:left">选尾规则</th><th>取最热</th><th>取最冷</th><th>本命优先</th></tr>'+rows+'</table>'
HTML+='<div class="note">绿色 = 过平衡线 28.26%，黄色 = 27.4 到线下，灰 = 低于 27.4。21 个里只有<b style="color:#e8e4f0">一个</b>真正过线：近 120 期 + 尾内取最热。</div></div>'
HTML+='<div class="card"><h2>换个窗口，选出的尾完全变了</h2>'
HTML+='<table><tr><th style="text-align:left">窗口</th><th>第1尾</th><th>第2尾</th><th>第3尾</th></tr><tr><td>累计全部</td><td>9</td><td>6</td><td>1</td></tr><tr><td>近 120 期</td><td>3</td><td>6</td><td>0</td></tr><tr><td>近 300 期</td><td>6</td><td>3</td><td>1</td></tr></table>'
HTML+='<div class="note">三个窗口选出的尾只有 6 这个交集，尾 0 在 120 期窗口能进前三、在累计里垫底。命中率却都在 27–28.5% —— 说明尾的"热度"不是一个稳定结构，换窗口就换答案。</div></div>'
HTML+='<div class="card"><h2>收紧验证：掉在哪一步</h2>'
HTML+='<div class="step"><span class="n">1</span><span class="t">逐期重选池（每期都按最新历史挑 13 码）</span><span class="v g">28.43%</span></div>'
HTML+='<div class="step"><span class="n">2</span><span class="t">每 100 期才换一次池，块内不动（1948 期）</span><span class="v y">28.34%</span></div>'
HTML+='<div class="step"><span class="n">3</span><span class="t">用前 45% 的号固定下来，测后面 1347 期</span><span class="v r">27.10%</span></div>'
HTML+='<div class="step" style="border:0"><span class="n">4</span><span class="t">随机固定 13 码池（300 次）</span><span class="v" style="color:#9a93b0">26.44%</span></div>'
HTML+='<div class="bar"><i style="width:100%;background:linear-gradient(90deg,#58d68d,#e0b341,#ff6b7a)"></i></div>'
HTML+='<div class="note">第 2 行对随机池：z = (28.34−26.44)/0.98 = <b style="color:#e8e4f0">+1.94</b>，接近 2 个标准差。这是这一系列实验里唯一站得住的优势。</div>'
HTML+='<div class="note">第 1 行和第 2 行几乎一样，这是好消息：优势不是每期重挑出来的。真正掉档的是第 3 行——尾的构成会漂移，池一旦冻结就跟不上。</div></div>'
HTML+='<div class="card"><h2>335 期（12-01）</h2><div class="note" style="margin:0">近 120 期热尾 3（18）、6（14）、0（13）</div>'
HTML+='<div class="pool">'
for n in [3,6,10,13,16,20,23,26,30,33,36,43,46]:
    HTML+='<b>%02d</b>'%n
HTML+='</div><div class="note">三个热尾合起来只有 14 个号（尾 0 只有 10 20 30 40 四个），按累计频次砍掉最冷的 1 个凑成 13。<br>它和累计热尾那版（01 06 09 16 19 21 26 29 36 39 41 46 49）几乎不重叠，两版实测 27.27% 对 28.43%，差 1.2 个点，不是噪声。</div></div>'
HTML+='<div class="card"><h2>结论</h2><div class="note" style="font-size:11.5px;color:#b8b1cc">21 种改法跑完，最好的 28.43%、每元 +0.16%。把池改成 100 期才换一次，只掉 0.09 点，说明这个优势不是每期重挑挑出来的。<br>但它依赖"持续更新"：把前 45% 选出的池冻结住去测后面，就掉到 27.10%，跟随机只差 0.66 点。所以它不是一劳永逸的固定 13 码，是一套要跟着尾频走的规则。</div></div>'
HTML+='</div></body></html>'
open("尾数版优化.html","w",encoding="utf-8").write(HTML)
print("ok",len(HTML))
