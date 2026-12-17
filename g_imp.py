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
th{color:#7d7690;font-weight:500;font-size:10px;text-align:right;padding:6px 2px;border-bottom:1px solid #241f33}
th:first-child,td:first-child{text-align:left}
td{padding:6px 2px;text-align:right;border-bottom:1px solid #1a1726;color:#cfc9df}
td:first-child{color:#e8e4f0;font-size:11px}
.g{color:#58d68d}.r{color:#ff6b7a}.y{color:#e0b341}
.note{font-size:11px;color:#7d7690;margin-top:9px;line-height:1.75}
.best td{background:#16241d}
.pool{display:flex;flex-wrap:wrap;gap:5px;margin-top:6px}
.pool b{display:inline-block;width:29px;height:26px;line-height:26px;text-align:center;background:#1d2b3a;color:#8fd0f0;border-radius:6px;font-size:12.5px;font-weight:600;font-variant-numeric:tabular-nums}
.pool.big b{background:#1a2c22;color:#8fe0b0}
.zb{display:flex;gap:8px;margin-top:8px}
.zb>div{flex:1;background:#1b1830;border:1px solid #2a2440;border-radius:10px;padding:9px 6px;text-align:center}
.zb .v{font-size:17px;font-weight:700;font-variant-numeric:tabular-nums}
.zb .l{font-size:9.5px;color:#8b85a0;margin-top:2px}
.bar{height:6px;background:#241f33;border-radius:3px;overflow:hidden;margin-top:4px}
.bar i{display:block;height:6px;border-radius:3px}
"""
def row(nm,codes,h,rate,cls=""):
    err=100-rate; bl=codes/46*100; ro=rate-bl
    rx = "0.00" if abs(ro)<0.005 else ("%+.2f"%ro)
    return ('<tr class="%s"><td>%s</td><td>%d</td><td>%.2f%%</td><td class="%s">%.2f%%</td><td class="%s">%s</td></tr>') % (
        cls,nm,codes,rate,"g" if err<72 else "r",err,"g" if ro>=0 else "r",rx)
rows=""
rows+=row("尾数+本命保护（新）",13,638,638/2247*100,"best")
rows+=row("尾数·砍最冷2码（新）",13,637,637/2247*100)
rows+=row("三肖（上一版）",13,634,634/2248*100)
rows+=row("热尾内取热号",13,635,635/2247*100)
rows+=row("本命5+热尾补足",13,626,626/2247*100)
rows+=row("综合评分 z 加权",13,618,618/2247*100)
rows+=row("双热尾 10 码",10,483,483/2247*100)
rows+=row("三热尾 15 码",15,722,722/2247*100)

HTML='<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>改进公式</title><style>'+CSS+'</style></head><body><div class="wrap">'
HTML+='<h1>改进公式：八个版本</h1><div class="sub">澳彩 2247 期 walk-forward（每期只用当期之前的数据拟合）<br>平衡线 = 码数 ÷ 46，每元 = 实测命中率 − 平衡线</div>'
HTML+='<div class="lead"><p>改进有结果了：<b>尾数版</b>把 13 码的每元从 −0.06% 拉到 <b>+0.13%</b>，首度翻正。<br>但它只超平衡线 <b>0.13 个点</b>（638 期对 635 期，3 期之差），落在噪声里。真正实打实的改善只有一条：把码从 13 加到 15，错误率从 71.6% 降到 67.9%。</p></div>'
HTML+='<div class="card"><h2>八个版本同场</h2><table><tr><th>版本</th><th>码</th><th>命中</th><th>错误率</th><th>每元</th></tr>'+rows+'</table>'
HTML+='<div class="note">排名第一的"尾数+本命保护"= 每期取累计出现最多的 3 个尾数对应的 15 个号，砍掉其中频次最低的 2 个（本命肖不砍），凑 13 码。逻辑上绕开了三个原公式，直接赌"尾数热度有惯性"。</div></div>'
HTML+='<div class="card"><h2>它稳不稳：前后两段分开看</h2>'
HTML+='<div class="zb"><div><div class="v g">28.50%</div><div class="l">前 1123 期 · 尾数版</div></div><div><div class="v g">28.29%</div><div class="l">后 1124 期 · 尾数版</div></div></div>'
HTML+='<div class="zb" style="margin-top:6px"><div><div class="v y">27.60%</div><div class="l">前 1123 期 · 三肖</div></div><div><div class="v g">28.83%</div><div class="l">后 1124 期 · 三肖</div></div></div>'
HTML+='<div class="note">尾数版两段几乎一样（差 0.21 点），三肖前后摆动 1.23 点。稳定性的差距是真的，但两段都在 28.3%–28.5%，仍然只是站在平衡线上。</div></div>'
HTML+='<div class="card"><h2>尾数到底有没有信号</h2>'
HTML+='<table><tr><th>尾</th><th>出现</th><th>期望</th><th>z</th></tr><tr><td>9</td><td>280</td><td>249.8</td><td class="g">+2.02</td></tr><tr><td>6</td><td>272</td><td>249.8</td><td class="g">+1.48</td></tr><tr><td>2</td><td>215</td><td>249.8</td><td class="r">−2.32</td></tr><tr><td>7</td><td>228</td><td>249.8</td><td class="r">−1.46</td></tr></table>'
HTML+='<div class="note" style="margin-top:10px">单个尾 9 的 z=+2.02 看着显著，但 10 个尾一起比，卡方 13.32、p=0.15 —— 不显著。号码层面更干净：卡方 51.08、p=0.35。尾 0 只有 4 个号（10 20 30 40），期望要按 4 码算，这一步算错就会凭空造出一个 p=0.016 的假信号。</div>'
HTML+='<div class="note">唯一站得住的偏差还是本命肖：10.78% 对理论 10.20%，全量 2449 期。</div></div>'
HTML+='<div class="card"><h2>335 期（12-01）新池</h2>'
HTML+='<div class="note" style="margin:0 0 2px">当前三个热尾：9（260）、6（250）、1（243）</div>'
HTML+='<div class="pool">'
for n in [1,6,9,11,16,19,21,26,31,39,41,46,49]:
    HTML+='<b>%02d</b>'%n
HTML+='</div><div class="note" style="margin-top:8px">13 码，砍掉的 29（35 次）和 36（40 次）是这 15 个里最冷的。<br>要压错误率就用 15 码版：加上 <b style="color:#8fe0b0">29、36</b>。</div></div>'
HTML+='<div class="card"><h2>结论</h2><div class="note" style="font-size:11.5px;color:#b8b1cc">改进确实让错误率降了，但降的是两码钱换来的：13 码错 71.6%，15 码错 67.9%。<br>唯一在 13 码上翻正的是尾数版 +0.13%，超线 3 期，别当铁律用；它的价值是前后两段都稳在 28.4%，不会像三肖那样一年 26.1% 一年 29.9%。<br>要真正把错误率压到 65% 以下，尾数这条路也做不到，还是得回到加码。</div></div>'
HTML+='</div></body></html>'
open("改进公式.html","w",encoding="utf-8").write(HTML)
print("ok",len(HTML))
