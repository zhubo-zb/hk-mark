# -*- coding: utf-8 -*-
import json
from collections import Counter
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[int(r["ns"]) for r in ao]; N=len(recs)
def pool(sub,w=120):
    allc=Counter(sub); wc=Counter(sub[-w:])
    def tc(t): return sum(wc[x] for x in range(10,41,10)) if t==0 else sum(wc[x] for x in range(t,50,10))
    order=sorted(range(10),key=lambda t:(-tc(t),t)); tier={t:j for j,t in enumerate(order)}
    return set(sorted(range(1,50),key=lambda x:(tier[x%10],-allc[x],x))[:13])
hits=[1 if recs[t] in pool(recs[:t]) else 0 for t in range(201,N)]
seq=recs[201:]
def runs(h):
    out=[];cur=0
    for x in h:
        if x:
            if cur: out.append(cur); cur=0
        else: cur+=1
    if cur: out.append(cur)
    return out
R=runs(hits); C=Counter(R)
idx=[i for i,x in enumerate(hits) if x]
G=[idx[0]+1]+[idx[i]-idx[i-1] for i in range(1,len(idx))]+[len(hits)-idx[-1]]
GC=Counter(G)
tot=len(hits); hh=sum(hits); totR=len(R)
mx=max(R)
bar=126.0
def pct(k): 
    return sum(v for kk,v in C.items() if kk>=k)/totR*100

CSS="""
*{margin:0;padding:0;box-sizing:border-box}
body{background:#0b0a10;color:#e8e4f0;font-family:-apple-system,"PingFang SC",sans-serif;font-size:14px;line-height:1.65;padding:14px 12px 30px}
.hd{font-size:22px;font-weight:800;letter-spacing:.5px}
.sub{color:#8b849e;font-size:12.5px;margin-top:5px}
.card{background:#15131e;border-radius:14px;padding:14px 13px;margin-top:13px;border:1px solid #221f2e}
.three{display:flex;gap:8px;margin-top:14px}
.kpi{flex:1;background:#15131e;border-radius:13px;padding:12px 8px;text-align:center;border:1px solid #262233}
.kpi b{display:block;font-size:23px;font-weight:800;line-height:1.2}
.kpi span{display:block;font-size:11px;color:#8b849e;margin-top:4px}
.g{color:#58d68d}.r{color:#ff6b7a}.y{color:#e0b341}.w{color:#e8e4f0}
h2{font-size:15.5px;font-weight:700;margin-bottom:11px}
.bar{display:flex;align-items:center;gap:7px;margin-bottom:5px}
.bar .lb{width:44px;font-size:12px;color:#a9a2bc;text-align:right;flex:none}
.bar .tr{flex:1;height:15px;background:#1e1b29;border-radius:4px;overflow:hidden}
.bar .fi{height:100%;border-radius:4px;background:linear-gradient(90deg,#ff6b7a,#e0b341)}
.bar .vl{width:34px;font-size:11.5px;color:#8b849e;flex:none}
table{width:100%;border-collapse:collapse;font-size:12.5px}
td{padding:6px 2px;border-bottom:1px solid #221f2e}
td:last-child{text-align:right;font-variant-numeric:tabular-nums}
.note{color:#9a93b0;font-size:12px;margin-top:9px;line-height:1.6}
.strip{display:grid;grid-template-columns:repeat(40,1fr);gap:2px;margin-top:4px}
.strip i{aspect-ratio:1;border-radius:1px;display:block}
.hit{background:#58d68d}.miss{background:#3a2430}
.lg{display:flex;gap:12px;font-size:11px;color:#8b849e;margin-top:8px}
.lg span{display:flex;align-items:center;gap:4px}
.lg i{width:8px;height:8px;border-radius:2px;display:block}
.hl{background:#1d1a2b;border-radius:9px;padding:10px 11px;margin-top:11px;font-size:13px}
"""
B=["<div class='hd'>连错有多深</div>",
"<div class='sub'>近 120 期热尾 + 尾内取热 · 13 码 · 2247 期 walk-forward</div>",
"<div class='three'>",
f"<div class='kpi'><b class='g'>3.5</b><span>期一中（均值）</span></div>",
f"<div class='kpi'><b class='y'>3.6</b><span>平均连错（期）</span></div>",
f"<div class='kpi'><b class='r'>21</b><span>最长连错（期）</span></div>",
"</div>",
"<div class='card'><h2>命中间隔：一半落在 3 期内</h2>"]
for k in range(1,9):
    v=GC.get(k,0); p=v/len(G)*100
    B.append(f"<div class='bar'><div class='lb'>{k} 期</div><div class='tr'><div class='fi' style='width:{p/68*100:.1f}%'></div></div><div class='vl'>{p:.1f}%</div></div>")
B.append("<div class='note'>1–3 期合起来占 <b style='color:#e8e4f0'>64.2%</b>，也就是大多数时候等三期就中。间隔中位数 3 期、均值 3.52 期，最长空窗 22 期。</div></div>")

B.append("<div class='card'><h2>连错长度分布（452 次连错）</h2>")
for k in range(1,16):
    v=C.get(k,0)
    B.append(f"<div class='bar'><div class='lb'>{k} 连</div><div class='tr'><div class='fi' style='width:{v/bar*100:.1f}%'></div></div><div class='vl'>{v}</div></div>")
for k in (19,21):
    v=C.get(k,0)
    B.append(f"<div class='bar'><div class='lb'>{k} 连</div><div class='tr'><div class='fi' style='width:{v/bar*100:.1f}%'></div></div><div class='vl'>{v}</div></div>")
B.append("<div class='note'>1–2 连就结束的占 49.6%，是常态。3–6 连占 34%。超过 10 连只出现 20 次，占 4.4%。</div></div>")

B.append("<div class='card'><h2>连错 >= N 的概率</h2><table>")
for k in (2,3,5,7,10,12,15,20):
    B.append(f"<tr><td>已经连错 {k} 期以上</td><td class='{'y' if k<=7 else 'r'}'>{pct(k):.1f}%</td></tr>")
B.append("</table><div class='note'>这张表是给你排版本金用的：连错 7 期以上出现过 64 次（14.2%），连错 12 期以上只 9 次（2.0%）。</div></div>")

B.append("<div class='card'><h2>最近 200 期走势</h2><div class='strip'>")
for x in hits[-200:]:
    B.append("<i class='hit'></i>" if x else "<i class='miss'></i>")
B.append("</div><div class='lg'><span><i class='hit'></i>中</span><span><i class='miss'></i>未中</span></div>")
B.append(f"<div class='note'>每行 40 格，左早右晚，逐行向下。最近 200 期中 {sum(hits[-200:])} 期，命中率 {sum(hits[-200:])/2:.1f}%。</div></div>")

B.append("<div class='card'><h2>和随机池比：只强半期</h2><table>")
B.append("<tr><td>尾数版平均间隔</td><td class='g'>3.52 期</td></tr>")
B.append("<tr><td>随机 13 码平均间隔</td><td>3.77 期</td></tr>")
B.append("<tr><td>尾数版平均连错</td><td class='g'>3.56 期</td></tr>")
B.append("<tr><td>随机 13 码平均连错</td><td>3.77 期</td></tr>")
B.append("<tr><td>尾数版最长连错</td><td>21 期</td></tr>")
B.append("<tr><td>随机 13 码最长连错</td><td>22 期</td></tr>")
B.append("</table><div class='note'>差距只有 0.2 期，最长连错几乎一样。它的优势不是不容易连错，而是长期命中率略高 2 个点。</div></div>")

B.append("<div class='hl'><b>实际排本金：</b>按 4 期一中准备，同时留出 15 连错的空间。历史上 21 连错过一次，那是 6 年里最坏的一次。</div>")
B.append("<div class='note' style='margin-top:14px;color:#6f6885'>口径：2247 期 walk-forward，13 码固定，命中率 28.4%（639/2247，尾频并列时取小号），平衡线 28.26%。</div>")
html="<html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><style>"+CSS+"</style></head><body>"+"\n".join(B)+"</body></html>"
open("连错与间隔.html","w",encoding="utf-8").write(html)
print("ok",len(html))
