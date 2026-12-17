# -*- coding: utf-8 -*-
import json

rows = json.load(open("univ.json"))
rows.sort(key=lambda r: -r["adj"])

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{background:#0b0a10;color:#e8e4f0;font-family:-apple-system,"PingFang SC",sans-serif;font-size:14px;line-height:1.62;padding:14px 12px 34px}
.hd{font-size:22px;font-weight:800;letter-spacing:-.3px}
.sub{color:#8b849e;font-size:12.5px;margin-top:5px;line-height:1.55}
.card{background:#15131e;border-radius:14px;padding:14px 13px;margin-top:13px;border:1px solid #221f2e}
h2{font-size:15.5px;font-weight:700;margin-bottom:11px}
h3{font-size:13px;font-weight:600;color:#b9b1cc;margin:12px 0 6px}
.note{color:#9a93b0;font-size:12px;margin-top:9px;line-height:1.62}
.lead{background:#1a1726;border:1px solid #2c2740;border-radius:13px;padding:13px;margin-top:13px;font-size:13.5px}
.kpi{display:flex;gap:8px;margin-top:12px}
.kp{flex:1;background:#15131e;border:1px solid #262233;border-radius:12px;padding:11px 4px;text-align:center}
.kp b{display:block;font-size:19px;font-weight:800}
.kp span{display:block;font-size:10px;color:#8b849e;margin-top:3px}
table{width:100%;border-collapse:collapse;font-size:12.3px}
th{font-size:11px;color:#6f6885;font-weight:500;text-align:left;padding:5px 2px;border-bottom:1px solid #2a2538}
td{padding:6px 2px;border-bottom:1px solid #1e1b28;vertical-align:middle}
td.n{text-align:right;font-variant-numeric:tabular-nums}
td.c{text-align:center;font-variant-numeric:tabular-nums}
.g{color:#58d68d}.r{color:#ff6b7a}.y{color:#e0b341}.d{color:#6f6885}.b{color:#8b7ef0}
.tag{display:inline-block;font-size:9.5px;padding:1px 5px;border-radius:4px;margin-left:3px;vertical-align:1px}
.tp{background:#2a2413;color:#e0b341}
.tr{background:#1c1a33;color:#8b7ef0}
.bar{height:7px;border-radius:3px;background:#23202f;position:relative;overflow:hidden}
.bar i{position:absolute;left:0;top:0;bottom:0;border-radius:3px}
.num{display:flex;flex-wrap:wrap;gap:5px;margin-top:6px}
.num b{background:#232032;border:1px solid #332c4a;border-radius:7px;padding:3px 7px;font-size:12.5px;font-variant-numeric:tabular-nums}
.ok{background:#152218;border:1px solid #2a4433;border-radius:12px;padding:12px;margin-top:12px;font-size:13px}
.warn{background:#241a1d;border:1px solid #3a2430;border-radius:12px;padding:12px;margin-top:12px;font-size:13px}
.kv{display:flex;justify-content:space-between;padding:5px 0;border-bottom:1px solid #1e1b28;font-size:12.5px}
.kv span:first-child{color:#b9b1cc}
"""

B = []
A = B.append

A("<div class='hd'>27 个方法，全反过来跑一遍</div>")
A("<div class='sub'>八个族 · 正反配对 · 同一口径 2247 期 · 全 13 码</div>")
A("<div class='lead'>结论先说：<b>27 个策略里只有 2 个每元过 0，而其中唯一那个“反向”经查是假的。</b><br>"
  "反选、反池、反方向，三条路全部阵亡。但反推没白做——它逼出了一个此前没查过的维度：<b>号码的位置段</b>。</div>")

A("<div class='kpi'>")
A("<div class='kp'><b class='d'>27</b><span>策略总数</span></div>")
A("<div class='kp'><b class='y'>2</b><span>每元过 0</span></div>")
A("<div class='kp'><b class='r'>1</b><span>经查是假的</span></div>")
A("</div>")

# 总表
A("<div class='card'><h2>一、全部 27 个，按每元排序</h2>")
A("<table><tr><th>策略</th><th class='c'>码</th><th class='n'>命中</th><th class='n'>每元</th><th class='c'>连错</th></tr>")
for r in rows:
    isrev = "（反）" in r["name"]
    cl = "g" if r["adj"] > 0 else ("r" if r["adj"] < -2 else "d")
    tg = "<span class='tag tr'>反</span>" if isrev else "<span class='tag tp'>正</span>"
    A(f"<tr><td>{r['name']}{tg}</td><td class='c d'>{r['avg']:.0f}</td>"
      f"<td class='n'>{r['rate']:.2f}%</td><td class='n {cl}'>{r['adj']:+.2f}%</td>"
      f"<td class='c d'>{r['longest']}</td></tr>")
A("</table>")
A("<div class='note'>红色是每元低于 −2%，灰色在 −2% 到 0 之间，绿色表示过线。全表只有两行绿：<b>D2（反）28.88%</b> 和 <b>T3（正）28.30%</b>。<br>"
  "13 码的平衡线是 13÷46 = 28.26%，所以这两行都是“刚过线”，不是“明显赚”。</div></div>")

# 三条机制
A("<div class='card'><h2>二、为什么反向普遍不行：三种反，三种死法</h2>")
A("<h3>1. 反选：把“取最热”改成“取最冷”</h3>")
A("<table><tr><td>尾 cum 热 3 尾</td><td class='n y'>27.86%</td><td class='n r'>冷 26.12%</td></tr>")
A("<tr><td>号 cum 最热 13</td><td class='n y'>26.88%</td><td class='n r'>最冷 26.03%</td></tr>")
A("<tr><td>号 w60 最热 13</td><td class='n y'>25.41%</td><td class='n r'>最冷 26.08%</td></tr>")
A("<tr><td>生肖 冷 3 肖</td><td class='n y'>25.59%</td><td class='n r'>热 3 肖 25.95%</td></tr></table>")
A("<div class='note'>四个族里三个是“热>冷”，一个是“冷>热”，方向都不一致，而且全在 25–28 之间打转。"
  "这正是无记忆序列的样子：<b>冷号不会因为冷就该出</b>，它只是过去少出了一个随机结果。</div>")

A("<h3>2. 反池：直接押补集，数学上就必亏</h3>")
A("<div class='note' style='margin-top:0'>补集有一个恒等式：<b>反池每元 = 21.74% − 原池命中率</b>（21.74% = 46/49 − 原池码数占比）。<br>"
  "原池 29.19% 时，反池必然 −7.45%。实测 −6.47%，差的那一点是因为 30 码已经贴着边界。"
  "这条不需要回测，算一遍就知道走不通。</div>")

A("<h3>3. 反方向：把“跟”改成“躲”</h3>")
A("<table><tr><td>跟上期尾</td><td class='n'>26.66%</td><td class='n'>躲上期尾</td><td class='n'>25.77%</td></tr>")
A("<tr><td>上期同波色</td><td class='n'>27.24%</td><td class='n'>异波色</td><td class='n'>25.72%</td></tr>")
A("<tr><td>上期同路</td><td class='n'>26.61%</td><td class='n'>异路</td><td class='n'>27.55%</td></tr>")
A("<tr><td>距上期近</td><td class='n'>25.06%</td><td class='n'>距上期远</td><td class='n g'>28.88%</td></tr></table>")
A("<div class='note'>前两个是“跟>躲”，第三个反过来，第四个差距最大。四个里三个自相矛盾，"
  "说明这些维度跟下期基本无关。唯一例外是第四行，我单独查了它。</div></div>")

# D2 是假的
A("<div class='card'><h2>三、唯一过线的 D2，是假的</h2>")
A("<div class='note' style='margin-top:0'>D2 说“押离上期特码 15 个号以外的 13 个”。如果“远离上期”是真信号，那把锚点换掉，成绩就该塌。<br>于是我把锚点换成了别的：</div>")
A("<table><tr><th>锚点</th><th class='n'>命中</th><th class='n'>和 D2 差</th></tr>")
A("<tr><td><b>上期特码</b>（原版）</td><td class='n g'>28.75%</td><td class='n d'>—</td></tr>")
A("<tr><td>固定 25</td><td class='n g'>28.66%</td><td class='n d'>−0.09</td></tr>")
A("<tr><td>上期第一个平码</td><td class='n y'>27.99%</td><td class='n d'>−0.76</td></tr>")
A("<tr><td>上上期特码</td><td class='n d'>26.52%</td><td class='n d'>−2.23</td></tr>")
A("<tr><td>随机号</td><td class='n r'>26.21%</td><td class='n d'>−2.54</td></tr>")
A("<tr><td>全 49 取最热 13（不用锚点）</td><td class='n d'>26.88%</td><td class='n d'>−1.87</td></tr></table>")
A("<div class='warn'><b>锚点用“上期特码”和用“固定 25”，差了 0.09 个点。</b><br>"
  "上期特码携带的信息量 = 0.09 点，等于没有。D2 跟“远离”毫无关系。</div>")
A("<div class='note'>那它的 28.9% 从哪来？看它实际押了哪些号——把 2247 期每一期的 13 码池摊开统计：</div>")
A("<table><tr><th>号段</th><th class='n'>D2 押注占比</th><th class='n'>号码占位</th></tr>")
A("<tr><td>1-10</td><td class='n y'>35.95%</td><td class='n d'>20.41%</td></tr>")
A("<tr><td>11-20</td><td class='n'>10.44%</td><td class='n d'>20.41%</td></tr>")
A("<tr><td>21-30</td><td class='n'>12.09%</td><td class='n d'>20.41%</td></tr>")
A("<tr><td>31-40</td><td class='n'>17.90%</td><td class='n d'>20.41%</td></tr>")
A("<tr><td>41-49</td><td class='n y'>23.61%</td><td class='n d'>18.37%</td></tr>")
A("</table>")
A("<div class='note'>它把 <b>59.6% 的注码压在号码的两端</b>（两端只占 38.8% 的号）。D2 本质是“重仓两端 + 取热”，"
  "那个“远离上期”只是让它看起来像动态策略。验证：把“取热”去掉、纯随机在远区抽 13 个，还有 28.62%——比原版只低 0.13。</div></div>")

# 真偏差
A("<div class='card'><h2>四、它揭开的真东西：号码位置</h2>")
A("<div class='note' style='margin-top:0'>既然问题是“押两端”，那就直接把八个属性全部扫一遍，看哪个维度真有偏差。</div>")
A("<table><tr><th>属性</th><th>最大偏离组</th><th class='n'>占位</th><th class='n'>实际</th><th class='n'>偏差</th></tr>")
attrs = [
    ("尾 012 路", "0369", 38.8, 41.18, 2.40),
    ("号段 1-10", "1-10", 20.4, 22.67, 2.26),
    ("大小", "小 1-24", 49.0, 50.57, 1.59),
    ("号段 41-49", "41-49", 18.4, 18.91, 0.55),
    ("单双", "单", 51.0, 51.59, 0.57),
    ("波色", "绿", 32.7, 33.05, 0.39),
    ("号 012 路", "1 路", 34.7, 34.93, 0.23),
]
for nm, grp, occ, act, dev in attrs:
    cl = "g" if dev > 2 else ("y" if dev > 1 else "d")
    A(f"<tr><td>{nm}</td><td class='d'>{grp}</td><td class='n d'>{occ:.1f}%</td><td class='n'>{act:.2f}%</td><td class='n {cl}'>{dev:+.2f}</td></tr>")
A("</table>")
A("<div class='note'>八个属性里，只有<b>尾 0369（+2.40）</b>和<b>号段 1-10（+2.26）</b>这两个是真偏差。"
  "波色、单双、号码 012 路全部在 ±0.6 以内——那些维度上，任何方向的正推反推都是噪声。</div>")
A("<div class='note'>两端合并（1-10 + 41-49）：19 码占 38.8%，实际出 <b>41.58%</b>，偏差 +2.81。"
  "19 码全押、命中 41.58%、每元 +0.28%。</div></div>")

# 衰减
A("<div class='card'><h2>五、但分段这个偏差，正在消失</h2>")
A("<table><tr><th>年</th><th class='n'>两端 19 码</th><th class='n'>每元</th></tr>")
for y, v in [("2020", 37.02), ("2021", 42.19), ("2022", 44.38), ("2023", 43.01),
             ("2024", 42.08), ("2025", 41.10), ("2026", 40.24)]:
    adv = v - 19 / 46 * 100
    A(f"<tr><td>{y}</td><td class='n'>{v:.2f}%</td><td class='n {'g' if adv>0 else 'r'}'>{adv:+.2f}%</td></tr>")
A("</table>")
A("<div class='warn'><b>五年掉了 4.14 个点，一路没回头。</b>2026 年 40.24%，每元 −1.06%，已经翻成负的。<br>"
  "1-10 段更直接：2023 年 26.03%，2024 年 20.77%，2025 年 20.82%——红利在 2023 年底就走了。</div>")
A("<div class='note'>回头看 0369 的逐年：41.18 / 37.81 / 40.82 / 44.11 / 41.26 / 39.73 / 43.54，七年没有趋势，一直在 41 上下摆。<br>"
  "<b>一个偏差能不可信，看它会不会衰减。尾 0369 不衰减，号码位置段在衰减。</b>这就是两者的区别，也是我不会拿“两端 19 码 41.58%”来推下期的原因。</div></div>")

# 减法反向
A("<div class='card'><h2>六、真正有效的“反向”是减法，不是反押</h2>")
A("<div class='note' style='margin-top:0'>反推里唯一有行动价值的一条，不是“押反面”，而是“<b>把最差的那一路删掉</b>”。<br>"
  "0369 四个尾：尾 9 出 280、尾 6 出 272、尾 3 出 250，尾 0 只出 206（全 10 个尾里最低），它却占了 4 个号。</div>")
A("<table><tr><td>0369 选热 13 码</td><td class='n y'>29.19%</td><td class='n g'>+0.93%</td></tr>")
A("<tr><td><b>踢掉尾 0，只押 3 6 9 的 15 码</b></td><td class='n g'>32.75%</td><td class='n g'>+0.15%</td></tr>")
A("<tr><td>0369 全押 19 码</td><td class='n g'>41.26%</td><td class='n r'>−0.05%</td></tr>")
A("<tr><td>反押 147+258 全 30 码</td><td class='n y'>58.74%</td><td class='n r'>−6.47%</td></tr></table>")
A("<div class='ok'><b>反押是加法，删掉是减法。</b><br>同样面对“尾 0 最差”这个事实：反押它 → 亏 6.47%；把它从池子里删掉 → 命中 32.75% 还剩正收益。"
  "下一步该往这个方向走：<b>不是找一个反向信号，是找哪一块在拖你后腿。</b></div></div>")

# 下期
A("<div class='ok'><b>334 期（12-01）</b><div class='sub' style='margin-top:8px;color:#9a93b0'>主池 · 尾 369 全押 · 15 码 · 32.75%</div><div class='num'>")
for n in [3, 6, 9, 13, 16, 19, 23, 26, 29, 33, 36, 39, 43, 46, 49]:
    A(f"<b>{n:02d}</b>")
A("</div><div class='sub' style='margin-top:10px;color:#9a93b0'>收益档 · 0369 选热 · 13 码 · 29.19% · 每元 +0.93%</div><div class='num'>")
for n in [3, 6, 9, 10, 16, 19, 20, 23, 26, 30, 39, 46, 49]:
    A(f"<b>{n:02d}</b>")
A("</div><div class='note' style='color:#8b849e'>两端 19 码这轮不出号，理由在第五节。</div></div>")

A("<div class='note' style='margin-top:14px;color:#6f6885'>口径：walk-forward，第 201–2447 期共 2247 期，平衡线 = 码数 ÷ 46。所有策略在每期只用该期之前的数据。对照实验用 seed 固定随机。</div>")

html = "<html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><style>" + CSS + "</style></head><body>" + "\n".join(B) + "</body></html>"
open("全方法反向.html", "w", encoding="utf-8").write(html)
print("ok", len(html))
