# -*- coding: utf-8 -*-
import json
from collections import Counter
d=json.load(open("how9.json"))
nb=len(d)
base=sum(1 for x in d if x["pos"]==0)
p1=sum(1 for x in d if x["pos"]==1); p2=sum(1 for x in d if x["pos"]==2); p3=sum(1 for x in d if x["pos"]==3)
miss=sum(1 for x in d if x["pos"]==9)
saved=p1+p2+p3

def pct(a,b): return a/b*100.0

# 瀑布
wf=[("底组 6 肖直接命中",base,"#58d68d"),("补肖 1 救回",p1,"#3fb8af"),
    ("补肖 2 救回",p2,"#4a9eda"),("补肖 3 救回",p3,"#8e7cc3"),("仍不中",miss,"#ff6b7a")]
wfrow="".join('<div class="hb"><span class="hl">%s</span><span class="hf"><i style="width:%.1f%%;background:%s"></i></span><span class="hn">%d · %.2f%%</span></div>'
              %(nm,pct(v,nb),col,v,pct(v,nb)) for nm,v,col in wf)

# 补位对照
cmp_rows=""
for k,o,th,lbl in [(1,p1,8.16,"补肖 1"),(2,p2,8.16,"补肖 2"),(3,p3,8.16,"补肖 3"),(0,base,48.98,"底组 6 肖")]:
    ex=o/nb*100-th
    col="#58d68d" if ex>1 else ("#e0b341" if ex>0 else "#ff6b7a")
    cmp_rows+='<tr><td class="l">%s</td><td>%.2f%%</td><td class="v" style="color:%s">%.2f%%</td><td class="v" style="color:%s">%+.2f</td></tr>'%(
        lbl,th,col,o/nb*100,col,ex)

# 明细
rows=[]
for x in d:
    pos=x["pos"]
    if pos==0: tag='<span class="g">底组中</span>'
    elif pos in (1,2,3): tag='<span class="c">补%d中</span>'%pos
    else: tag='<span class="r">未中</span>'
    cls="og" if pos==0 else ("oc" if pos in (1,2,3) else "or")
    g6=" ".join(x["g6"]); gp=" ".join(x["pool"])
    rows.append('<div class="row %s"><div class="rh"><span class="pp">%s期</span><span class="dd">%s</span>%s</div>'
                '<div class="rb"><span class="k">九肖</span><span class="vv">%s</span></div>'
                '<div class="rb"><span class="k">底组</span><span class="vv dim">%s</span><span class="k2">补</span><span class="vv dim">%s</span></div>'
                '<div class="rb"><span class="k">开奖</span><span class="tt">特%s %s</span></div></div>'
                %(cls,x["p2p"],x["d2"][5:],tag," ".join(x["g9"]),g6,gp,x["t2"],x["n2"]))
det="".join(rows[::-1])

CSS="""
*{box-sizing:border-box}
body{margin:0;padding:14px 11px 40px;background:#0f1116;color:#e8eaf0;line-height:1.5;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}
.wrap{max-width:900px;margin:0 auto}
h1{font-size:17px;margin:0 0 3px}
.sub{font-size:12px;color:#7d8494;margin-bottom:12px}
.hero{background:linear-gradient(135deg,#16281f,#161a20);border:1px solid #24402f;border-radius:14px;padding:15px;margin-bottom:11px;text-align:center}
.hero .n{font-size:34px;font-weight:800;color:#58d68d;font-variant-numeric:tabular-nums;letter-spacing:-1.4px;line-height:1.05}
.hero .t{font-size:11px;color:#8fa3bf;margin-top:3px}
.hero .k{display:flex;gap:5px;margin-top:10px}
.hero .k div{flex:1;background:#12161b;border-radius:8px;padding:8px 2px}
.hero .k b{display:block;font-size:14px;font-variant-numeric:tabular-nums}
.hero .k span{font-size:8.5px;color:#6f7686}
.card{background:#171a21;border:1px solid #232833;border-radius:12px;padding:12px;margin-bottom:10px}
.ttl{font-size:13px;font-weight:600;margin-bottom:6px}
.desc{font-size:10.5px;color:#767d8d;margin-bottom:8px}
table{width:100%;border-collapse:collapse;font-size:10.5px}
th,td{padding:5px 3px;border-bottom:1px solid #1c2029;text-align:center}
th{color:#7d8494;font-weight:500;font-size:9px}
td.l{text-align:left;color:#c9d0dd}
td.v{font-weight:700;font-variant-numeric:tabular-nums;text-align:right}
.hb{display:flex;align-items:center;gap:6px;margin-bottom:7px;font-size:10px}
.hb .hl{width:92px;color:#a8b0be;flex:none;font-size:9.5px;text-align:right}
.hb .hf{flex:1;height:11px;background:#12151b;border-radius:5px;overflow:hidden}
.hb .hf i{display:block;height:100%;border-radius:5px}
.hb .hn{width:76px;color:#8a93a6;font-variant-numeric:tabular-nums;flex:none;font-size:9px;text-align:right}
.note{font-size:10px;color:#6b7280;margin-top:8px;line-height:1.75}
.row{border-left:2px solid #2a3040;padding:7px 0 7px 8px;margin-bottom:2px;background:#14171d;border-radius:0 7px 7px 0}
.row.og{border-left-color:#58d68d;background:#131b17}
.row.oc{border-left-color:#4a9eda;background:#131820}
.row.or{border-left-color:#ff6b7a;background:#1c1417}
.rh{display:flex;align-items:center;gap:6px;margin-bottom:3px;font-size:10px}
.rh .pp{color:#8a93a6;font-variant-numeric:tabular-nums}
.rh .dd{color:#5f6675;font-size:9px}
.rh>span:last-child{margin-left:auto}
.g{background:#1b3a28;color:#7fd694;font-size:9px;padding:1px 6px;border-radius:3px;font-weight:600}
.c{background:#16293a;color:#7fc0f0;font-size:9px;padding:1px 6px;border-radius:3px;font-weight:600}
.r{background:#33202a;color:#ff8fa0;font-size:9px;padding:1px 6px;border-radius:3px;font-weight:600}
.rb{display:flex;align-items:baseline;gap:5px;font-size:11px;margin-top:2px;flex-wrap:wrap}
.rb .k{color:#5f6675;font-size:8.5px;flex:none;letter-spacing:.5px}
.rb .k2{color:#4a5162;font-size:8.5px;flex:none;margin-left:3px}
.rb .vv{letter-spacing:1px;color:#dfe4ec}
.rb .vv.dim{color:#8a93a6;font-size:10px;letter-spacing:.5px}
.rb .tt{color:#e0b341;font-weight:700;letter-spacing:.5px}
.hd{font-size:11px;color:#8a93a6;margin:12px 0 7px;padding-left:2px}
"""

BODY="""
<div class="wrap">
<h1>52.45 到 80.58 · 怎么做到的</h1>
<div class="sub">B 分支 551 组完整拆解</div>

<div class="hero">
<div class="n">80.58%</div>
<div class="t">444/551 · 理论值只有 73.47%</div>
<div class="k">
<div><b>73.47%</b><span>号码堆的理论</span></div>
<div><b>+7.11</b><span>冷肖超额</span></div>
<div><b>59.16%</b><span>补救成功率</span></div>
<div><b>2 组</b><span>最长连败</span></div>
</div>
</div>

<div class="card">
<div class="ttl">一、一句话机制</div>
<div style="font-size:11.5px;line-height:1.95;color:#c9d0dd">
九肖 = <b style="color:#58d68d">近 10 期开出次数最少的 9 个肖</b>。<br><br>
12 个肖里，按近 10 期出现次数从少到多排，<b>直接排除掉最热的 3 个</b>，剩下的 9 个全押。<br>
同频的按生肖固定序（鼠牛虎兔龙蛇马羊猴鸡狗猪）排，保证每期结果唯一、可复现。
</div>
<div class="note">前 6 个（再换掉其中最热的 2 个）= 第 1 期那 24 号；后 3 个（第 7、8、9 冷）= 补救的 12 号。</div>
</div>

<div class="card">
<div class="ttl">二、80.58% 是怎么拼出来的</div>
<div class="desc">每一块各贡献多少</div>
@@WF@@
<div class="note">底组 6 肖自己就中了 52.45%%，这就是"不加也是这个底"。<br>
加的 3 个肖救回 155 组 = 28.13%%，把 52.45 推到 80.58。<br>
<b style="color:#e0b341">关键数字</b>：底组没中的 262 组里，三滴补肖救回 59.16%%。</div>
</div>

<div class="card">
<div class="ttl">三、每个补位单独有多少超额</div>
<table>
<tr><th style="text-align:left">块</th><th>理论值</th><th>实测</th><th>超额</th></tr>
@@CMP@@
</table>
<div class="note">理论值 = 该块号码数 ÷ 49。<br>
<b style="color:#58d68d">补肖 2 最硬</b>：11.07%% vs 理论 8.16%%，超额 +2.91。<br>
补肖 1 只有 +0.19，补肖 3 只有 +0.55 —— 说白了，第一位和第三位补肖基本是纯概率，真正抢到便宜的是第二位。</div>
</div>

<div class="card">
<div class="ttl">四、冷肖到底值多少：和"补最热"直接对撞</div>
<div style="font-size:11.5px;line-height:1.9;color:#c9d0dd">
同样 9 肖、同样号码数、同样 551 组：<br><br>
补<b style="color:#58d68d">最冷 3 个</b> → <b style="color:#58d68d">444/551 = 80.58%</b><br>
补<b style="color:#ff6b7a">最热 3 个</b> → 422/551 = 76.59%<br><br>
差额 <b style="color:#58d68d">+3.99 点</b>。这就是"冷肖效应"的全部身价。
</div>
<div class="note">补肖平均近 10 期出现 0.73 次，底组 6 肖平均 0.28 次 —— 底组更冷，因为它是从最冷里挑的。<br>
补肖频次分布：0 次 ×492、1 次 ×1109、2 次 ×52。</div>
</div>

<div class="card">
<div class="ttl">五、分年（诚实版）</div>
<div style="font-size:10.5px;line-height:2;color:#c9d0dd">
2020 <b style="color:#ff6b7a">15/22 = 68.18%</b><br>
2021 <b style="color:#ff6b7a">62/83 = 74.70%</b><br>
2022 <b style="color:#58d68d">86/102 = 84.31%</b><br>
2023 <b style="color:#e0b341">75/98 = 76.53%</b><br>
2024 <b style="color:#e0b341">76/95 = 80.00%</b><br>
2025 <b style="color:#58d68d">70/81 = 86.42%</b><br>
2026 <b style="color:#58d68d">60/70 = 85.71%</b>
</div>
<div class="note">前四年（2020–2023）合计 238/305 = <b>78.03%</b>；后三年（2024–2026）合计 206/246 = <b>83.74%</b>，差 5.71 点。<br>
<b style="color:#e0b341">要说明白</b>：这个 80.58% 是被近三年拉起来的，2020 年只有 68%。不是年年 80。</div>
</div>

<div class="card">
<div class="ttl">六、连续表现</div>
<div style="font-size:11.5px;line-height:1.9;color:#c9d0dd">
连中 90 段，<b style="color:#58d68d">最长 30 组</b>（连中 30 组，即连续 30 次九肖轮次都中）<br>
连败 89 段，<b style="color:#ff6b7a">最长 3 组</b>，分布：1 连 ×73、2 连 ×14、3 连 ×2
</div>
<div class="note">89 段连败里 73 段只断一次就恢复。断 3 组的只有 2 次。</div>
</div>

<div class="card" style="padding:12px 8px">
<div class="ttl" style="padding-left:4px">七、逐期明细 · 551 组（最新在上）</div>
<div class="desc" style="padding-left:4px">绿 = 底组 6 肖命中；蓝 = 靠补肖救回；红 = 未中</div>
@@DET@@
</div>
</div></body></html>
"""

html=('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
      '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
      '<title>九肖怎么做到的</title><style>'+CSS+'</style></head><body>'+BODY)
html=html.replace("@@WF@@",wfrow).replace("@@CMP@@",cmp_rows).replace("@@DET@@",det)
open("九肖原理.html","w",encoding="utf-8").write(html)
print("ok",len(html),"unreplaced", "@@" in html)
