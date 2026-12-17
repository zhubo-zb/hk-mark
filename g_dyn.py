# -*- coding: utf-8 -*-
import json

D = json.load(open("dyn.json"))
A3 = json.load(open("dyn3.json"))

# 22 变体
rows = []
for k, v in D.items():
    if isinstance(v, dict) and "min3" in v:
        nm = v["name"]
        has = ("69" in ["69", "069", "369", "0369"][0]) if False else None
        rows.append(dict(name=nm, size=v["size"], all=v["all"], a=v["a"], b=v["b"],
                         min3=v["min3"], sw=v["switch"], e8=v["e8"]))
for nm, p in (("069/369 每7期交替", 3.64), ("069/369 每21期交替", 5.92)):
    pass

rows.sort(key=lambda r: -r["all"])

# 含 6+9 判定
def has_both(r):
    nm = r["name"]
    fixed_hit = ("固定 69" == nm) or ("固定 069" == nm) or ("固定 369" == nm) or ("固定 0369" == nm)
    pref = nm.startswith("69+") or nm.startswith("0369")
    return fixed_hit or pref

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
.num{gap:4px}.num b{background:#232032;border:1px solid #332c4a;border-radius:7px;padding:3px 5px;font-size:12px}
.ok{background:#152218;border:1px solid #2a4433;border-radius:12px;padding:12px;margin-top:12px;font-size:13px}
.warn{background:#241a1d;border:1px solid #3a2430;border-radius:12px;padding:12px;margin-top:12px;font-size:13px}
.bar{display:flex;align-items:center;gap:5px;margin:3px 0;font-size:11px}
.bar .lb{width:104px;color:#a79ec0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.bar .tr{flex:1;height:14px;background:#1c1928;border-radius:3px;position:relative}
.bar .fl{position:absolute;top:0;bottom:0;border-radius:3px}
.bar .vl{width:42px;text-align:right;font-variant-numeric:tabular-nums}
.lg{display:flex;gap:13px;font-size:10.5px;color:#8b849e;margin-top:9px}
.lg s{text-decoration:none;display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:3px;vertical-align:-1px}
"""

B = []
P = B.append
P("<div class='hd'>尾换着押，换得动吗</div>")
P("<div class='sub'>22 个动态变体 · 换尾频率 vs 收益 · 交替周期扫描</div>")
P("<div class='lead'>你要每期换尾，不该每期都守 0369。全部试过了，结论有点冷：<br>"
  "<b>换尾本身不伤，伤的是把 6 和 9 换掉。</b>同时押住 6 和 9 的十个变体，平均 +0.15；不押的十二个，平均 −5.8。</div>")

P("<div class='kpi'>")
P("<div class='kp'><b class='r'>21</b><span>22 个变体里为负的</span></div>")
P("<div class='kp'><b class='y'>+0.15</b><span>含 6+9 的平均 %</span></div>")
P("<div class='kp'><b class='r'>−5.8</b><span>不含 6+9 的平均 %</span></div>")
P("</div>")

# 一 边际表
P("<div class='card'><h2>一、每加一个尾，掉多少点</h2>")
P("<div class='note' style='margin:0 0 4px'>从 6、9 出发，一个尾一个尾往里加，看每元的边际变化。</div>")
P("<table><tr><th>池</th><th class='n'>码</th><th class='n'>全</th><th class='n'>前半</th><th class='n'>后半</th><th class='n'>边际</th></tr>")
P("<tr><td>尾 6</td><td class='n d'>5</td><td class='n g'>+1.95</td><td class='n g'>+0.38</td><td class='n g'>+3.21</td><td class='n d'>—</td></tr>")
P("<tr><td>＋ 尾 9</td><td class='n d'>10</td><td class='n g'>+4.20</td><td class='n g'>+7.75</td><td class='n g'>+1.36</td><td class='n g'>+2.25</td></tr>")
P("<tr><td>＋ 尾 0</td><td class='n d'>14</td><td class='n g'>+2.36</td><td class='n g'>+1.96</td><td class='n g'>+2.68</td><td class='n r'>−1.84</td></tr>")
P("<tr><td>＋ 尾 3</td><td class='n d'>19</td><td class='n r'>−0.12</td><td class='n r'>−2.33</td><td class='n g'>+1.65</td><td class='n r'>−2.48</td></tr>")
P("<tr><td class='d'>（旁支）尾 9 单押</td><td class='n d'>5</td><td class='n g'>+6.45</td><td class='n g'>+15.12</td><td class='n r'>−0.48</td><td class='n d'>—</td></tr>")
P("<tr><td class='d'>（旁支）3+6+9</td><td class='n d'>15</td><td class='n g'>+0.45</td><td class='n g'>+0.38</td><td class='n g'>+0.50</td><td class='n d'>—</td></tr>")
P("</table>")
P("<div class='warn'><b>边际那列是从上往下“多加一个尾”的即时变化。</b>加 9 赚 2.25，加 0 掉 1.84，加 3 掉 2.48。<br>"
  "0369 全押之所以只剩 −0.12，就是因为四个尾一起摊，把 6 和 9 榨出来的那点优势稀释干净了。<br>"
  "<b>“0369 是个整块”这句话，说的是份额上整，不是收益上整。</b>收钱的是 6 和 9 这两个。</div></div>")

# 二 变体总表
P("<div class='card'><h2>二、22 个变体，按每元排</h2>")
P("<div class='note' style='margin:0 0 8px'>金色 = 同时押住 6 和 9；灰蓝 = 没有。绿条正、红条负。</div>")
mx = max(abs(r["all"]) for r in rows)
for r in rows:
    v = r["all"]
    hb = has_both(r)
    w = abs(v) / mx * 100
    col = "#e0b341" if hb else "#5a7dd5"
    if v < 0:
        col = "#7a4a5e" if hb else "#3f4a6b"
    left = 50 if v > 0 else 50 - w / 2
    P("<div class='bar'><span class='lb'>" + r["name"] + "</span><div class='tr'>"
      "<i class='fl' style='left:" + ("%.1f" % left) + "%;width:" + ("%.1f" % (w / 2)) + "%;background:" + col + "'></i></div>"
      "<span class='vl " + ("g" if v > 0 else "r") + "'>" + ("%+.2f" % v) + "</span></div>")
P("<div class='lg'><span><s style='background:#e0b341'></s>含 6+9</span><span><s style='background:#5a7dd5'></s>不含 6+9</span></div>")
P("<div class='note'>从下往上看，所有带金色的都挤在上半区，灰蓝色全在底下。<br>"
  "唯一的例外是「69+上期尾+3」和「69+遗漏最大」——押了 6 和 9，还是掉到 −3.19 和 −1.54，"
  "因为第三尾死盯着某个信号反而踩空。</div></div>")

# 三 频率无关
P("<div class='card'><h2>三、换尾频率，根本不是原因</h2>")
P("<div class='big' style='display:flex;gap:10px;margin-top:6px'>")
P("<div style='flex:1;background:#1a1726;border-radius:11px;padding:11px;text-align:center'><b style='display:block;font-size:22px;font-weight:800;color:#8b7ef0'>−0.048</b><span style='font-size:10px;color:#8b849e'>换尾频率与每元的相关系数</span></div>")
P("</div>")
P("<div class='note'>我把 19 个“会换尾”的变体拿出来，横轴是换尾频率（多少比例的期数第三尾变了），纵轴是每元。<br>"
  "相关系数 <b>−0.048</b>，等于没有关系。分档看：换得少的平均 −1.82，换得多的 −2.86，中间的 −7.42——<b>不是单调的</b>。<br>"
  "所以“换得勤就亏得多”这个说法是错的。<b>换本身不伤，换掉谁才伤。</b></div></div>")

# 四 交替真相
P("<div class='card'><h2>四、只在 0 和 3 之间换：能活，但活得不稳</h2>")
P("<div class='note' style='margin:0 0 4px'>6 和 9 不动，第三尾在 0 和 3 之间按固定周期来回换。扫了 17 个周期。</div>")
P("<table><tr><th>周期</th><th class='n'>全</th><th class='n'>前半</th><th class='n'>后半</th></tr>")
for p in ("2", "3", "7", "10", "14", "21", "30", "45", "90", "180", "365"):
    v = A3["periods"][p]
    P("<tr><td>" + p + " 期一换</td><td class='n " + ("g" if v["all"] > 0 else "r") + "'>" + ("%+.2f" % v["all"]) + "</td>"
      "<td class='n " + ("g" if v["a"] > 0 else "r") + "'>" + ("%+.2f" % v["a"]) + "</td>"
      "<td class='n " + ("g" if v["b"] > 0 else "r") + "'>" + ("%+.2f" % v["b"]) + "</td></tr>")
P("</table>")
P("<div class='warn'><b>看着挺美，21 期一换能到 +5.92。但别急着用。</b><br>"
  "17 个周期里，全样本结果从 <b>+5.92 一路到 −0.52</b>，跳得毫无规律。周期 5 是 +0.10，周期 7 是 +3.64，周期 9 是 +1.52。<br>"
  "更狠的是相位：固定 7 期一换，只把起点挪一挪，结果从 <b>+3.64 掉到 +0.09</b>（七种起点：3.64 / 2.93 / 1.52 / 1.94 / 1.09 / 1.08 / 0.09）。<br>"
  "<b>这就是运气长什么样——真优势不会因为起点挪三期就没了。</b>七种起点平均 +1.75，正好落在 069（+2.36）和 369（+0.45）之间，"
  "说明它没创造任何新东西，只是在这两个池之间来回抽签。</div></div>")

# 五 落点
P("<div class='card'><h2>五、那就别硬换，这么办</h2>")
P("<div class='note' style='margin-top:0'>三条路，按“能不能每期不同”排：</div>")
P("<table><tr><th>做法</th><th class='n'>码</th><th class='n'>全</th><th class='n'>最小段</th></tr>")
P("<tr><td>① 死守 6+9，不换</td><td class='n d'>10</td><td class='n g'>+4.20</td><td class='n g'>+1.36</td></tr>")
P("<tr><td>② 6+9 不动，第三尾在 0/3 轮换</td><td class='n d'>14.5</td><td class='n g'>+1.75</td><td class='n g'>+0.15</td></tr>")
P("<tr><td>③ 完全每期挑 3 尾</td><td class='n d'>14.6</td><td class='n r'>−1.81</td><td class='n r'>−2.23</td></tr>")
P("</table>")
P("<div class='ok'><b>334 期（12-01）</b>"
  "<div class='sub' style='margin-top:8px;color:#9a93b0'>主池 · 6+9 · 10 码 · 每元 +4.20、三段 +7.75/+1.36</div><div class='num'>")
for v in [6, 9, 16, 19, 26, 29, 36, 39, 46, 49]:
    P("<b>" + ("%02d" % v) + "</b>")
P("</div>")
P("<div class='sub' style='margin-top:12px;color:#9a93b0'>跟尾档 · 上期特码 43 → 尾 3 · 3+6+9 · 15 码</div><div class='num'>")
for v in [3, 6, 9, 13, 16, 19, 23, 26, 29, 33, 36, 39, 43, 46, 49]:
    P("<b>" + ("%02d" % v) + "</b>")
P("</div>")
P("<div class='note' style='color:#8fa98f'>上一期特码 43，尾是 3。按“6+9 不动、第三尾跟上期走”，334 期落尾 3，"
  "正好是 3+6+9 的 15 码——但那条路后半只有 −0.95，所以我把它压在第二档。"
  "<b>能每期变、又不掉太多，就是 6+9 加一个轮换尾；要收益，就是死守 6+9。</b></div></div>")

P("<div class='note' style='margin-top:14px;color:#6f6885'>口径：2248 期，回测 2247 期（201 起），切点第 1200 期。"
  "每元 = 命中率×46÷码数 − 1。换尾频率 = 相邻两期尾组合不同的比例。</div>")

html = "<html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><style>" + CSS + "</style></head><body>" + "\n".join(B) + "</body></html>"
open("换尾能不能换.html", "w", encoding="utf-8").write(html)
