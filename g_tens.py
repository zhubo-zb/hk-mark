# -*- coding: utf-8 -*-
import json

ts = json.load(open("tailscan.json"))
tv = json.load(open("tailverify.json"))
T = ts["tails"]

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
.bar{display:flex;align-items:center;gap:6px;margin:3.5px 0;font-size:11.5px}
.bar .lb{width:44px;color:#a79ec0;font-variant-numeric:tabular-nums}
.bar .tr{flex:1;height:15px;background:#1c1928;border-radius:3px;position:relative;overflow:hidden}
.bar .fl{position:absolute;top:0;bottom:0;border-radius:3px}
.bar .vl{width:46px;text-align:right;font-variant-numeric:tabular-nums}
.cell{display:flex;gap:3px;margin:2px 0}
.cell i{flex:1;height:22px;border-radius:3px;display:flex;align-items:center;justify-content:center;font-size:9px;font-style:normal;font-variant-numeric:tabular-nums}
.lg{display:flex;gap:12px;font-size:10.5px;color:#8b849e;margin-top:8px}
.lg s{text-decoration:none;display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:3px;vertical-align:-1px}
"""

B = []
A = B.append
A("<div class='hd'>十尾一起算：谁是那一块</div>")
A("<div class='sub'>十个尾全进表 · 120 组三尾穷举 · 210 组四尾穷举 · 八段回测</div>")
A("<div class='lead'>不守 369 了，把 10 个尾全部摊开一起排。<br>结果很清楚：<b>把尾 0 加进来，比 369 还好，码数还少一个。</b>120 组三尾组合里，069 甩开第二名 1.58 个点。</div>")

A("<div class='kpi'>")
A("<div class='kp'><b class='g'>069</b><span>三尾最优</span></div>")
A("<div class='kp'><b class='y'>14</b><span>码（比 369 少 1 个）</span></div>")
A("<div class='kp'><b class='g'>+1.96</b><span>三段最低一段 %</span></div>")
A("</div>")

# 一 十尾体检
A("<div class='card'><h2>一、十个尾，一尾一尾过一遍</h2>")
A("<table><tr><th>尾</th><th class='n'>码</th><th class='n'>命中%</th><th class='n'>前半</th><th class='n'>后半</th><th class='n'>全</th><th class='n'>z</th></tr>")
for tl in range(10):
    v = T[str(tl)]
    def cl(x): return "g" if x > 0 else "r"
    A("<tr><td>尾 %d</td><td class='n d'>%d</td><td class='n d'>%.2f</td><td class='n %s'>%+.2f</td><td class='n %s'>%+.2f</td><td class='n %s'>%+.2f</td><td class='n d' style='padding-left:8px'>%+.2f</td></tr>"
      % (tl, v["size"], v["rate"], cl(v["a"]), v["a"], cl(v["b"]), v["b"], cl(v["all"]), v["all"], v["z"]))
A("</table>")
A("<div class='note'>只有<b>尾 6</b> 是单个尾里三段全正的（+1.95 / +0.38 / +3.21）。"
  "尾 9 全样本最高（+6.45）但后半翻负；尾 2 和尾 7 最惨，两段都在 −10 以下。</div></div>")

# 二 尾 0 的秘密
A("<div class='card'><h2>二、尾 0 只有 4 码——这是结构，不是运气</h2>")
A("<div class='note' style='margin-top:0'>49 码除不尽 10。尾 0 是 10、20、30、40，<b>没有 0 号也没有 50 号</b>，所以它天生只有 4 个码，"
  "其余九个尾都是 5 个。同样押 1 块钱覆盖一个尾，尾 0 只要拆 4 份。</div>")
A("<table><tr><th>尾</th><th class='n'>命中%</th><th class='n'>每码效率%</th></tr>")
for tl in range(10):
    v = T[str(tl)]
    eff = v["rate"] / v["size"]
    A("<tr><td>尾 %d</td><td class='n d'>%.2f</td><td class='n %s'>%.3f</td></tr>"
      % (tl, v["rate"], "y" if eff > 2.15 else "d", eff))
A("</table>")
A("<div class='note'>每码效率 = 命中率 ÷ 码数，超过 <b>2.174</b> 才正收益（46 分之一）。"
  "尾 0 命中率只有 8.50%，看着很差，但摊到 4 个码上，每码 2.125 —— <b>比尾 3 的 2.020 高 0.105</b>。<br>"
  "这就是它挤进 069 的原因：不是尾 0 多能中，是它<b>便宜</b>。</div></div>")

# 三 120 组扫描
A("<div class='card'><h2>三、120 组三尾，全扫一遍</h2>")
A("<div class='note' style='margin:0 0 6px'>每组算三段（前半 / 后半 / 全），取最差那段当分数。分数线 0，过线才算稳。</div>")
top = ts["c3"][:10]
mx = max(abs(x["min3"]) for x in top)
for x in top:
    v = x["min3"]
    w = abs(v) / mx * 100
    col = "#58d68d" if v > 0 else "#ff6b7a"
    left = 50 if v > 0 else 50 - w / 2
    A("<div class='bar'><span class='lb'>%s</span><div class='tr'><i class='fl' style='left:%.1f%%;width:%.1f%%;background:%s'></i></div>"
      "<span class='vl %s'>%+.2f</span></div>"
      % (x["combo"], left, w / 2, col, "g" if v > 0 else "r", v))
A("<div class='lg'><span><s style='background:#58d68d'></s>三段最低为正</span><span><s style='background:#ff6b7a'></s>有段落为负</span></div>")
A("<div class='note'><b>120 组里只有 3 组三段全正</b>：069（+1.96）、369（+0.38）、019（+0.31）。<br>"
  "069 领先第二名 <b>1.58 个点</b>，不是“一群差不多里随便挑一个”，而是单独站出去的一个。"
  "但这也意味着——它是这 120 组里<b>被挑出来的最好那个</b>，天生带挑选偏差。</div></div>")

# 四 零分布
nd = tv["null14"]
A("<div class='card'><h2>四、14 个码随便挑，能挑出 069 这样的吗</h2>")
A("<div class='note' style='margin-top:0'>从 49 码里随机抽 14 个，重复 3000 次，每次也算三段取最差。</div>")
A("<table><tr><td>随机 14 码池，三段最低的平均</td><td class='n d'>%.2f</td></tr>" % nd["mean"])
A("<tr><td>标准差</td><td class='n d'>%.2f</td></tr>" % nd["sd"])
A("<tr><td>随机里 95%% 分位</td><td class='n d'>%.2f</td></tr>" % nd["q95"])
A("<tr><td>随机里 99%% 分位</td><td class='n d'>%.2f</td></tr>" % nd["q99"])
A("<tr><td>三段全正的随机概率</td><td class='n r'>%.2f%%</td></tr>" % (tv["null14_pos3"] * 100))
A("<tr><td>069 实测</td><td class='n g'>+%.2f</td></tr></table>" % nd["obs"])
A("<div class='note'>单看这一条，p = %.4f，很显著。但 069 是从 <b>120 组</b>里挑出来的，"
  "把挑选次数算进去，校正后大约 <b>0.20</b> —— <b>刚过不了 0.05 的线</b>。<br>"
  "所以它的地位是：<b>比“随便一组”强得多，但还没强到能当定论。</b></div></div>" % nd["p"])

# 五 八段
A("<div class='card'><h2>五、切成八段再看，别只看三段</h2>")
A("<div class='note' style='margin:0 0 8px'>2247 期八等分，每段约 280 期。绿正红负。</div>")
for nm, lab in (("069", "069 · 14码"), ("369", "369 · 15码"), ("0169", "0169 · 19码")):
    segs = [x["per"] for x in tv["eights"][nm]]
    A("<div style='margin:9px 0 4px;font-size:12px;color:#b9b1cc'>%s</div>" % lab)
    A("<div class='cell'>")
    for s in segs:
        col = "#1e3a29" if s > 0 else "#3a1e24"
        tc = "#58d68d" if s > 0 else "#ff6b7a"
        A("<i style='background:%s;color:%s'>%s</i>" % (col, tc, ("0" if abs(s) < 0.5 else "%+.0f" % s)))
    A("</div>")
A("<div class='note'>069：六正两负，两负是 −8.47 和 −14.64。<br>"
  "369：七正一负，但那一个负是 <b>−20.33</b>。<br>"
  "0169：六正两负，最差 −9.53。<br>"
  "<b>三者都做不到段段正。069 的优势是真的，但没有“稳到最后”这回事。</b></div></div>")

# 六 逐年
A("<div class='card'><h2>六、逐年：这几块哪年灵哪年哑</h2>")
A("<table><tr><th>年</th><th class='n'>069</th><th class='n'>369</th><th class='n'>0169</th></tr>")
for y in sorted(tv["yearly"]["069"]):
    a = tv["yearly"]["069"][y]["per"]
    b = tv["yearly"]["369"][y]["per"]
    c = tv["yearly"]["0169"][y]["per"]
    A("<tr><td>%s</td><td class='n %s'>%+.1f</td><td class='n %s'>%+.1f</td><td class='n %s'>%+.1f</td></tr>"
      % (y, "g" if a > 0 else "r", a, "g" if b > 0 else "r", b, "g" if c > 0 else "r", c))
A("</table>")
A("<div class='note'>069 四正三负，369 三正四负，0169 四正三负。2025 年三块全哑（−8.18 / −8.42 / −13.77），"
  "2026 年又全活。<b>这是年份效应，不是方法效应。</b></div></div>")

# 七 落点
A("<div class='card'><h2>七、334 期按 069 打</h2>")
A("<div class='note' style='margin-top:0'>尾 0 + 尾 6 + 尾 9，<b>14 码</b>。全样本 31.15%，每元 +2.36；前半 +1.96、后半 +2.68。</div>")
A("<div class='num'>")
for v in [6, 9, 10, 16, 19, 20, 26, 29, 30, 36, 39, 40, 46, 49]:
    A("<b>%02d</b>" % v)
A("</div>")
A("<div class='ok'><b>为什么砍尾 3</b>：尾 3 是 5 个码，尾 0 只有 4 个，差就差在这一个码上。"
  "尾 3 三个时段全亏（−14.35 / −1.22 / −7.06），换掉它，整池后半段从 +0.50 拉到 +2.68。<br>"
  "<b>为什么不再加尾 1</b>：019（尾 0/1/9）也是 14 码，但后半只有 +0.31，尾 1 后半是 −3.43，拖了后腿。</div>")
A("<div class='warn'><b>一句实话</b>：069 比 369 好，但两者都在“每元两三个点”这个量级上，"
  "八段里都吃过 −8 到 −20 的单段。它值得换，不值得当成稳赚。</div></div>")

A("<div class='note' style='margin-top:14px;color:#6f6885'>口径：2248 期，回测 2247 期（201 起）；切点第 1200 期，八段等距。"
  "每元 = 命中率×46÷码数 − 1。</div>")

html = "<html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><style>" + CSS + "</style></head><body>" + "\n".join(B) + "</body></html>"
open("十尾一起算.html", "w", encoding="utf-8").write(html)
