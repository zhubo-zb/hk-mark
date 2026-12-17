# -*- coding: utf-8 -*-
import json
res=json.load(open("f3_res2.json")); seq=json.load(open("f3_seq.json")); meta=json.load(open("f3_meta.json"))
GREEN="#58d68d"; RED="#ff6b7a"; GOLD="#e0b341"
def roi(k,codes=13): return res[k]["rate"]-codes/46*100

MAIN=[("SX13","三肖（末三肖）",13),("VOTE","三法投票",13),("LOT60","Lotterycodex 模板",13),("MND","Mandel 等距覆盖",13),("RND","纯随机 13 码",13),("DLT120","Delta 追踪（120期）",13),("DLT60","Delta 追踪（60期）",13)]
STEP=[("SX13",13),("SX17",17),("SX21",21),("SX25",25)]

CSS="""
*{margin:0;padding:0;box-sizing:border-box}
body{background:#0b0a10;color:#e8e4f0;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;-webkit-font-smoothing:antialiased;line-height:1.55;padding:14px 12px 40px}
.wrap{max-width:390px;margin:0 auto}
h1{font-size:20px;margin-bottom:6px;letter-spacing:.5px}
.sub{font-size:11.5px;color:#8b85a0;margin-bottom:14px;line-height:1.7}
.card{background:#15131e;border:1px solid #241f33;border-radius:14px;padding:14px;margin-bottom:12px}
.card h2{font-size:13.5px;color:#c9c2dd;font-weight:600;margin-bottom:10px}
.lead{background:linear-gradient(135deg,#1a1430,#171326);border:1px solid #33285a;border-radius:14px;padding:14px;margin-bottom:12px}
.lead p{font-size:12.5px;color:#cfc9df;line-height:1.85}
.lead b{color:#f0d27a}
.lead .hl{color:#58d68d;font-weight:700}
.lead .bad{color:#ff6b7a;font-weight:700}
table{width:100%;border-collapse:collapse;font-size:11.5px;font-variant-numeric:tabular-nums}
th{color:#7d7690;font-weight:500;font-size:10px;text-align:right;padding:6px 2px;border-bottom:1px solid #241f33}
th:first-child,td:first-child{text-align:left}
td{padding:6px 2px;text-align:right;border-bottom:1px solid #1a1726;color:#cfc9df}
td:first-child{color:#e8e4f0}
.g{color:#58d68d}.r{color:#ff6b7a}.y{color:#e0b341}.dim{color:#7d7690}
.z td{background:#1c2233}
.note{font-size:11px;color:#7d7690;margin-top:9px;line-height:1.75}
.grid{display:flex;flex-direction:column;gap:3px;margin-top:4px}
.gr{display:flex;align-items:center;gap:5px}
.gl{font-size:9.5px;color:#7d7690;width:52px;flex:0 0 52px;text-align:right}
.gc{display:flex;gap:1px;flex:1}
.gc i{flex:1;height:11px;border-radius:1px;display:block}
.lg{display:flex;gap:10px;font-size:10px;color:#7d7690;margin-top:8px}
.lg span{display:flex;align-items:center;gap:4px}
.lg b{width:9px;height:9px;border-radius:2px;display:block}
.bar{height:5px;background:#241f33;border-radius:3px;overflow:hidden;margin-top:3px}
.bar i{display:block;height:5px}
"""

def row(name,k,codes,hl=False):
    r=res[k]; ro=r["rate"]-codes/46*100
    cls="z" if hl else ""
    return ('<tr class="%s"><td>%s</td><td>%d</td><td>%.2f%%</td><td class="%s">%.2f%%</td><td>%.2f%%</td><td class="%s">%+.2f</td></tr>') % (
        cls,name,codes,r["rate"],"g" if r["err"]<72 else "r",r["err"],codes/46*100,"g" if ro>=0 else "r",ro)

main_rows="".join(row(n,k,c) for k,n,c in MAIN)
step_rows=""
for k,c in STEP:
    r=res[k]; ro=r["rate"]-c/46*100
    step_rows+='<tr><td>%d 码（%s）</td><td>%.2f%%</td><td class="r">%.2f%%</td><td class="%s">%+.2f</td></tr>' % (
        c,{13:"三肖",17:"四肖",21:"五肖",25:"六肖"}[c],r["rate"],r["err"],"g" if ro>=0 else "r",ro)

# 近60期对阵
last60=list(range(len(meta)-60,len(meta)))
years=seq["SX13"]
ylist=[]
for y in range(2020,2027):
    idx=[i for i,m in enumerate(meta) if m["y"]==y]
    ylist.append((y,len(idx),sum(years[i] for i in idx)))
yr_rows=""
for y,n,h in ylist:
    yr_rows+='<tr><td>%d</td><td>%d</td><td>%d</td><td class="%s">%.2f%%</td></tr>' % (y,n,h,"g" if h/n*100>=28.26 else "r",h/n*100)

def band(key,color):
    cells=""
    for i in last60:
        v=seq[key][i]
        cells+='<i style="background:%s;opacity:%s"></i>' % (color,"1" if v else ".18")
    return cells
grid=""
for k,nm,c in [("SX13","三肖","#58d68d"),("LOT60","Codex","#7fd0a0"),("MND","Mandel","#8fb3d9"),("DLT60","Delta","#c39bd3"),("VOTE","投票","#e0b341")]:
    grid+='<div class="gr"><div class="gl">%s</div><div class="gc">%s</div></div>' % (nm,band(k,c))

HTML='<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>三个公式实测</title><style>'+CSS+'</style></head><body><div class="wrap">'
HTML+='<h1>三个公式跑一遍</h1><div class="sub">澳彩 2248 期 · 每个方法每期输出 13 码 · 特码在码内算中<br>口径与三肖完全一致，平衡线 28.26%（13 码 ÷ 46）</div>'
HTML+='<div class="lead"><p>三个公式没有一条把错误率压下来。<br>13 码的实测命中全部落在 <b>25.4%–28.2%</b>，错误率 <span class="bad">71.8%–74.6%</span>，比三肖还差。<br>原因很单纯：它们改的都是<b>组合的形状</b>（象限分布、相邻差、覆盖均匀度），而特码是 49 个号里独立抽的一个，形状不改变单号概率。</p></div>'
HTML+='<div class="card"><h2>同一口径下的名次</h2><table><tr><th>方法</th><th>码数</th><th>命中</th><th>错误率</th><th>平衡线</th><th>每元</th></tr>'+main_rows+'</table>'
HTML+='<div class="note">随机 13 码的理论期望是 13÷49 = 26.53%。这些线全部围在这个数上下 1.7 点内打转，2248 期样本的标准差就有 ±0.93 点，彼此差距都在噪声里。</div></div>'
HTML+='<div class="card"><h2>最近 60 期，谁中谁不中</h2><div class="grid">'+grid+'</div>'
HTML+='<div class="lg"><span><b style="background:#58d68d"></b>中</span><span><b style="background:#58d68d;opacity:.18"></b>未中</span><span>从左到右 = 274 → 334 期</span></div>'
HTML+='<div class="note">同一期里，三肖中而公式不中是最常见的形态；反过来的次数不足以补差。也就是说这些公式在同一批开奖上并没有独立的判断力，只在做不同的号码排列。</div></div>'
HTML+='<div class="card"><h2>三肖逐年</h2><table><tr><th>年</th><th>期数</th><th>中</th><th>命中率</th></tr>'+yr_rows+'</table></div>'
HTML+='<div class="card"><h2>参数拉满也不动</h2>'
HTML+='<div class="note" style="margin:0 0 8px">Lotterycodex 的统计窗口取 30 / 60 / 120 期，结果<b style="color:#e8e4f0">完全相同</b>：621 中。因为最高频模板在三个窗口下都是同一个，窗口长度不起作用。</div>'
HTML+='<div class="note" style="margin:0 0 8px">Delta 的窗口从 30 拉到 120 期，命中 25.93% → 26.25%，摆动 0.3 点；把候选差值从 12 个放宽到 16 个，一个数字都不变（571 中）。</div>'
HTML+='<div class="note" style="margin:0">三个方法投票取前 13 码，27.85%：高于任何一个公式单干（最高 27.62%），但仍低于三肖 0.35 点。投票能把噪声凑齐，凑不出信号。</div></div>'
HTML+='<div class="card"><h2>要降错误率，只有加码</h2><table><tr><th>池</th><th>命中</th><th>错误率</th><th>每元</th></tr>'+step_rows+'</table>'
HTML+='<div class="note">错误率从 71.8% 压到 46.8%，代价是每期从 13 码加到 25 码，每元从 −0.06% 掉到 −1.10%。1:46 的赔率把这条路封死了：码数超过 46 必亏，而错误率要低到 30% 以下得买 34 个码以上。</div></div>'
HTML+='<div class="card"><h2>结论</h2><div class="note" style="font-size:11.5px;color:#b8b1cc">三肖 28.20% 是这批里唯一比随机高出 1.7 点的构造，来源很具体：本命马 5 码在 2026 年偏热（理论 10.20%，实测 11.03%），这 1 个多余的码把 13 码池整体抬起来。公式做不出这种偏向，所以怎么调都在 26.5% 附近。</div></div>'
HTML+='</div></body></html>'
open("三个公式实测.html","w",encoding="utf-8").write(HTML)
print("ok",len(HTML))
