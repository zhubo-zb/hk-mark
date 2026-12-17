# -*- coding: utf-8 -*-
import json, io
d = json.load(open('hp.json'))
rows = d['rows']

T = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>头数判位</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0f14;color:#e6edf3;font:14px/1.62 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:16px 12px 40px;overflow-x:hidden}
h1{font-size:18px;margin-bottom:3px}
.sub{color:#7d8998;font-size:11.5px;margin-bottom:13px}
h2{font-size:14.5px;margin:22px 0 9px;padding-left:8px;border-left:3px solid #38bdf8;color:#dbeafe}
h2.gd{border-left-color:#fbbf24}
h2.rd{border-left-color:#f87171}
h2.gr{border-left-color:#5eead4}
table{width:100%;border-collapse:collapse;font-size:12.3px;margin:7px 0}
th,td{padding:6px 4px;border-bottom:1px solid #1e2732;text-align:right;color:#e6edf3}
th{color:#8b97a6;font-weight:500;font-size:11px}
th:first-child,td:first-child{text-align:left}
tr.g td{color:#fbbf24;font-weight:700}
tr.r td{color:#f87171}
tr.z td{color:#66748a}
.card{background:#131922;border:1px solid #1e2732;border-radius:11px;padding:11px 12px;margin:9px 0;font-size:12.6px;color:#b9c6d4}
.card b{color:#e6edf3}
.gc{border-left:3px solid #fbbf24}
.rc{border-left:3px solid #f87171}
.oc{border-left:3px solid #7dd3fc}
.tc{border-left:3px solid #5eead4}
.pbox{background:#101820;border:1px solid #1d3345;border-radius:12px;padding:10px 8px;margin:8px 0}
.pbox.kill{background:#1c1216;border-color:#3b1d24}
.pbox .hd{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:8px;gap:8px}
.pbox .hd b{font-size:13.5px}
.pbox .hd span{font-size:11px;color:#7d8998;text-align:right}
.nums{display:flex;flex-wrap:wrap;gap:4px}
.num{width:26px;height:24px;display:flex;align-items:center;justify-content:center;border-radius:5px;background:#2a2314;color:#fbbf24;font:600 12px/1 ui-monospace,monospace}
.num.d{background:#2a1616;color:#f87171;text-decoration:line-through}
.num.o{background:#14202a;color:#7dd3fc;text-decoration:line-through}
.big{background:#131922;border:1px solid #1e2732;border-radius:13px;padding:14px;text-align:center;margin:10px 0}
.big .t{font-size:11px;color:#7d8998;letter-spacing:2px}
.big .v{font-size:38px;font-weight:800;color:#fbbf24;line-height:1.15;margin:2px 0}
.big .s{font-size:12px;color:#b9c6d4}
.vs{display:flex;gap:8px;margin:10px 0}
.vs div{flex:1;background:#131922;border:1px solid #1e2732;border-radius:10px;padding:10px 6px;text-align:center}
.vs b{display:block;font-size:17px}
.vs span{font-size:10.5px;color:#7d8998;display:block;margin-top:2px}
</style></head><body>"""

o = [T]
o.append('<h1>头数判位 · 347 期</h1>')
o.append('<div class="sub">澳彩 2461 期 · 19 条选头规则实测 · 47 倍</div>')

o.append('<h2 class="gd">347 期：出什么头</h2>')
o.append('<div class="big"><div class="t">押</div><div class="v">0 头</div>'
         '<div class="s">01–09 · 9 码 · 保本线 19.15% · 实测 20.57% · <b style="color:#fbbf24">EV +7.45%</b></div></div>')

o.append('<div class="pbox"><div class="hd"><b>0 头 01–09</b><span>9 码 · 押</span></div>'
         '<div class="nums">' + ''.join('<div class="num">%02d</div>' % x for x in range(1, 10)) + '</div></div>')

o.append('<h2 class="rd">347 期：杀什么头</h2>')
o.append('<div class="pbox kill"><div class="hd"><b>杀 3 头 · 30–39</b><span>已空 28 期 · 不要回补</span></div>'
         '<div class="nums">' + ''.join('<div class="num d">%02d</div>' % x for x in range(30, 40)) + '</div></div>')
o.append('<div class="card rc"><b>3 头已经连续 28 期没出。</b>这正是最容易骗人的地方 —— 直觉说「空了这么久，该回补了」。<br><br>'
         '我把「押遗漏最久的那个头」当成规则跑了 2401 期：<b>命中率只有 18.49%，EV −13.09%，19 条规则里最差的一条。</b>比随便押还差。<br><br>'
         '原因是 3 头本来就是全样本最冷的头（476 次，19.16%），漏得久不代表要出，只代表它一直不出。<b>28 期的空档不是信号，是它常态的放大。</b></div>')

o.append('<h2>为什么是 0 头，不是别的</h2>')
o.append('<div class="vs">'
         '<div><b style="color:#fbbf24">20.57%</b><span>0头 · EV +7.45%</span></div>'
         '<div><b style="color:#e6edf3">20.95%</b><span>4头 · EV −1.54%</span></div>'
         '<div><b style="color:#e6edf3">19.16%</b><span>3头 · EV −9.95%</span></div>'
         '</div>')
o.append('<div class="card">5 个头里只有 0 头一条压得过保本线（19.15%，因为它是 9 码）。4 头 20.95% 看着比 0 头还高，但它 10 码、保本线 21.28%，反而不赚。<br><br>'
         '<b>押头这个玩法，数学上只有 0 头这一个口子开着 —— 剩下四个头全是负的。</b></div>')

# 规则榜
def cls(r):
    if r[0] in ('固定押0头', '0头+4头'):
        return ' class="g"'
    if r[3] < -6:
        return ' class="r"'
    return ''


tbody = []
for i, r in enumerate(rows):
    tb = '%.2f%%' % r[2]
    evs = '%+.2f%%' % r[3]
    tbody.append('<tr%s><td>%s</td><td>%d</td><td>%s</td><td>%s</td></tr>' % (cls(r), r[0], r[1], tb, evs))

o.append('<h2>19 条选头规则 · 全样本实测</h2>')
o.append('<table><tr><th>规则</th><th>期数</th><th>命中</th><th>EV</th></tr>' + ''.join(tbody) + '</table>')
o.append('<div class="sub" style="margin-top:8px">2401 期（从第 61 期起，留够滚动窗口）· EV = 命中率 × 47 ÷ 码数 − 100</div>')

o.append('<div class="card oc"><b>「押近 30 期最热头」是唯一勉强接近保本的一个动态规则：21.03%，EV −1.15%。</b><br><br>'
         '差 0.25 个点就过线 —— 也就差这一点，所以它不是能用的规则，是「刚好没亏到难看」。<br><br>'
         '其余所有看走势的规则全在地下：<b>押近 60 期最热 −8.00%、押近 90 期最热 −9.17%、押上期头 +1 −11.32%、押上期头 −1 −8.00%。</b>窗口越长越差。</div>')

o.append('<h2>2026 年单独看</h2>')
o.append('<table><tr><th>规则</th><th>期数</th><th>命中</th><th>EV</th></tr>'
         '<tr class="g"><td>固定押 0 头</td><td>346</td><td>21.39%</td><td>+11.69%</td></tr>'
         '<tr><td>押上期同头</td><td>346</td><td>22.54%</td><td>+5.95%</td></tr>'
         '<tr class="g"><td>0头 + 4头</td><td>346</td><td>41.04%</td><td>+1.52%</td></tr>'
         '<tr class="r"><td>固定押 4 头</td><td>346</td><td>19.65%</td><td>−7.63%</td></tr>'
         '<tr class="r"><td>押遗漏最久头</td><td>346</td><td>19.65%</td><td>−7.63%</td></tr>'
         '</table>')
o.append('<div class="card tc">2026 年「押上期同头」突然活了（22.54%，EV +5.95%），但全样本只有 20.70%、EV −2.71%。<b>这是单一年份的噪声，不是它变准了。</b>我不会因为它今年好就去用。</div>')

o.append('<h2>要双押就 0 + 4</h2>')
o.append('<table><tr><th>组合</th><th>码数</th><th>命中</th><th>EV</th></tr>'
         '<tr class="g"><td>0头 + 4头</td><td>19</td><td>41.52%</td><td>+2.72%</td></tr>'
         '<tr><td>0头 + 1头</td><td>19</td><td>40.44%</td><td>+0.04%</td></tr>'
         '<tr class="r"><td>0头 + 2头</td><td>19</td><td>40.02%</td><td>−0.99%</td></tr>'
         '<tr class="r"><td>0头 + 3头</td><td>19</td><td>39.73%</td><td>−1.71%</td></tr>'
         '</table>')
o.append('<div class="pbox"><div class="hd"><b>0头 + 4头 · 19 码</b><span>41.52% · EV +2.72%</span></div>'
         '<div class="nums">' + ''.join('<div class="num">%02d</div>' % x for x in list(range(1, 10)) + list(range(40, 50))) + '</div></div>')
o.append('<div class="card gc">双押 41.52% 命中，比单押 20.57% 高出一倍，但 EV 从 +7.45% 掉到 +2.72%。<b>押得越宽，命中越高，赚得越薄。</b>'
         '要命中率就 19 码，要收益就 9 码。</div>')

o.append('<h2>卖头这条路的死结</h2>')
o.append('<div class="card rc">杀 1 个头等于押剩下 4 个头（39~40 码）。实测：<b>杀 3 头 80.84%、EV −2.58%；杀 0 头 79.43%、EV −6.68%。</b><br><br>'
         '命中 80% 听着稳，但 39 码拿 47 倍，赢了也只回 1.2 倍本金，输了赔 39 —— <b>杀头这条路，数学上是关着的。</b></div>')

o.append('<div class="card oc"><b>一句话：347 期押 0 头（01–09），杀 3 头（30–39）别碰。</b>'
         '0 头 3 期没出了（上期是 1 头），但它出不出跟「漏了几期」无关 —— 它靠的是 2020 年后这段 20.5% 的老底，不是走势。</div>')

o.append('<div class="sub" style="margin-top:16px;text-align:center">澳彩 2461 期 · 2401 期回测 · 47 倍</div>')
o.append('</body></html>')

io.open('头数判位347.html', 'w', encoding='utf-8').write('\n'.join(o))
print('ok')
