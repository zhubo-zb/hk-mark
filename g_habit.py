# -*- coding: utf-8 -*-
import json
import numpy as np

h = json.load(open("habit.json"))
h2 = json.load(open("habit2.json"))
A_ = h["acf"]
BAND = A_["特码数值"]["band"]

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
th{font-size:10.5px;color:#6f6885;font-weight:500;text-align:left;padding:5px 2px;border-bottom:1px solid #2a2538}
td{padding:5.5px 2px;border-bottom:1px solid #1e1b28}
td.n{text-align:right;font-variant-numeric:tabular-nums}
td.c{text-align:center}
.g{color:#58d68d}.r{color:#ff6b7a}.y{color:#e0b341}.d{color:#6f6885}
.acf{position:relative;height:120px;margin:18px 2px 6px;display:flex;align-items:center;gap:2px}
.acf .zero{position:absolute;left:0;right:0;top:50%;border-top:1px solid #3a3550}
.acf .bnd{position:absolute;left:0;right:0;border-top:1px dashed #e0b341;opacity:.5}
.acf .st{flex:1;height:100%;position:relative}
.acf .st i{position:absolute;left:0;right:0;background:#8b7ef0;border-radius:1px}
.acf .st.neg i{background:#5a7dd5}
.ax{display:flex;gap:2px;margin:0 2px}
.ax span{flex:1;text-align:center;font-size:8px;color:#5c5670}
.num{display:flex;flex-wrap:wrap;gap:5px;margin-top:6px}
.num b{background:#232032;border:1px solid #332c4a;border-radius:7px;padding:3px 7px;font-size:12.5px}
.ok{background:#152218;border:1px solid #2a4433;border-radius:12px;padding:12px;margin-top:12px;font-size:13px}
.warn{background:#241a1d;border:1px solid #3a2430;border-radius:12px;padding:12px;margin-top:12px;font-size:13px}
.big{display:flex;gap:10px;margin-top:10px}
.big div{flex:1;background:#1a1726;border-radius:11px;padding:11px;text-align:center}
.big b{display:block;font-size:20px;font-weight:800}
.big span{font-size:10px;color:#8b849e;display:block;margin-top:2px}
"""
B = []
A = B.append
A("<div class='hd'>惯性和因果，八类结构全测</div>")
A("<div class='sub'>自相关 · 周期谱 · 高阶马尔可夫 · 游程 · 间隔 · 长记忆 · 漂移 · 开奖间隔</div>")
A("<div class='lead'>你说得对，预测型方法的前提是记忆。那就把“记忆”这回事查到底——<b>八类检验，没有一类成立</b>。<br>"
  "最要紧的是这一条：Hurst 指数算出 0.5419，看着像有长记忆，可把同样的数据随机打乱，平均能到 <b>0.5464</b>。观测值比随机还低。</div>")

A("<div class='kpi'>")
A("<div class='kp'><b class='d'>8</b><span>类检验</span></div>")
A("<div class='kp'><b class='r'>0</b><span>成立</span></div>")
A("<div class='kp'><b class='y'>0.55</b><span>Ljung-Box p（数值）</span></div>")
A("</div>")

# 一 ACF
A("<div class='card'><h2>一、自相关：30 个滞后，全在带子里</h2>")
A("<div class='note' style='margin:0'>横轴是滞后期数 1–30，纵轴是相关系数。虚线是 95% 随机置信带 ±0.0396。</div>")
rv = A_["特码数值"]["r"]
CX, HALF, W, GAP = 360, 56, 8, 3.6
MID = 68
cy = lambda v: MID - v / 0.05 * HALF
svg = [f"<svg width='100%' viewBox='0 0 {CX} 136' style='margin-top:6px'>"]
svg.append(f"<line x1='0' y1='{MID}' x2='{CX}' y2='{MID}' stroke='#3a3550' stroke-width='1'/>")
for b in (BAND, -BAND):
    y = cy(b)
    svg.append(f"<line x1='0' y1='{y:.1f}' x2='{CX}' y2='{y:.1f}' stroke='#e0b341' stroke-width='1' stroke-dasharray='3 3' opacity='.55'/>")
for i, r in enumerate(rv):
    x = i * (W + GAP) + 2
    y0, y1 = cy(0), cy(r)
    top = min(y0, y1)
    hgt = abs(y1 - y0)
    col = "#8b7ef0" if r >= 0 else "#5a7dd5"
    svg.append(f"<rect x='{x:.1f}' y='{top:.1f}' width='{W}' height='{hgt:.1f}' fill='{col}' rx='1'/>")
for i in range(0, 30, 5):
    svg.append(f"<text x='{i*(W+GAP)+2+W/2:.1f}' y='132' fill='#5c5670' font-size='8' text-anchor='middle'>{i+1}</text>")
svg.append("<text x='360' y='132' fill='#5c5670' font-size='8' text-anchor='end'>30</text>")
svg.append("</svg>")
A("".join(svg))
A("<table style='margin-top:14px'><tr><td>最大 |r|（滞后 1–30）</td><td class='n d'>0.0433</td></tr>")
A("<tr><td>随机置信带</td><td class='n d'>±0.0396</td></tr>")
A("<tr><td>Ljung-Box Q（h=20）</td><td class='n y'>18.57</td></tr>")
A("<tr><td>p 值</td><td class='n g'>0.550</td></tr></table>")
A("<div class='note'>滞后 17 那个 0.0433 越了线一点点，但 30 个滞后里出现一两个越线是必然的——"
  "整体 Ljung-Box 的 p 是 0.550，判它白噪声。<b>上一期的特码越高，下一期并不会因此更高或更低。</b></div></div>")

# 二 Ljung-Box
A("<div class='card'><h2>二、四条序列一起望闻问切</h2>")
A("<table><tr><th>序列</th><th class='n'>Q</th><th class='n'>p</th><th style='padding-left:20px'>判定</th></tr>")
for nm, key in [("特码数值", "特码数值"), ("特码尾", "特码尾"), ("大小 0/1", "大小(0/1)"), ("单双 0/1", "单双(0/1)")]:
    v = A_[key]
    A(f"<tr><td>{nm}</td><td class='n d'>{v['lb_q']:.2f}</td><td class='n {'r' if v['lb_p']<0.05 else 'd'}'>"
      f"{v['lb_p']:.3f}</td><td class='d' style='padding-left:20px;white-space:nowrap'>{'有记忆' if v['lb_p']<0.05 else '白噪声'}</td></tr>")
A("</table>")
A(f"<div class='note'>另外单测了尾序列的 Ljung-Box：Q = {h2['lb_tail'][0]:.2f}，p = {h2['lb_tail'][1]:.3f}；"
  f"段位序列 Q = {h2['lb_seg'][0]:.2f}，p = {h2['lb_seg'][1]:.3f}。<br>"
  "四条全过 0.05。数值那条 0.550 甚至离显著很远——<b>这个序列比一般随机序列还更不像有记忆。</b></div></div>")

# 三 Hurst
A("<div class='card'><h2>三、Hurst：0.5419，但随机打乱能到 0.5464</h2>")
A("<div class='big'><div><b class='y'>0.5419</b><span>实测</span></div>"
  f"<div><b class='d'>{h2['hurst_null']['null_mean']:.4f}</b><span>随机打乱 200 次的平均</span></div></div>")
A("<table style='margin-top:10px'><tr><td>随机零分布标准差</td><td class='n d'>{:.4f}</td></tr>".format(h2["hurst_null"]["null_sd"]))
A(f"<tr><td>置换检验 p</td><td class='n g'>{h2['hurst_null']['p']:.3f}</td></tr>")
A(f"<tr><td>95% 分位</td><td class='n d'>{h2['hurst_null']['q95']:.4f}</td></tr></table>")
A("<div class='warn'><b>这条最容易被误读。</b>Hurst 大于 0.5 常被说成“有长记忆、趋势会延续”。"
  "但 R/S 估计在有限样本下天然偏高——把 2248 期数据随机打乱 200 次，平均就能算出 0.5464。<br>"
  "实测 0.5419 <b>低于</b>随机平均，置换检验 p = 0.612。<b>它不但不证明记忆，反而略偏“反持续”。</b></div></div>")

# 四 FFT
A("<div class='card'><h2>四、周期：最大谱峰，随机也有这么高</h2>")
pk = h["fft"]["peaks"][0]
A("<table style='table-layout:fixed'><colgroup><col style='width:26%'><col style='width:40%'><col style='width:34%'></colgroup><tr><th>排名</th><th class='n'>周期（期）</th><th class='n'>占总功率</th></tr>")
for i, p in enumerate(h["fft"]["peaks"][:5], 1):
    A(f"<tr><td>第 {i}</td><td class='n d'>{p['period']:.2f}</td><td class='n d'>{p['frac']:.2f}%</td></tr>")
A("</table>")
A(f"<div class='note'>最大的那个峰在 3.6 期，只占总功率 0.61%。看起来像“三年一小周期”？不，3.6 是<b>期</b>，不是年。</div>")
A("<div class='big'><div><b class='y'>{:.2f}</b><span>实测最大峰 / 平均功率</span></div>".format(h2["fft_null"]["obs"]))
A("<div><b class='d'>{:.2f}</b><span>随机打乱 200 次的平均</span></div></div>".format(h2["fft_null"]["null_mean"]))
A(f"<div class='note'>置换检验 p = {h2['fft_null']['p']:.3f}。随机数据的最大峰平均 7.82，实测 7.48 —— <b>比随机还平</b>。<br>"
  "2248 个点做 FFT，最大峰/均值本来就该在 7–8 附近，这是极值分布的性质，不是周期。</div></div>")

# 五 二阶马尔可夫
A("<div class='card'><h2>五、二阶马尔可夫：前两期一起看，也一样</h2>")
A("<div class='note' style='margin-top:0'>一阶只看上一期（10×10）。二阶把前两期的尾组合成 100 个状态，再看下期尾（100×10）。</div>")
A(f"<table><tr><td>一阶：Q / df / p</td><td class='n d'>{h['markov']['order1'][0]} / {h['markov']['order1'][1]} / {h['markov']['order1'][2]}</td></tr>")
A(f"<tr><td>二阶：Q / df / p</td><td class='n d'>{h['markov']['order2'][0]} / {h['markov']['order2'][1]} / {h['markov']['order2'][2]}</td></tr>")
A(f"<tr><td>二阶实际用到的状态数</td><td class='n d'>{h['markov']['order2_rows']}</td></tr></table>")
A("<div class='note'>二阶 891 个自由度，Q 只有 869.84，<b>低于自由度本身</b>，p = 0.688。<br>"
  "这个结果的意思是：知道前两期是什么尾，对第三期尾的分布<b>一点收缩作用都没有</b>。</div></div>")

# 六 其他
A("<div class='card'><h2>六、游程、间隔、漂移</h2>")
A("<h3>游程检验：这一串是不是在“扎堆”</h3>")
A("<table>")
A(f"<tr><td>大小切换点</td><td class='n d'>{h['runs']['big']['runs']} 次</td></tr>")
A(f"<tr><td>　随机期望</td><td class='n d'>{h['runs']['big']['expect']} 次 · p = {h['runs']['big']['p']}</td></tr>")
A(f"<tr><td>单双切换点</td><td class='n d'>{h['runs']['odd']['runs']} 次</td></tr>")
A(f"<tr><td>　随机期望</td><td class='n d'>{h['runs']['odd']['expect']} 次 · p = {h['runs']['odd']['p']}</td></tr>")
A("</table>")
A("<div class='note'>如果球会“连着出大、连着出小”，切换点就会比期望少很多。实测 1244 次，期望 1224.8，"
  "多出 19 次——<b>不是扎堆，是略偏交替</b>，但 p = 0.44 也在噪声里。</div>")
A("<h3>同号间隔：是不是比随机更“均匀”</h3>")
A("<table>")
A(f"<tr><td>平均间隔</td><td class='n d'>{h['gaps']['mean_gap']} 期</td></tr>")
A("<tr><td>　理论值</td><td class='n d'>49 期（49 个号等概率）</td></tr>")
A(f"<tr><td>间隔分布卡方</td><td class='n y'>{h['gaps']['chi2']}（df {h['gaps']['df']}）</td></tr>")
A(f"<tr><td>　p 值</td><td class='n g'>{h['gaps']['p']}</td></tr>")
A("</table>")
A("<div class='note'>实测 48.2 期，理论 49。间隔分布跟几何分布对得上（p = 0.114）。"
  "<b>没有“该出了”这回事——一个号冷了 30 期，它下期还是 1/49。</b></div>")
A("<h3>漂移：49 个号逐个查斜率</h3>")
A("<table>")
A("<tr><td>斜率显著的号（|t| &gt; 2）</td><td class='n g'>0 个</td></tr>")
A(f"<tr><td>　随机该有</td><td class='n d'>{h['trend']['expect_sig']} 个</td></tr>")
A("<tr><td>最陡的一个</td><td class='n d'>35 号，t = −1.82</td></tr>")
A("</table>")
A("<div class='note'>六年下来变化最大的 35 号，占比只掉了 1.8 个点，t 值 1.82 也够不到 2。<b>没有哪颗球在越出越多或越出越少。</b><br>"
  "这跟“尾 0369 稳了七年”是同一件事的两面：<b>份额的差是恒定的，不是慢慢长出来的。</b></div></div>")

# 七 结论
A("<div class='card'><h2>七、所以“因果”这条路，物理上就是断的</h2>")
A("<div class='note' style='margin-top:0'>梳理一下所有可能的因果路径，看哪条能通：</div>")
A("<table><tr><th>可能路径</th><th>机制是否成立</th></tr>")
A("<tr><td>上期结果 → 下期（球被记住）</td><td class='r'>无机制，且实测白噪声</td></tr>")
A("<tr><td>期号 → 开奖（序号影响摇奖）</td><td class='r'>无机制，186 组里 0 通过</td></tr>")
A("<tr><td>日期/星期 → 开奖</td><td class='r'>无机制，p = 0.44 / 0.61</td></tr>")
A("<tr><td>球组老化 → 某些号渐多</td><td class='r'>49 个号 0 个有趋势</td></tr>")
A("<tr><td>号球磨损 → 长期份额不均</td><td class='g'>成立，就是 0369 那条</td></tr>")
A("<tr><td>球号排布（位置） → 份额不均</td><td class='y'>曾成立，正在衰减</td></tr></table>")
A("<div class='warn'><b>能通的只有最后两行，而它们都不是“预测”。</b><br>"
  "它们是<b>固定的份额偏差</b>：不需要知道上期、不需要知道期号、不需要知道任何输入，只需要知道“哪 19 个号长期多出 2.4 个点”。<br>"
  "这就是为什么八类时间结构全是白噪声，而 0369 还能用——它们根本不在一层上。前六行问的是“下一步往哪走”，后两行问的是“这个骰子哪几面重”。</div></div>")

A("<div class='ok'><b>334 期（12-01）</b>"
  "<div class='sub' style='margin-top:8px;color:#9a93b0'>尾 3 6 9 全押 · 15 码 · 32.75%</div><div class='num'>")
for n in [3, 6, 9, 13, 16, 19, 23, 26, 29, 33, 36, 39, 43, 46, 49]:
    A(f"<b>{n:02d}</b>")
A("</div></div>")

A("<div class='note' style='margin-top:14px;color:#6f6885'>口径：全 2248 期。Hurst 与 FFT 的零分布用 200 次随机置换，seed 固定。"
  "Ljung-Box 取 h=20。间隔分布卡方按几何分布分 10 组。</div>")

html = "<html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><style>" + CSS + "</style></head><body>" + "\n".join(B) + "</body></html>"
open("惯性与因果.html", "w", encoding="utf-8").write(html)
print("ok", len(html))
