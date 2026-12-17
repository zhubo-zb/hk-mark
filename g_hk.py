# -*- coding: utf-8 -*-
import json, io, math
from collections import Counter, defaultdict

H = json.load(open('hk_draws.json'))
A = json.load(open('ao_draws.json'))


def zt(h, n, e):
    se = math.sqrt(e * (1 - e) / n)
    return (h / n - e) / se


hk = [r for r in H if r['date'][:4] >= '2002']
hk20 = [r for r in H if r['date'][:4] >= '2020']
ao = A[:]
ao20 = [r for r in A if r['date'][:4] >= '2020']

h20 = sum(1 for r in hk20 if r['sp'] <= 9)
a20 = sum(1 for r in ao20 if r['sp'] <= 9)
n20 = len(hk20)
m20 = len(ao20)
ch, cn = h20 + a20, n20 + m20
p20 = ch * 100 / cn
z20 = zt(ch, cn, 9 / 49)
pv20 = 0.5 * (1 - math.erf(abs(z20) / math.sqrt(2)))
ev20 = p20 * 47 / 9 - 100

hall = sum(1 for r in hk if r['sp'] <= 9)
call_, cnall = hall + a20, len(hk) + m20
pall = call_ * 100 / cnall
zall = zt(call_, cnall, 9 / 49)

# 分年
yh = defaultdict(lambda: [0, 0])
ya = defaultdict(lambda: [0, 0])
for r in hk20:
    y = r['date'][:4]
    yh[y][1] += 1
    yh[y][0] += (1 if r['sp'] <= 9 else 0)
for r in ao20:
    y = r['date'][:4]
    ya[y][1] += 1
    ya[y][0] += (1 if r['sp'] <= 9 else 0)

yr_rows = []
for y in sorted(yh):
    hj, ht = yh[y]
    aj, at = ya[y]
    hp = hj * 100 / ht
    ap = aj * 100 / at
    both = ' class="hl"' if (hp >= 19.15 and ap >= 19.15) else (' class="bad"' if min(hp, ap) < 19.15 else '')
    yr_rows.append('<tr%s><td>%s</td><td>%.2f%% <span class="dim">%d期</span></td><td>%.2f%% <span class="dim">%d期</span></td></tr>'
                   % (both, y, hp, ht, ap, at))

# 0头内各号
ch9 = Counter(r['sp'] for r in hk if r['sp'] <= 9)
ca9 = Counter(r['sp'] for r in ao if r['sp'] <= 9)
nh = len(hk)
na = len(ao)
num_rows = []
for k in range(1, 10):
    ph = ch9[k] * 100 / nh
    pa = ca9[k] * 100 / na
    hi = ' class="hl"' if max(ph, pa) >= 2.5 else ''
    num_rows.append('<tr%s><td>%02d</td><td>%.2f%%</td><td>%.2f%%</td></tr>' % (hi, k, ph, pa))

T = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>跨盘验证</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0f14;color:#e6edf3;font:14px/1.62 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:16px 12px 40px;overflow-x:hidden}
h1{font-size:18px;margin-bottom:3px}
.sub{color:#7d8998;font-size:11.5px;margin-bottom:13px}
h2{font-size:14.5px;margin:20px 0 9px;padding-left:8px;border-left:3px solid #38bdf8;color:#dbeafe}
h2.gd{border-left-color:#fbbf24}
h2.rd{border-left-color:#f87171}
h2.gr{border-left-color:#5eead4}
table{width:100%;border-collapse:collapse;font-size:12.5px;margin:7px 0}
th,td{padding:6px 4px;border-bottom:1px solid #1e2732;text-align:right;color:#e6edf3}
th{color:#8b97a6;font-weight:500;font-size:11px}
th:first-child,td:first-child{text-align:left}
tr.hl td{color:#fbbf24;font-weight:700}
tr.bad td{color:#f87171}
.dim{color:#66748a;font-size:10.5px}
.card{background:#131922;border:1px solid #1e2732;border-radius:11px;padding:11px 12px;margin:9px 0;font-size:12.6px;color:#b9c6d4}
.card b{color:#e6edf3}
.oc{border-left:3px solid #7dd3fc}
.gc{border-left:3px solid #fbbf24}
.rc{border-left:3px solid #f87171}
.tc{border-left:3px solid #5eead4}
.pbox{background:#101820;border:1px solid #1d3345;border-radius:12px;padding:10px 8px;margin:8px 0}
.pbox .hd{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:8px;gap:8px}
.pbox .hd b{font-size:13.5px}
.pbox .hd span{font-size:11px;color:#7d8998;text-align:right}
.nums{display:flex;flex-wrap:wrap;gap:4px}
.num{width:26px;height:24px;display:flex;align-items:center;justify-content:center;border-radius:5px;background:#2a2314;color:#fbbf24;font:600 12px/1 ui-monospace,monospace}
.kv{display:flex;gap:9px;margin:10px 0}
.kv div{flex:1;background:#131922;border:1px solid #1e2732;border-radius:10px;padding:9px 6px;text-align:center}
.kv b{display:block;font-size:20px;color:#fbbf24}
.kv span{font-size:10.5px;color:#7d8998;display:block;margin-top:2px}
</style></head><body>"""

o = [T]
o.append('<h1>跨盘验证 · 港彩 vs 澳彩</h1>')
o.append('<div class="sub">港彩 6097 期（1976 起，2002 年起 49 号）· 澳彩 2461 期（2020 起）</div>')

o.append('<h2 class="gd">验证通过</h2>')
o.append('<div class="card gc"><b>01–09 偏小号这件事，不是澳彩独有。</b><br><br>'
         '2020 年后两盘同期叠加：港彩 814 期 + 澳彩 2461 期 = 3275 期，<b>20.70% 对理论 18.37%</b>，z=+3.45，<b>p=0.00028</b>。<br><br>'
         '两盘方向完全一致：港彩 +3.01 点（21.38%，z=+2.22），澳彩 +2.11 点（20.48%，z=+2.71）。<br><br>'
         '<b>独立样本、同一方向、合并后 p 到 0.0003 —— 这不再是一个盘的偶然。</b></div>')

o.extend([
    '<div class="kv">',
    '<div><b>20.70%</b><span>合并命中率</span></div>',
    '<div><b>+8.11%</b><span>合并 EV</span></div>',
    '<div><b>3275</b><span>验证期数</span></div>',
    '</div>',
])

o.append('<h2>① 2020 年后逐年的双盘对照</h2>')
o.append('<table><tr><th>年份</th><th>港彩 0头</th><th>澳彩 0头</th></tr>' + ''.join(yr_rows) + '</table>')
o.append('<div class="card rc">港彩 2020 只开了 30 期（疫情停办半年），2021–2022 也各少三四十期，所以那三年数字本身就不稳。<br><br>'
         '每年都有一边在保本线 19.15% 以下。<b>2025 年港彩 21.80% 而澳彩掉到 17.26%；2026 年反过来 —— 港彩 16.03%，澳彩 21.39%。</b><br><br>'
         '两盘不是同涨同跌，是各自波动。所以「两盘都高」只能说明偏移在，不能说明每年都能赚。</div>')

o.append('<h2>② 港彩全段 vs 2020 后</h2>')
hkp = len(hk) - len(hk20)
hkh = hall - h20
hkhr = hkh * 100 / hkp
hkhe = hkhr * 47 / 9 - 100
ahk = a20 * 100 / m20
o.append('<table><tr><th>样本</th><th>期数</th><th>0头命中</th><th>偏差</th><th>z</th><th>EV</th></tr>'
         '<tr><td>港彩 2002-2019</td><td>%d</td><td>%.2f%%</td><td>%+.2f</td><td>-</td><td>%+.1f%%</td></tr>'
         '<tr class="hl"><td>港彩 2020-2026</td><td>%d</td><td>%.2f%%</td><td>%+.2f</td><td>+2.22</td><td>+11.7%%</td></tr>'
         '<tr><td>澳彩 2020-2026</td><td>%d</td><td>%.2f%%</td><td>%+.2f</td><td>+2.71</td><td>+6.8%%</td></tr>'
         '</table>' % (hkp, hkhr, hkhr - 18.3673, hkhe, n20, h20 * 100 / n20, h20 * 100 / n20 - 18.3673, m20, ahk, ahk - 18.3673))

o.append('<div class="card oc"><b>港彩前 18 年（2002–2019）2645 期正好 <b>18.37%</b>，和理论值 18.37% 一模一样。</b>2020 年后才升到 21.38%。<br><br>'
         '这说明偏移是<b>2020 年后才出现的</b>，不是六合彩一百年来的通病 —— 但它同时出现在两个盘上，所以也不是澳彩一家的事。</div>')

o.append('<h2>③ 01–09 内部：不是某个固定号偏</h2>')
o.append('<table><tr><th>号</th><th>港彩</th><th>澳彩</th></tr>' + ''.join(num_rows) + '</table>')
o.append('<div class="card">澳彩最高是 <b>01 号 2.60%</b>，港彩最高是 <b>08 号 2.49%</b>；澳彩 07 最低 1.75%，港彩 09 最低 1.53%。<br><br>'
         '两盘最热和最冷都不是同一个号 —— 所以偏向来自「整块 01–09」，不是某一个号在作怪。</div>')

o.append('<h2>④ 两盘 49 号整体都均匀</h2>')
o.append('<div class="card">港彩 2002–2026 的 49 号卡方 51.17、df 48、<b>p=0.35</b>，整体均匀。但 1–24 占 49.87%（理论 48.98%），澳彩 1–24 占 50.71%。<br><br>'
         '和前面的结论一致：不是整体有偏，是<b>最靠前那一小段（01–09）偏</b>。越往外，偏移越小。</div>')

o.append('<h2 class="rd">⑤ 结论与代价</h2>')
o.append('<div class="card rc"><b>偏移是真的，但它会消失。</b>港彩 2026 年掉到 16.03%（21/131）—— 比理论还低 2.3 点，那年押 01–09 是亏的。<br><br>'
         '澳彩 2026 现在 21.39%，还在上方。但港彩已经示范了「这个偏移可以说没就没」。<br><br>'
         '<b>押它就是赌「2020 年后这段机器特性还没结束」。</b>不是赌数学，是赌时段。</div>')

o.append('<h2 class="gr">⑥ 第 347 期（澳彩）</h2>')
o.append('<div class="pbox"><div class="hd"><b>01–09</b><span>9 码 · 20.48% / EV +6.78%</span></div>'
         '<div class="nums">' + ''.join('<div class="num">%02d</div>' % x for x in range(1, 10)) + '</div></div>')
o.append('<div class="card gc">港彩这边我不建议跟着押 —— 它 2026 已经掉到 16.03%，而澳彩还是 21.39%。<b>同一个规则，现在只有澳彩还成立。</b></div>')

o.append('<div class="sub" style="margin-top:16px;text-align:center">港彩 6097 期 · 澳彩 2461 期 · 47 倍</div>')
o.append('</body></html>')

io.open('跨盘验证.html', 'w', encoding='utf-8').write('\n'.join(o))
print('ok', p20, z20, pv20, ev20)
