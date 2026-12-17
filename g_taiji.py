# -*- coding: utf-8 -*-
import json

t1 = json.load(open("taiji.json"))
t2 = json.load(open("taiji2.json"))
R16 = t1["curve"]

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{background:#0b0a10;color:#e8e4f0;font-family:-apple-system,"PingFang SC",sans-serif;font-size:14px;line-height:1.62;padding:14px 12px 34px}
.hd{font-size:22px;font-weight:800;letter-spacing:-.3px}
.sub{color:#8b849e;font-size:12.5px;margin-top:5px;line-height:1.55}
.card{background:#15131e;border-radius:14px;padding:14px 11px;margin-top:13px;border:1px solid #221f2e}
h2{font-size:15.5px;font-weight:700;margin-bottom:11px}
h3{font-size:13px;font-weight:600;color:#b9b1cc;margin:13px 0 6px}
.note{color:#9a93b0;font-size:12px;margin-top:9px;line-height:1.62}
.lead{background:#1a1726;border:1px solid #2c2740;border-radius:13px;padding:13px;margin-top:13px;font-size:13.5px}
.kpi{display:flex;gap:8px;margin-top:12px}
.kp{flex:1;background:#15131e;border:1px solid #262233;border-radius:12px;padding:11px 4px;text-align:center}
.kp b{display:block;font-size:19px;font-weight:800}
.kp span{display:block;font-size:9.5px;color:#8b849e;margin-top:3px}
table{width:100%;border-collapse:collapse;font-size:12.2px}
th{font-size:10.5px;color:#6f6885;font-weight:500;padding:5px 2px;border-bottom:1px solid #2a2538}
td{padding:5.5px 2px;border-bottom:1px solid #1e1b28}
td.n{text-align:right;font-variant-numeric:tabular-nums}
td.c{text-align:center}
.g{color:#58d68d}.r{color:#ff6b7a}.y{color:#e0b341}.d{color:#6f6885}
.num{display:flex;flex-wrap:wrap;gap:5px;margin-top:6px}
.num b{background:#232032;border:1px solid #332c4a;border-radius:7px;padding:3px 7px;font-size:12.5px}
.ok{background:#152218;border:1px solid #2a4433;border-radius:12px;padding:12px;margin-top:12px;font-size:13px}
.warn{background:#241a1d;border:1px solid #3a2430;border-radius:12px;padding:12px;margin-top:12px;font-size:13px}
.big{display:flex;gap:10px;margin-top:10px}
.big div{flex:1;background:#1a1726;border-radius:11px;padding:11px;text-align:center}
.big b{display:block;font-size:20px;font-weight:800}
.big span{font-size:10px;color:#8b849e;display:block;margin-top:2px}
.tao{display:flex;align-items:center;gap:14px;margin-top:6px}
.tao .txt{flex:1;font-size:12.5px;color:#b0a8c4;line-height:1.8}
.tao .txt em{color:#e8e4f0;font-style:normal;font-weight:600}
"""

B = []
A = B.append
A("<div class='hd'>太极打漂移：最后打到哪</div>")
A("<div class='sub'>阴阳重心 · 物极必反 · 四象轮转 · 八卦流转 · 对极对称 —— 九种推演，一路收到落点</div>")
A("<div class='lead'>太极讲的是<b>消长</b>：阳长到极处必转阴。漂移就是这条曲线的重心在挪。<br>"
  "那就把 49 码装进太极盘，让阴阳重心自己走，看它最后停在哪一格。</div>")

A("<div class='kpi'>")
A("<div class='kp'><b class='y'>+5</b><span>当前阳盛度 S₁₃</span></div>")
A("<div class='kp'><b class='r'>1</b><span>三段都为正的组合</span></div>")
A("<div class='kp'><b class='g'>0.45</b><span>那一个的每元收益 %</span></div>")
A("</div>")

# 一 太极盘
A("<div class='card'><h2>一、先把 49 码装进太极盘</h2>")
A("<div class='tao'>")
A("<svg width='134' height='134' viewBox='0 0 140 140'>")
A("<circle cx='70' cy='70' r='62' fill='#0e1428' stroke='#5a7dd5' stroke-width='1'/>")
A("<path d='M70 8 A62 62 0 0 1 70 132 A31 31 0 0 1 70 70 A31 31 0 0 0 70 8 Z' fill='#2b2110' stroke='#e0b341' stroke-width='1'/>")
A("<circle cx='70' cy='39' r='10' fill='#5a7dd5'/>")
A("<circle cx='70' cy='101' r='10' fill='#e0b341'/>")
A("<text x='112' y='64' fill='#e0b341' font-size='10' font-weight='bold'>阳</text>")
A("<text x='22' y='64' fill='#6f8fe0' font-size='10' font-weight='bold'>阴</text>")
A("</svg>")
A("<div class='txt'>阳（奇）<em>25 码</em>　阴（偶）<em>24 码</em><br>"
  "全 2448 期：阳出 <em>1263</em> 次，阴出 <em>1185</em> 次<br>"
  "差 78 次，σ=24.7，<em>z=+1.58</em>，在噪声里</div>")
A("</div>")
A("<div class='note'>奇为阳、偶为阴，这是《系辞》“天一地二”的老规矩。49 码分下来，阳多一个（1 到 49 共 25 个奇数），"
  "所以太极盘的阳鱼比阴鱼胖一点——这 1 个码的差，后面会变成 0.5 个点的成本。</div></div>")

# 二 漂移曲线
A("<div class='card'><h2>二、让重心自己走：S 曲线</h2>")
A("<div class='note' style='margin:0 0 4px'>S₁₃ = 最近 13 期里，奇数记 +1、偶数记 −1，加总。"
  "淡的是每期原值（高频抖动），亮的是它的 60 期重心（低频）。<b>漂移看的是亮的这条。</b></div>")
step = max(1, len(R16) // 150)
raw = R16[::step]
ma = []
for i in range(len(raw)):
    e = i * step
    seg = R16[max(0, e - 60): e + 1]
    ma.append(sum(seg) / len(seg))
W, H, PAD = 356, 130, 8
n = len(raw)
def px(i): return PAD + i * (W - 2 * PAD) / max(1, n - 1)
def py(v): return H / 2 - v / 11.0 * (H / 2 - 4)
pts_raw = " ".join("%.1f,%.1f" % (px(i), py(v)) for i, v in enumerate(raw))
pts_ma = " ".join("%.1f,%.1f" % (px(i), py(v)) for i, v in enumerate(ma))
A("<svg width='100%' viewBox='0 0 356 148' style='margin-top:4px'>")
A("<rect x='0' y='0' width='356' height='130' fill='#0f0d17'/>")
A("<line x1='%d' y1='%.1f' x2='%d' y2='%.1f' stroke='#3a3550'/>" % (PAD, H / 2, W - PAD, H / 2))
for lv in (5, -5):
    A("<line x1='%d' y1='%.1f' x2='%d' y2='%.1f' stroke='#e0b341' stroke-dasharray='3 3' opacity='.4'/>" % (PAD, py(lv), W - PAD, py(lv)))
A("<polyline points='%s' fill='none' stroke='#6b5fc0' stroke-width='0.8' opacity='.55'/>" % pts_raw)
A("<polyline points='%s' fill='none' stroke='#e0b341' stroke-width='2'/>" % pts_ma)
A("<circle cx='%.1f' cy='%.1f' r='3' fill='#ff6b7a'/>" % (px(n - 1), py(ma[-1])))
A("<text x='%d' y='%.1f' fill='#6f6885' font-size='8'>+5</text>" % (PAD + 2, py(5) - 3))
A("<text x='%d' y='%.1f' fill='#6f6885' font-size='8'>−5</text>" % (PAD + 2, py(-5) + 10))
A("<text x='%d' y='%.1f' fill='#6f6885' font-size='8'>0</text>" % (PAD + 2, py(0) - 3))
A("</svg>")
mn, mx = min(ma), max(ma)
av = sum(ma) / len(ma)
A("<div class='note'>60 期重心在 <b>%.2f 到 %+.2f</b> 之间来回摆，六年均值只有 <b>%+.2f</b>"
  "——相当于每 13 期里奇数平均多出 %.2f 个。<br>"
  "它有摆动，但<b>没有单向漂移</b>：一头一尾差不多高，中途上去了又下来。"
  "原值那些尖刺是 13 期窗口的短期抖动，跟“重心在挪”是两回事。</div></div>" % (mn, mx, av, av))

# 三 九个变体
A("<div class='card'><h2>三、九种推演，一路打下来</h2>")
A("<table><tr><th>推演</th><th class='n'>码数</th><th class='n'>命中率</th><th class='n'>每元</th></tr>")
rows = [("t1_3", "阴阳反转 k=3"), ("t1_5", ""), ("t1_8", ""), ("t1_13", ""), ("t1_21", ""),
        ("t2_13_7", ""), ("t2_13_5", ""), ("t3_stay", ""), ("t3_clock", ""), ("t4_r2", ""), ("t5_best", "")]
for k, _ in rows:
    v = t1[k]
    cl = "g" if v["per"] > 0 else "r"
    A("<tr><td>%s</td><td class='n d'>%s</td><td class='n d'>%s%%</td><td class='n %s'>%+.2f%%</td></tr>"
      % (v["name"], ("%.0f" % v["size"]) if v["size"] else "—", v["rate"], cl, v["per"]))
A("</table>")
A("<div class='note'>太极阴阳越敏感（k 越小）越糟，k=13 最好也就是 51.18%——但阳 25 阴 24 的平衡线是 52.17% 和 54.35%，"
  "<b>51.18% 离打平还差 1 个点</b>。<br>四象（太阳/少阳/太阴/少阴）转移卡方只有 <b>4.03</b>（df=9，p=0.909），"
  "四象之间几乎完全独立；八卦卡方 <b>48.14</b>（df=49，p=0.508），也不显著。</div></div>")

# 四 三段对照：核心
A("<div class='card'><h2>四、谁在崩，谁不崩</h2>")
A("<div class='note' style='margin-top:0'>把 2247 期从中间切开：前 999 期（2020-10 到 2024-05）建规则，后 1248 期（2024-05 至 2026-11）只看不学。</div>")
A("<table><tr><th>池</th><th class='n'>码</th><th class='n'>全样本</th><th class='n'>前半</th><th class='n'>后半</th></tr>")
segs = [("seg_9", "尾 9", "y"), ("seg_69", "尾 6+9", "y"), ("seg_39", "尾 3+9", "d"),
        ("seg_369", "尾 3+6+9", "g"), ("seg_60", "尾 6+0", "d")]
for k, nm, cl in segs:
    v = t2[k]
    a, b, al = v["a"]["per"], v["b"]["per"], v["all"]["per"]
    A("<tr><td>%s</td><td class='n d'>%d</td><td class='n %s'>%+.2f</td><td class='n %s'>%+.2f</td><td class='n %s'>%+.2f</td></tr>"
      % (nm, v["all"]["size"], "g" if al > 0 else "r", al, "g" if a > 0 else "r", a, "g" if b > 0 else "r", b))
bg = t2["bagua_oos"]
A("<tr><td>八卦挑最优</td><td class='n d'>6.8</td><td class='n g'>+5.60</td><td class='n g'>+16.49</td><td class='n r'>−14.88</td></tr>")
A("</table>")
A("<div class='warn'><b>这张表是整轮的重点。</b><br>"
  "全样本最好看的是<b>尾 9</b>（+6.45%）和<b>八卦</b>（+5.60%）。切到后半段：尾 9 变成 <b>−0.48%</b>，八卦变成 <b>−14.88%</b>。<br>"
  "最平庸的是<b>尾 3+6+9</b>：全样本 +0.45、前半 +0.38、后半 +0.50。三段一模一样。<br>"
  "看着不性感，但它没塌。</div>")
A("<div class='ok'><b>太极在这儿给了一个很正经的回答：</b>不能偏取。"
  "3、6、9 是一个完整的盘面，砍掉 3 只留 6 和 9，前半年还灵，后半年就散了——"
  "这就是“阴中有阳、阳中有阴”的意思：<b>取象要取整块，取半边必失。</b></div></div>")

# 五 落点
A("<div class='card'><h2>五、那它最后打到哪</h2>")
A("<div class='note' style='margin-top:0'>按太极的顺序往下收：<b>定阴阳 → 定四象 → 在 0369 里定尾</b>。</div>")
A("<table>")
A("<tr><td>① 阴阳</td><td class='n d'>S₁₃ = +5，阳盛到极</td></tr>")
A("<tr><td>② 太极反转</td><td class='n y'>阳极生阴 → 下一期走阴（偶）</td></tr>")
A("<tr><td>③ 阴中取整块</td><td class='n d'>偶尾 0 2 4 6 8，落在 0369 盘里的只有 0 和 6</td></tr>")
A("<tr><td>④ 落到码</td><td class='n d'>尾 6+0 = 9 码</td></tr>")
A("</table>")
A("<div class='num'>")
for v in [6, 10, 16, 20, 26, 30, 36, 40, 46]:
    A("<b>%02d</b>" % v)
A("</div>")
A("<div class='note'>这 9 码：全样本 19.58%（每元 +0.08%），前半 18.52%（−5.35%），后半 20.43%（+4.43%）。"
  "<b>打平，不稳，能报出落点但不敢压。</b></div>")
A("<div class='warn'>太极推到第 4 层就只剩这 9 码，再往下收就该是 1 码了。"
  "但每收一层，前半年和后半年就开始分家——<b>这是“收得越准、越靠运气”的代价</b>。</div></div>")

A("<div class='ok'><b>334 期（12-01）</b>"
  "<div class='sub' style='margin-top:8px;color:#9a93b0'>太极不偏 · 尾 3 6 9 整块 · 15 码</div><div class='num'>")
for v in [3, 6, 9, 13, 16, 19, 23, 26, 29, 33, 36, 39, 43, 46, 49]:
    A("<b>%02d</b>" % v)
A("</div>")
A("<div class='note' style='color:#8fa98f'>太极推演的落点（尾 6+0 的 9 码）在上面，只作参考。"
  "三段都对得上的，还是这一副 15 码。</div></div>")

A("<div class='note' style='margin-top:14px;color:#6f6885'>口径：2248 期，回测窗口 201 起共 2247 期；切点第 1200 期（2024-05）。"
  "每元 = 命中率×46÷码数 − 1。</div>")

html = "<html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><style>" + CSS + "</style></head><body>" + "\n".join(B) + "</body></html>"
open("太极打漂移.html", "w", encoding="utf-8").write(html)
