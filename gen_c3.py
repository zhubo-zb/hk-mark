# -*- coding: utf-8 -*-
import json
from collections import OrderedDict
d=json.load(open("c3_data.json"))
rows=d["rows"]
tot=d["total"]; hit=d["hit"]; rate=d["rate"]; avg=d["avg"]
base=avg/46*100; roi=(rate-base)
years=d["years"]
GREEN="#58d68d"; RED="#ff6b7a"; GOLD="#e0b341"

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{background:#0b0a10;color:#e8e4f0;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;
-webkit-font-smoothing:antialiased;line-height:1.5;padding:14px 12px 40px}
.wrap{max-width:390px;margin:0 auto}
h1{font-size:20px;letter-spacing:.5px;margin-bottom:6px}
.sub{font-size:11.5px;color:#8b85a0;margin-bottom:16px;line-height:1.7}
.card{background:#15131e;border:1px solid #241f33;border-radius:14px;padding:14px;margin-bottom:12px}
.card h2{font-size:13.5px;color:#c9c2dd;font-weight:600;margin-bottom:10px;letter-spacing:.3px}
.big{display:flex;gap:8px}
.big>div{flex:1;background:#1b1830;border:1px solid #2a2440;border-radius:10px;padding:10px 8px;text-align:center}
.big .v{font-size:22px;font-weight:700;letter-spacing:-.5px;font-variant-numeric:tabular-nums}
.big .l{font-size:10px;color:#8b85a0;margin-top:3px}
.g{color:#58d68d}.r{color:#ff6b7a}.y{color:#e0b341}
.note{font-size:11px;color:#7d7690;margin-top:9px;line-height:1.7}
table{width:100%;border-collapse:collapse;font-size:12px;font-variant-numeric:tabular-nums}
th{color:#7d7690;font-weight:500;font-size:10.5px;text-align:right;padding:5px 2px;border-bottom:1px solid #241f33}
th:first-child,td:first-child{text-align:left}
td{padding:5px 2px;text-align:right;border-bottom:1px solid #1a1726;color:#cfc9df}
.pill{display:inline-block;font-size:10px;padding:1px 7px;border-radius:20px;border:1px solid #2f2a44;color:#a79fc0}
.pool{display:flex;flex-wrap:wrap;gap:5px;margin-top:4px}
.pool b{display:inline-block;width:29px;height:26px;line-height:26px;text-align:center;background:#1d2b3a;color:#8fd0f0;
border-radius:6px;font-size:12.5px;font-weight:600;font-variant-numeric:tabular-nums}
.sxrow{font-size:12.5px;color:#c9c2dd}
.sxrow em{font-style:normal;font-weight:700;color:#f0d27a;margin:0 3px}
.band{display:flex;flex-wrap:wrap;gap:2px;margin:2px 0 10px}
.band i{width:5px;height:12px;border-radius:1px;display:block}
.yhead{font-size:11px;color:#7d7690;margin:8px 0 4px;display:flex;justify-content:space-between}
.chips{display:flex;gap:6px;margin-bottom:10px}
.chip{font-size:11.5px;padding:5px 11px;border-radius:20px;background:#1b1830;border:1px solid #2a2440;color:#9a93b0}
.chip.on{background:#2a2140;border-color:#5b4b8a;color:#e0d8ff}
.rw{padding:6px 0;border-bottom:1px solid #1a1726;content-visibility:auto;contain-intrinsic-size:auto 48px}
.rw .l1{display:flex;align-items:center;gap:6px;font-size:11.5px;font-variant-numeric:tabular-nums}
.rw .pp{color:#6f6885;width:30px;white-space:nowrap;font-size:11px}
.rw .dd{color:#8b85a0;width:40px}
.rw .tt{font-weight:700;font-size:13px;width:24px;color:#e8e4f0}
.rw .ss{color:#a79fc0;width:16px}
.rw .kk{margin-left:auto;font-size:10.5px;padding:1px 7px;border-radius:20px}
.rw.hit .kk{background:rgba(88,214,141,.14);color:#58d68d}
.rw.miss .kk{background:rgba(255,107,122,.13);color:#ff6b7a}
.rw .l2{display:flex;align-items:center;gap:6px;margin-top:3px}
.rw .gs{font-size:10.5px;color:#6f6885;letter-spacing:.5px;flex:0 0 auto}
.rw .ns{font-size:11px;color:#a29ab8;letter-spacing:.2px;font-variant-numeric:tabular-nums;word-spacing:2px}
.rw.hit .ns{color:#9fd8b8}
.hide{display:none}
"""

def bars(year,yrs):
    seg=[r for r in rows if r["d"][:4]==year]
    out=[]
    for r in seg:
        out.append('<i style="background:%s"></i>' % (GREEN if r["hit"] else "rgba(255,107,122,.55)"))
    h=sum(1 for r in seg if r["hit"])
    return '<div class="yhead"><span>%s 年</span><span>%d/%d · %.1f%%</span></div><div class="band">%s</div>' % (year,h,len(seg),h/len(seg)*100,"".join(out))

def rowhtml(r):
    nums=" ".join("%02d"%n for n in r["c"])
    cls="hit" if r["hit"] else "miss"
    return ('<div class="rw %s"><div class="l1"><span class="pp">%d</span><span class="dd">%s</span>'
            '<span class="tt">%02d</span><span class="ss">%s</span><span class="kk">%s</span></div>'
            '<div class="l2"><span class="gs">%s</span><span class="ns">%s</span></div></div>') % (
            cls,r["p"],r["d"][5:],r["te"],r["sx"],"中" if r["hit"] else "未中","".join(r["g"]),nums)

pool=d["next_pool"]
poolhtml="".join('<b>%02d</b>'%n for n in pool)
g3=d["next_g3"]
yr_rows="".join('<tr><td>%s</td><td>%d</td><td>%d</td><td class="%s">%.2f%%</td><td class="%s">%+.2f</td></tr>' % (
    y,n,h,"g" if h/n*100>=28.26 else "r",h/n*100,"g" if (h/n*100-28.26)>=0 else "r",(h/n*100-28.26)) for y,n,h,p in years)
bandhtml="".join(bars(y,years) for y,n,h,p in years)
rowshtml="".join(rowhtml(r) for r in list(reversed(rows)))

HTML = '<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
HTML += '<title>三肖逐期命中</title><style>' + CSS + '</style></head><body><div class="wrap">'
HTML += '<h1>三肖逐期命中图</h1>'
HTML += '<div class="sub">澳彩 %d 期全量回放 · 每期三肖 = 当期冷肖六肖的后三位<br>三肖号码合计 13 码，特码落在码内即中</div>' % tot
HTML += '<div class="card"><h2>全量结果</h2><div class="big">'
HTML += '<div><div class="v g">%.2f%%</div><div class="l">命中率</div></div>' % rate
HTML += '<div><div class="v">%d/%d</div><div class="l">中 / 总期数</div></div>' % (hit,tot)
HTML += '<div><div class="v y">%.0f</div><div class="l">均码</div></div>' % avg
HTML += '</div><div class="note">平衡线 %.2f%%（%d 码 ÷ 46），实测 28.20%%，差 <span class="%s">%+.2f</span> 个点，等于每元 <span class="%s">%+.2f%%</span> —— 基本就是公平盘。<br>最长连空 %d 期，当前连空 %d 期。</div></div>' % (
    base,int(avg),"g" if roi>=0 else "r",roi,"g" if roi>=0 else "r",roi,d["maxmiss"],d["curmiss"])
HTML += '<div class="card"><h2>335 期（12-01）三肖</h2><div class="sxrow">六肖 <em>%s</em> 取末三肖 → <em>%s</em></div>' % (" ".join(d["next_g6"]), " ".join(g3))
HTML += '<div class="pool">' + poolhtml + '</div><div class="note">13 码。本期六肖 25 码的推导已含 334 期开出的羊（24）。</div></div>'
HTML += '<div class="card"><h2>逐年命中</h2><table><tr><th>年</th><th>期数</th><th>中</th><th>命中率</th><th>差平衡线</th></tr>' + yr_rows + '</table>'
HTML += '<div class="note">年度波动 26.1%–29.9%：2021、2025 正好压线，2023、2026 略超，2020、2022、2024 略欠。330 期样本的标准差约 ±2.5 点，这个幅度属于正常抖动。</div></div>'
HTML += '<div class="card"><h2>逐期命中条带</h2><div class="note" style="margin:0 0 6px">每格一期，从左到右按时间排列，绿=中，红=未中。</div>' + bandhtml + '</div>'
HTML += '<div class="chips"><span class="chip on" data-f="all">全部 %d</span><span class="chip" data-f="hit">中 %d</span><span class="chip" data-f="miss">未中 %d</span></div>' % (tot,hit,tot-hit)
HTML += '<div class="card" style="padding:10px 12px"><h2 style="margin-bottom:6px">逐期明细（最近在上）</h2>' + rowshtml + '</div>'
HTML += '</div><script>'
HTML += 'document.querySelectorAll(".chip").forEach(function(c){c.onclick=function(){'
HTML += 'document.querySelectorAll(".chip").forEach(function(x){x.classList.remove("on")});c.classList.add("on");'
HTML += 'var f=c.dataset.f;document.querySelectorAll(".rw").forEach(function(r){'
HTML += 'r.classList.toggle("hide", f!=="all" && !r.classList.contains(f));});};});'
HTML += '</script></body></html>'
open("三肖逐期命中.html","w",encoding="utf-8").write(HTML)
print("ok",len(HTML), "行",len(rows))
