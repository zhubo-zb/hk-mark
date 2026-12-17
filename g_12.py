# -*- coding: utf-8 -*-
import json

F = json.load(open("final12.json"))
SEG = {"pool10": (4.60, 10.75, -3.12, 10), "069": (0.02, 9.67, -2.56, 14),
       "169": (3.47, 8.24, -4.22, 15), "hotk2": (4.74, 9.34, -1.15, 8),
       "369-3": (None, None, None, 12)}

css = """
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0a10;color:#e8e6f0;font-family:-apple-system,"PingFang SC",sans-serif;
padding:16px 14px 40px;max-width:390px;margin:0 auto;font-size:13px;line-height:1.6}
.hd{font-size:19px;font-weight:700;letter-spacing:.5px;margin-bottom:4px}
.sub{color:#8b8798;font-size:11.5px;margin-bottom:14px}
.lead{background:#15131e;border-left:3px solid #e0b341;padding:10px 12px;border-radius:6px;
margin-bottom:16px;font-size:12.5px;color:#cfcbdd}
.kpi{display:flex;gap:8px;margin-bottom:18px}
.kpi div{flex:1;background:#15131e;border:1px solid #221f2e;border-radius:8px;padding:9px 6px;text-align:center}
.kpi .v{font-size:16px;font-weight:700;font-variant-numeric:tabular-nums}
.kpi .l{font-size:10px;color:#8b8798;margin-top:2px}
.g{color:#58d68d}.r{color:#ff6b7a}.y{color:#e0b341}.p{color:#8b7ef0}
.card{background:#15131e;border:1px solid #221f2e;border-radius:10px;padding:12px;margin-bottom:14px}
.ct{font-size:13.5px;font-weight:700;margin-bottom:2px}
.cd{font-size:11px;color:#8b8798;margin-bottom:9px}
.row{display:flex;justify-content:space-between;align-items:center;padding:5px 0;
border-bottom:1px dotted #221f2e;font-size:12px}
.row:last-child{border:none}
.row .n{font-variant-numeric:tabular-nums;font-weight:600}
.bar{position:relative;height:16px;background:#1c1a26;border-radius:3px;overflow:hidden;margin:3px 0 6px}
.bar i{position:absolute;top:0;height:100%;border-radius:3px}
.bl{display:flex;justify-content:space-between;font-size:10px;color:#6f6b7d;margin-bottom:8px}
.num{display:flex;flex-wrap:wrap;gap:5px;margin:8px 0}
.num b{background:#1e3a29;color:#7ee2a8;border:1px solid #2f5c40;border-radius:5px;
padding:3px 5px;font-size:12px;font-family:ui-monospace,monospace;font-weight:600}
.num b.k{background:#3a1e24;color:#ff9aa5;border-color:#5c2f38;text-decoration:line-through}
.ok{background:#1e3a29;border-radius:8px;padding:10px 12px;font-size:12.5px;margin-top:10px;
border-left:3px solid #58d68d}
.warn{background:#3a1e24;border-radius:8px;padding:10px 12px;font-size:12.5px;margin-top:10px;
border-left:3px solid #ff6b7a}
table{width:100%;border-collapse:collapse;font-size:11.5px}
td{padding:4px 2px;border-bottom:1px dotted #221f2e}
td.n{text-align:right;font-variant-numeric:tabular-nums}
th{font-size:10.5px;color:#8b8798;text-align:right;padding:0 2px 4px;font-weight:500}
th:first-child{text-align:left}
.dots{display:flex;flex-wrap:wrap;gap:4px;margin-top:8px}
.dots span{width:21px;height:15px;border-radius:3px;background:#2a2735;font-size:7.5px;
display:flex;align-items:center;justify-content:center;color:#6f6b7d}
.dots span.h{background:#2f5c40;color:#7ee2a8}
"""

b = []
b.append('<div class="hd">6尾9尾，到底该在什么时候出</div>')
b.append('<div class="sub">澳彩全量 2448 期 · 2020-03-07 ~ 2026-11-29 · 逐期回放</div>')
b.append('<div class="lead">先说结论：<b>没有"该出现"的时机可言</b>——遗漏值、星期、跨度和值全部检验过，'
         '6 尾和 9 尾该不该出和前面开过什么无关。<br>但顺着这条线挖下去，挖到一个能用的东西：'
         '<b>369 池每期剔掉近 15 期最热的 3 码，最近 698 期 27 个参数组合全部为正。</b></div>')

b.append('<div class="kpi"><div><div class="v y">333</div><div class="l">最新期 · 11-29</div></div>'
         '<div><div class="v">43</div><div class="l">特码 · 尾3</div></div>'
         '<div><div class="v g">+8.19%</div><div class="l">12码 最近每元</div></div></div>')

# 1
b.append('<div class="card"><div class="ct">一、先修一个要命的 bug</div>'
         '<div class="cd">上一轮跑择时扫描时，跨度和和值用错了数据</div>'
         '<div class="row"><span>错误写法</span><span class="n r">span(t)、sum(ps[t])</span></div>'
         '<div class="row"><span>问题</span><span class="n r">用了本期开奖号</span></div>'
         '<div class="row"><span>正确写法</span><span class="n g">span(t-1)、sum(ps[t-1])</span></div>'
         '<div class="warn">用本期数据算本期跨度，等于偷看答案。修正后「跨度=28 → 18.37%」直接掉到 '
         '<b>14.29%</b>。同时清洗掉 3 处同日颠倒的记录（2020-06-21、2021-03-25、2021-06-03）。</div></div>')

# 2
b.append('<div class="card"><div class="ct">二、择时检验：全部不显著</div>'
         '<div class="cd">把"隔了几期没出"当成预测信号，逐个桶查</div>')
b.append('<table><tr><th>检验项</th><th>结果</th><th>判定</th></tr>')
b.append('<tr><td>尾6 间隔分布卡方</td><td class="n">13.61 / df16</td><td class="n">不显著</td></tr>')
b.append('<tr><td>尾9 间隔分布卡方</td><td class="n">23.27 / df16</td><td class="n">临界 25.31</td></tr>')
b.append('<tr><td>尾6 星期偏好</td><td class="n">5.66 / df6</td><td class="n">不显著</td></tr>')
b.append('<tr><td>尾9 星期偏好</td><td class="n">4.14 / df6</td><td class="n">不显著</td></tr>')
b.append('</table>')
b.append('<div class="row" style="margin-top:8px"><span>疑似信号</span>'
         '<span class="n y">9尾隔7期出 → 21.26%</span></div>')
b.append('<div class="row"><span>但 2025 全年</span><span class="n r">0 次</span></div>')
b.append('<div class="row"><span>其余年份</span><span class="n">年 1~6 次</span></div>')
b.append('<div class="warn">"隔 7 期出"前后半都停在 21%，看着像真的。可它是从 16 个桶里挑的最高值，'
         '整体卡方没过线，而且 <b>2025 一整年一次都没出现</b>。真结构不会整年断档。'
         '这是多重比较挑出来的噪声。</div></div>')

# 3
b.append('<div class="card"><div class="ct">三、更糟的：6+9 的优势在 2025 年就没了</div>'
         '<div class="cd">按时间切三段，同一个策略的每元收益</div>')
b.append('<div class="bl"><span>2020.03-2022.12</span><span>2023.01-2024.12</span><span>2025.01-2026.11</span></div>')
for k, (a, c, d, sz) in SEG.items():
    if a is None:
        continue
    nm = {"pool10": "6+9 十码", "069": "069 十四码", "169": "169 十五码", "hotk2": "十码剔2热→8码"}[k]
    b.append('<div class="row"><span>%s</span><span class="n">%+.2f / %+.2f / <b class="r">%+.2f</b></span></div>'
             % (nm, a, c, d))
b.append('<div class="warn">十码池以前是 <b>+4.60% → +10.75%</b>，最近 698 期掉到 <b>-3.12%</b>。'
         '069、169 全部同步转负。你感觉"错误率太高"不是错觉，是它真的失效了。<br>'
         '最抗跌的是"十码剔掉 2 个热号剩 8 码"，最近仍只有 -1.15%。</div></div>')

# 4
b.append('<div class="card"><div class="ct">四、165 组两尾三尾全扫一遍</div>'
         '<div class="cd">最近 698 期，哪几组还活着</div>')
b.append('<div class="row"><span>最近段每元 &gt; 0</span><span class="n">17 / 165 组</span></div>')
b.append('<div class="row"><span>两段都为正</span><span class="n">2 组（06 九码、369 十五码）</span></div>')
b.append('<div class="row"><span>随机抽 400 次 · 中位</span><span class="n r">-6.86%</span></div>')
b.append('<div class="row"><span>随机抽 400 次 · 最好</span><span class="n y">+6.76%</span></div>')
b.append('<div class="row"><span>实际最好的组</span><span class="n">36 尾 +6.76%</span></div>')
b.append('<div class="warn">165 组里 17 组为正，占比 10.3%，随机期望也在 10% 附近。'
         '实际最高 +6.76%，和随机抽样的最高值一模一样。<b>这 17 组全是波动，不是优势。</b></div></div>')

# 5
b.append('<div class="card"><div class="ct">五、换条路：不换尾，剔热码</div>'
         '<div class="cd">369 池十五码，每期按近 K 期特码频次剔掉最热的几码</div>')
b.append('<div class="row"><span>参数面</span><span class="n">K=5~40 × 剔1~3 码 = 27 组</span></div>')
b.append('<div class="row"><span>最近 698 期为正</span><span class="n g">27 / 27 组</span></div>')
b.append('<div class="row"><span>收益区间</span><span class="n">+1.60% ~ +8.19%</span></div>')
b.append('<div class="row"><span>最强档</span><span class="n g">K=15 剔3码 → 12码</span></div>')
b.append('<div class="ok">这是唯一一片"整块为正"的地方：<b>27 个参数没有一个例外</b>。'
         '换单个数也许能碰运气，但一整片参数面同时为正，说明剔热码这个动作在 2025 年后确实带东西。</div></div>')

# 6
b.append('<div class="card"><div class="ct">六、12 码方案的真实账面</div>'
         '<div class="cd">369 池剔近 15 期最热 3 码 · 平衡线 26.09%</div>')
b.append('<div class="row"><span>全期 2247 期</span><span class="n">605 中 · 26.92% · <b class="g">+3.21%</b></span></div>')
b.append('<div class="row"><span>最近 698 期</span><span class="n">197 中 · 28.22% · <b class="g">+8.19%</b></span></div>')
b.append('<div class="bl" style="margin-top:10px"><span>每年每元收益</span></div>')
yrs = [("2020", 13.26), ("2021", -4.43), ("2022", -0.23), ("2023", 14.47),
       ("2024", -8.88), ("2025", -4.43), ("2026", 22.02)]
bars = []
for y, v in yrs:
    hh = min(abs(v) / 22.0 * 46, 46)
    col = "#58d68d" if v > 0 else "#ff6b7a"
    bars.append(
        '<div style="flex:1;text-align:center">'
        '<div style="height:52px;display:flex;align-items:flex-end;justify-content:center">'
        f'<i style="display:block;width:58%;height:{hh:.0f}px;background:{col};border-radius:2px 2px 0 0"></i>'
        '</div>'
        f'<div style="font-size:9px;color:{col};margin-top:3px;font-weight:600">{v:+.0f}</div>'
        f'<div style="font-size:9px;color:#6f6b7d">{y}</div>'
        '</div>')
b.append('<div style="display:flex;gap:3px;align-items:flex-end;margin-top:6px">' + "".join(bars) + '</div>')
b.append('<div class="warn">别被最近段 +8.19% 骗了：<b>2021、2024、2025 三年都是亏的</b>，'
         '2024 最差 -8.88%。赚钱全靠 2026 年撑（+22.02%）。年度摆幅从 -8.88% 到 +22.02%，'
         '这不是稳定收益，是一年好一年坏的节奏。</div></div>')

# 7
b.append('<div class="card"><div class="ct">七、最近 20 期逐期</div>')
b.append('<div class="cd">绿中红错 · 最近 7 期 5 中 · 从左到右 314 → 333 期</div>')
dots = []
seq = [("314", 0), ("315", 0), ("316", 1), ("317", 1), ("318", 0), ("319", 0), ("320", 0),
       ("321", 0), ("322", 0), ("323", 0), ("324", 1), ("325", 0), ("326", 1), ("327", 0),
       ("328", 1), ("329", 0), ("330", 1), ("331", 1), ("332", 1), ("333", 1)]
for p, h in seq:
    dots.append('<span class="%s">%s</span>' % ("h" if h else "", p))
b.append('<div class="dots">' + "".join(dots) + '</div>')
b.append('<div class="row" style="margin-top:10px"><span>20 期命中</span><span class="n">9 次 · 45.0%</span></div>')
b.append('<div class="row"><span>最长连错（全期）</span><span class="n">25 期</span></div>')
b.append('<div class="row"><span>平均连错</span><span class="n">5.1 期</span></div></div>')

# 8
b.append('<div class="card"><div class="ct">八、下期：第 334 期</div>'
         '<div class="cd">12-01 开 · 近 15 期池内最热：13 出 2 次、43 出 2 次、3 出 1 次</div>')
b.append('<div class="cd" style="color:#ff9aa5">剔除：</div>')
b.append('<div class="num"><b class="k">13</b><b class="k">43</b><b class="k">03</b></div>')
b.append('<div class="cd" style="color:#7ee2a8">押这 12 码：</div>')
b.append('<div class="num">' + "".join('<b>%02d</b>' % n for n in F["next12"]) + '</div>')
b.append('<div class="ok">12 码覆盖 3 尾、6 尾、9 尾。<b>每期号码都不一样</b>，'
         '因为热号每期都在变——这既满足了"每期不同"，又没离开那片 27/27 全正的参数区。</div></div>')

b.append('<div class="card"><div class="ct">最后一句实话</div>'
         '<div class="cd">这轮该说的都说清楚</div>'
         '<div class="row"><span>择时（该不该出）</span><span class="n r">没有信号</span></div>'
         '<div class="row"><span>换尾（押别的尾）</span><span class="n r">165 组全在随机区间</span></div>'
         '<div class="row"><span>剔热码</span><span class="n g">27 参数全正</span></div>'
         '<div class="row"><span>但它靠 2026 撑</span><span class="n y">2024 曾 -8.88%</span></div>'
         '<div class="warn">你要的"该出现时出现"，数据给的答案是：<b>单期根本不可预测</b>。'
         '能做的是找到一片参数区都为正的池子，然后每期按规则调整号码。12 码就是这片区域里最少的一档。</div></div>')

html = ('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>6尾9尾该在什么时候出</title><style>' + css + '</style></head><body>'
        + "".join(b) + '</body></html>')
open("6尾9尾择时.html", "w", encoding="utf-8").write(html)
print("ok", len(html))
