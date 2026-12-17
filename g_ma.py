# -*- coding: utf-8 -*-
import json

css = """
*{box-sizing:border-box}
body{margin:0;background:#141019;color:#eae6f0;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;
padding:18px 14px 34px;max-width:390px;margin:0 auto}
h1{font-size:19px;margin:0 0 5px}
.sub{color:#9a92a8;font-size:12px;margin-bottom:15px;line-height:1.6}
h2{font-size:14px;margin:18px 0 9px;color:#ffd76a}
.card{background:#1e1926;border:1px solid #2e2739;border-radius:14px;padding:13px;margin-bottom:12px}
table{width:100%;border-collapse:collapse;font-size:11.5px}
th{color:#8e86a0;font-weight:500;text-align:right;padding:6px 3px;border-bottom:1px solid #2e2739}
th:first-child,td:first-child{text-align:left}
td{padding:6px 3px;border-bottom:1px dashed #2b2435;text-align:right;font-variant-numeric:tabular-nums}
td:first-child{color:#cfc7dc}
.neg{color:#ff6b7a}
.pos{color:#58d68d}
.note{color:#8e86a0;font-size:11.5px;line-height:1.75;margin-top:9px}
.kv{display:flex;justify-content:space-between;align-items:baseline;padding:7px 0;border-bottom:1px dashed #2b2435}
.kv:last-child{border-bottom:0}
.kv span:first-child{color:#b9b0c8;font-size:12.5px}
.kv span:last-child{font-size:13px;font-variant-numeric:tabular-nums}
.warn{background:#3a1e24;border:1px solid #5a2b34;border-radius:10px;padding:10px;font-size:12px;
line-height:1.75;color:#ffd0d6;margin-bottom:12px}
.warn b{color:#ff9aa6}
.big{font-size:26px;font-weight:700;color:#ffd76a;font-variant-numeric:tabular-nums}
.s{display:inline-block;background:#2a2233;border:1px solid #3a3049;border-radius:9px;color:#ffd76a;
font-size:15px;font-weight:700;padding:4px 10px;margin:3px 4px 3px 0}
"""

b = []
b.append('<h1>马出多了会不会回冷</h1>')
b.append('<div class="sub">2450 期全历史，按农历年校正本命肖。<br>'
         '顺带修正了上一版的一个算错的地方。</div>')

b.append('<h2>一、直接看：马出过 2 次之后</h2>')
b.append('<div class="card">')
b.append('<div class="big">8.89%</div>')
b.append('<div class="note" style="margin-top:2px">近 10 期正好出过 2 次的 371 期里，下一期马又开出来 33 次。<br>'
         '同期马该有的概率是 <b>8.65%</b>——<b>比它还高 0.25 个点</b>。</div>')
b.append('</div>')

b.append('<div class="card">')
b.append('<table><tr><th>近10期马出现次数</th><th>期数</th><th>下期马出现率</th><th>该有的</th></tr>')
for k, n, r, e in [(0, 1054, "8.63%", "8.29%"), (1, 898, "7.13%", "8.42%"),
                   (2, 371, "8.89%", "8.65%"), (3, 82, "8.54%", "8.69%"),
                   (4, 14, "7.14%", "8.16%")]:
    b.append('<tr><td>%d 次</td><td>%d</td><td>%s</td><td>%s</td></tr>' % (k, n, r, e))
b.append('</table>')
b.append('<div class="note">曲线是 8.6 → 7.1 → 8.9 → 8.5 → 7.1，<b>上下乱跳，没有「出多了就该少出」的趋势</b>。'
         '「出 2 次之后会回冷」这一条，数据里恰好是<b>最热的那一档</b>。</div>')
b.append('</div>')

b.append('<h2>二、本命肖整体有没有偏热</h2>')
b.append('<div class="card">')
b.append('<table><tr><th>农历年</th><th>本命</th><th>出现率</th><th>对 10.20%</th></tr>')
for y, z, r, d in [("2020", "鼠", "10.57%", "+0.37"), ("2021", "牛", "12.15%", "+1.95"),
                   ("2022", "虎", "9.30%", "−0.90"), ("2023", "兔", "11.20%", "+1.00"),
                   ("2024", "龙", "10.17%", "−0.03"), ("2025", "蛇", "9.90%", "−0.30"),
                   ("2026", "马", "12.50%", "+2.30")]:
    b.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (y, z, r, d))
b.append('</table>')
b.append('<div class="note">七年合计 264/2450 = <b>10.78%</b>，理论 10.20%，z=0.93，<b>p=0.35 —— 不显著</b>。'
         '今年马 12.50% 看着热，但 2021 牛年也到过 12.15%，2022 虎年只有 9.30%。<b>这就是摆动，不是规律。</b></div>')
b.append('</div>')

b.append('<h2>三、换个角度：出过 2 次的肖真偏冷吗</h2>')
b.append('<div class="card">')
b.append('<table><tr><th>时间段</th><th>命中率</th><th>该有的</th><th>差</th></tr>')
b.append('<tr><td>2020-04 ~ 2022-06</td><td>8.58%</td><td>8.39%</td><td class="pos">+0.19</td></tr>')
b.append('<tr><td>2022-06 ~ 2024-09</td><td>8.18%</td><td>8.40%</td><td class="neg">−0.23</td></tr>')
b.append('<tr><td>2024-09 ~ 2026-12</td><td>5.88%</td><td>8.39%</td><td class="neg">−2.52</td></tr>')
b.append('</table>')
b.append('<div class="note">把 12 个肖合起来看，「出过 2 次的肖」最近两年确实偏冷 2.52 个点，'
         '但前两年是 +0.19 和 −0.23，<b>2020 年还是反的</b>。分年看：+1.41 / −1.45 / −0.49 / −0.14 / −1.07 / −2.44 / −1.70。'
         '这条规律是 2024 之后才冒出来的，<b>拿它当依据，等于赌它会继续</b>。而且马不在这条里——马 k=2 时是 +0.25。</div>')
b.append('</div>')

b.append('<h2>四、那剔掉它呢</h2>')
b.append('<div class="card">')
b.append('<table><tr><th>方案</th><th>命中率</th><th>均码</th><th>每元</th></tr>')
b.append('<tr><td>基准（不剔）</td><td>53.39%</td><td>25.00</td><td class="neg">−1.77%</td></tr>')
b.append('<tr><td>剔掉池里 k=2 的肖</td><td>51.24%</td><td>23.85</td><td class="neg">−1.18%</td></tr>')
b.append('</table>')
b.append('<div class="note">每元从 −1.77% 到 −1.18%，看着好了 0.59 个点，但命中率掉了 2.15 个点、码数少了 1.15 个。'
         '算超额（实际 − 码数/49）：<b>+2.37% → +2.57%，只多 0.20 个点</b>。'
         '好处几乎全是「少买了 1 个多码」带来的，不是「看准了」。</div>')
b.append('</div>')

b.append('<h2>五、上一版这里我算错了</h2>')
b.append('<div class="warn">'
         '之前一直按「马 5 码、强制含马」回测整整 7 年。<b>这是错的</b>——'
         '2020~2025 的本命肖是鼠牛虎兔龙蛇，那几年马只有 <b>4</b> 码，本命肖才有 5 码。<br><br>'
         '按农历年修正后：六肖实际 <b>53.39%</b>、25 码、每元 <b>−1.77%</b>，'
         '不是之前说的 51.45% / −5.34%。<b>离保本线 54.35% 只差 0.96 个点，不是 3.3 个点。</b></div>')
b.append('</div>')

b.append('<h2>六、336 期怎么办</h2>')
b.append('<div class="card">')
b.append('<div class="note" style="margin-top:0">本期六肖池里 k=2 的肖<b>只有马一个</b>。而马正好是'
         '「出 2 次后还偏热」的那一档（8.89% vs 8.65%），<b>没有任何理由为它回冷而剔掉</b>。'
         '真要剔，25 码变 20 码，命中率掉到约 41%，每元 −5.95%，比留着差。<br><br>'
         '<b>336 期维持不变：</b></div>')
for z in ["虎", "兔", "龙", "鼠", "牛", "马"]:
    b.append('<span class="s">%s</span>' % z)
b.append('<div class="note" style="margin-top:8px">'
         '05 17 29 41 / 04 16 28 40 / 03 15 27 39 / 07 19 31 43 / 06 18 30 42 / 01 13 25 37 49</div>')
b.append('</div>')

html = ('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>马会不会回冷</title><style>' + css + '</style></head><body>'
        + "".join(b) + '</body></html>')
open("马会不会回冷.html", "w", encoding="utf-8").write(html)
print("ok", len(html))
