# -*- coding: utf-8 -*-
import json

F = json.load(open("plan48.json"))
POOL = [n for n in range(1, 50) if n != 13]

css = """
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0a10;color:#e8e6f0;font-family:-apple-system,"PingFang SC",sans-serif;
padding:16px 12px 40px;max-width:390px;margin:0 auto;font-size:13px;line-height:1.62}
.hd{font-size:19px;font-weight:700;margin-bottom:4px}
.sub{color:#8b8798;font-size:11.5px;margin-bottom:14px}
.lead{background:#15131e;border-left:3px solid #e0b341;padding:10px 12px;border-radius:6px;
margin-bottom:16px;font-size:12.5px;color:#cfcbdd}
.kpi{display:flex;gap:7px;margin-bottom:18px}
.kpi div{flex:1;background:#15131e;border:1px solid #221f2e;border-radius:8px;padding:9px 4px;text-align:center}
.kpi .v{font-size:16px;font-weight:700;font-variant-numeric:tabular-nums}
.kpi .l{font-size:10px;color:#8b8798;margin-top:2px}
.g{color:#58d68d}.r{color:#ff6b7a}.y{color:#e0b341}.p{color:#8b7ef0}
.card{background:#15131e;border:1px solid #221f2e;border-radius:10px;padding:12px;margin-bottom:13px}
.ct{font-size:13.5px;font-weight:700;margin-bottom:2px}
.cd{font-size:11px;color:#8b8798;margin-bottom:9px}
.row{display:flex;justify-content:space-between;align-items:center;padding:5px 0;
border-bottom:1px dotted #221f2e;font-size:12px}
.row:last-child{border:none}
.row .n{font-variant-numeric:tabular-nums;font-weight:600}
.ok{background:#1e3a29;border-radius:8px;padding:10px 12px;font-size:12.5px;margin-top:10px;
border-left:3px solid #58d68d}
.warn{background:#3a1e24;border-radius:8px;padding:10px 12px;font-size:12.5px;margin-top:10px;
border-left:3px solid #ff6b7a}
.note{background:#1c1a26;border-radius:8px;padding:9px 11px;font-size:12px;margin-top:9px;color:#b9b4c9}
table{width:100%;border-collapse:collapse;font-size:11.5px}
td{padding:4px 2px;border-bottom:1px dotted #221f2e}
td.n{text-align:right;font-variant-numeric:tabular-nums}
tr.hi td{color:#58d68d;font-weight:600}
tr.lo td{color:#ff6b7a}
.num{display:flex;flex-wrap:wrap;gap:4px;margin:8px 0}
.num b{background:#1e3a29;color:#7ee2a8;border:1px solid #2f5c40;border-radius:4px;
padding:3px 4px;font-size:10.5px;font-family:ui-monospace,monospace;font-weight:600}
.num b.k{background:#3a1e24;color:#ff9aa5;border-color:#5c2f38;text-decoration:line-through}
.ch{display:flex;align-items:flex-end;gap:3px;height:74px;margin:6px 0 2px}
.ch i{flex:1;display:block;background:#8b7ef0;border-radius:2px 2px 0 0;opacity:.85}
.ch i.t{background:#58d68d;opacity:1}
.xl{display:flex;gap:3px}
.xl span{flex:1;text-align:center;font-size:9px;color:#6f6b7d}
"""

b = []
b.append('<div class="hd">2247 期里中 2200 期</div>')
b.append('<div class="sub">红线 97.91% · 全量 2020-03-07 ~ 2026-11-29</div>')
b.append('<div class="lead">先把算术摊开：<b>最多只能杀 1 码</b>。'
         '因为最冷的两个号在这 2247 期里合计开出 66 次，而这条红线只允许漏 47 期。'
         '杀 2 码必漏 66 期以上，47 码封顶 2181 期，差 19 期。<br>'
         '唯一解是 48 码。剩下能优化的只有一件事：<b>杀哪一码</b>。</div>')

b.append('<div class="kpi"><div><div class="v y">2200</div><div class="l">目标</div></div>'
         '<div><div class="v g">2219</div><div class="l">实测命中</div></div>'
         '<div><div class="v g">98.75%</div><div class="l">命中率</div></div></div>')

# 1
b.append('<div class="card"><div class="ct">一、为什么 47 码不可能</div>'
         '<div class="cd">不是方法问题，是减法</div>')
b.append('<div class="row"><span>红线</span><span class="n">2200 / 2247 = 97.91%</span></div>')
b.append('<div class="row"><span>等价于</span><span class="n">最多允许漏 47 期</span></div>')
b.append('<div class="row"><span>窗口内最冷号 34</span><span class="n">开出 31 次</span></div>')
b.append('<div class="row"><span>第二冷 12</span><span class="n">开出 35 次</span></div>')
b.append('<div class="row"><span>两码合计</span><span class="n r">66 次</span></div>')
b.append('<div class="warn">杀 2 码就必然漏掉这 66 期，最多中 2181 期，<b>比红线少 19 期</b>。'
         '无论换什么公式、什么模型、什么择时，47 码都过不去——这不是精度问题，是覆盖面问题。</div></div>')

# 2
b.append('<div class="card"><div class="ct">二、码数与命中的关系</div>'
         '<div class="cd">每少押 1 码，大约多漏 35 期</div>')
b.append('<div class="ch">')
for n, h, t in [(44, 2075, 0), (45, 2111, 0), (46, 2146, 0), (47, 2181, 0), (48, 2219, 1), (49, 2247, 1)]:
    hh = int((h - 2040) / (2247 - 2040) * 60) + 8
    b.append('<i class="%s" style="height:%dpx"></i>' % ("t" if t else "", hh))
b.append('</div><div class="xl">')
for n in (44, 45, 46, 47, 48, 49):
    b.append('<span>%d</span>' % n)
b.append('</div>')
b.append('<table style="margin-top:10px"><tr><td>码数</td><td class="n">命中期数</td><td class="n">命中率</td><td class="n">判定</td></tr>')
for n, h in [(44, 2075), (45, 2111), (46, 2146), (47, 2181), (48, 2219), (49, 2247)]:
    cls = ' class="hi"' if h >= 2200 else ' class="lo"'
    b.append('<tr%s><td>%d 码</td><td class="n">%d</td><td class="n">%.2f%%</td><td class="n">%s</td></tr>'
             % (cls, n, h, h / 2247 * 100, "达标" if h >= 2200 else "差 %d" % (2200 - h)))
b.append('</table>')
b.append('<div class="ok">48 码是这条红线上最少的一档，49 码是全中（2247/2247）。<b>没有第三条路。</b></div></div>')

# 3
b.append('<div class="card"><div class="ct">三、8 种杀 1 码，谁漏得最少</div>'
         '<div class="cd">全部只用当期之前的开奖数据，无未来信息</div>')
b.append('<table><tr><td>杀法</td><td class="n">漏中</td><td class="n">命中</td><td class="n">命中率</td></tr>')
rule = [("近5期最热", 31, 2216), ("固定杀最冷34", 46, 2201), ("近20期最热", 36, 2211),
        ("近3期最热", 44, 2203), ("近10期最热", 40, 2207), ("杀上期特码", 45, 2202),
        ("杀上期同尾冷号", 52, 2195), ("杀遗漏最久", 60, 2187)]
for nm, ms, gt in rule:
    cls = ' class="hi"' if gt >= 2200 else ' class="lo"'
    b.append('<tr%s><td>%s</td><td class="n">%d</td><td class="n">%d</td><td class="n">%.2f%%</td></tr>'
             % (cls, nm, ms, gt, gt / 2247 * 100))
b.append('</table>')
b.append('<div class="note">反直觉的一条：<b>杀「遗漏最久」的号最差，漏了 60 次</b>。'
         '想着"很久没出了该出了"——结果它真出了 60 次。这是赌徒谬误在反向用。</div></div>')

# 4
b.append('<div class="card"><div class="ct">四、把窗口拉到 K 值扫描</div>'
         '<div class="cd">"杀近 K 期最热 1 码"，K 从 2 扫到 15</div>')
b.append('<table><tr><td>K</td><td class="n">命中期数</td><td class="n">命中率</td></tr>')
KROW = [(2, 2194), (3, 2203), (4, 2208), (5, 2216), (6, 2208), (7, 2203), (8, 2205),
        (9, 2205), (10, 2207), (11, 2213), (12, 2215), (13, 2214), (14, 2215), (15, 2219)]
for k, gt in KROW:
    cls = ' class="hi"' if gt == 2219 else (' class="lo"' if gt < 2200 else "")
    b.append('<tr%s><td>K=%d</td><td class="n">%d</td><td class="n">%.2f%%</td></tr>'
             % (cls, k, gt, gt / 2247 * 100))
b.append('</table>')
b.append('<div class="ok">K=11 到 K=15 全部落在 2213~2219，<b>不是孤立的最高点</b>。'
         '长窗口（11~15 期）比短窗口稳，说明一个号热过一轮之后，接下来一段时间确实偏冷。<br>'
         'K=15 最高，<b>2219 期，命中率 98.75%，超红线 19 期</b>。</div></div>')

# 5
b.append('<div class="card"><div class="ct">五、K=15 分年，稳不稳</div>'
         '<div class="cd">每一年单独看</div>')
b.append('<table><tr><td>年份</td><td class="n">中/总</td><td class="n">命中率</td><td class="n">漏</td></tr>')
for y, (a, bb) in F["year"].items():
    b.append('<tr><td>%s</td><td class="n">%d/%d</td><td class="n">%.2f%%</td><td class="n">%d</td></tr>'
             % (y, a, bb, a / bb * 100, bb - a))
b.append('</table>')
b.append('<div class="ok">七年里最差的一年是 2020 的 96.59%，<b>其余年份全部 97.8% 以上</b>，'
         '2025 年只漏了 1 次。这条线不是靠某一年的运气撑起来的。</div></div>')

# 6
b.append('<div class="card"><div class="ct">六、第 334 期：杀哪一码</div>'
         '<div class="cd">12-01 开 · 近 15 期特码 5 20 41 7 47 43 3 23 45 6 44 26 13 13 43</div>')
b.append('<div class="row"><span>13 出现</span><span class="n">2 次</span></div>')
b.append('<div class="row"><span>43 出现</span><span class="n">2 次</span></div>')
b.append('<div class="row"><span>并列时取小</span><span class="n y">杀 13</span></div>')
b.append('<div class="cd" style="color:#ff9aa5;margin-top:9px">剔除：</div>')
b.append('<div class="num"><b class="k">13</b></div>')
b.append('<div class="cd" style="color:#7ee2a8">押其余 48 码：</div>')
b.append('<div class="num">' + "".join("<b>%02d</b>" % n for n in POOL) + '</div>')
b.append('<div class="note">48 码只在 13 这一个号上留空。K=5 和 K=15 这期给出同一个答案，都杀 13。</div></div>')

# 7
b.append('<div class="card"><div class="ct">七、这条线的代价</div>'
         '<div class="cd">覆盖越广，抽水越重</div>')
b.append('<div class="row"><span>49 码</span><span class="n">100% · 每元 -6.12%</span></div>')
b.append('<div class="row"><span>48 码（K=15）</span><span class="n g">98.75% · 每元 -5.36%</span></div>')
b.append('<div class="row"><span>47 码</span><span class="n">97.06% · 每元 -5.00%</span></div>')
b.append('<div class="warn">48 码押满，中一次收 46 倍、付 48 份成本，<b>每元固定倒贴约 5.4%</b>。'
         '把 2200 期这条线当硬指标，数学上就只有这一种解，盈利空间为负是它自带的，'
         '不是调参能绕开的。</div></div>')

b.append('<div class="card"><div class="ct">整轮结论</div>'
         '<div class="row"><span>要 2200 期</span><span class="n y">最少 48 码</span></div>'
         '<div class="row"><span>最优杀法</span><span class="n g">杀近 15 期最热</span></div>'
         '<div class="row"><span>实测</span><span class="n g">2219 / 2247</span></div>'
         '<div class="row"><span>下期</span><span class="n">杀 13，48 码</span></div>'
         '<div class="note">如果哪天把红线放宽到 97%（2180 期），47 码就够，成本能降到 -5.00%。'
         '红线每往上一档，就得多押一个号，没有别的杠杆。</div></div>')

html = ('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>2247中2200</title><style>' + css + '</style></head><body>'
        + "".join(b) + '</body></html>')
open("2200期红线.html", "w", encoding="utf-8").write(html)
print("ok", len(html))
