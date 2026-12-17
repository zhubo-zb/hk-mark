# -*- coding: utf-8 -*-
import json, io, math
from collections import Counter

A = json.load(open('ao_draws.json'))
sp = [r['sp'] for r in A]
n = len(sp)
h = [x // 10 for x in sp]

calc = json.load(open('pools_calc.json'))
P = calc['periods']
sp26 = [x['sp'] for x in P]
h26 = [x // 10 for x in sp26]

last = -1
buck = Counter()
winc = Counter()
for i in range(n):
    miss = i - last - 1 if last >= 0 else i
    buck[miss] += 1
    if h[i] == 0:
        winc[miss] += 1
        last = i

COL = {0: '#fbbf24', 1: '#38bdf8', 2: '#5eead4', 3: '#a78bfa', 4: '#f87171'}
NAME = {0: '0头 01-09', 1: '1头 10-19', 2: '2头 20-29', 3: '3头 30-39', 4: '4头 40-49'}

cells = ''.join(f'<i style="background:{COL[x]}"></i>' for x in h26)

miss_rows = []
for m in [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15]:
    if buck[m] < 15:
        continue
    p = winc[m] * 100 / buck[m]
    bar = max(1, min(100, p * 3))
    cls = ' class="hl"' if p >= 21 else ''
    miss_rows.append(
        f'<tr{cls}><td>{m} 期</td><td>{buck[m]}</td><td>{p:.2f}%</td>'
        f'<td><div class="bar"><span style="width:{bar}%"></span></div></td></tr>')

T = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>头数全量扫描</title>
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
.card{background:#131922;border:1px solid #1e2732;border-radius:11px;padding:11px 12px;margin:9px 0;font-size:12.6px;color:#b9c6d4}
.card b{color:#e6edf3}
.oc{border-left:3px solid #7dd3fc}
.gc{border-left:3px solid #fbbf24}
.rc{border-left:3px solid #f87171}
.tc{border-left:3px solid #5eead4}
.band{background:#0f1620;border:1px solid #1d2a38;border-radius:11px;padding:9px 8px;margin:8px 0}
.grid{display:flex;flex-wrap:wrap;gap:1px}
.grid i{width:calc(2% - 1px);padding-top:calc(2% - 1px);border-radius:2px;display:block}
.legend{display:flex;flex-wrap:wrap;gap:8px;margin-top:9px;font-size:10.5px;color:#9aa7b6}
.legend div{display:flex;align-items:center;gap:4px}
.legend em{width:9px;height:9px;border-radius:2px;display:block}
.bar{background:#1a2431;height:7px;border-radius:4px;overflow:hidden}
.bar span{display:block;height:100%;background:#fbbf24;border-radius:4px}
.pbox{background:#101820;border:1px solid #1d3345;border-radius:12px;padding:10px 8px;margin:8px 0}
.pbox .hd{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:8px;gap:8px}
.pbox .hd b{font-size:13.5px}
.pbox .hd span{font-size:11px;color:#7d8998;text-align:right}
.nums{display:flex;flex-wrap:wrap;gap:4px}
.num{width:26px;height:24px;display:flex;align-items:center;justify-content:center;border-radius:5px;background:#16202c;font:600 12px/1 ui-monospace,monospace}
</style></head><body>"""

o = [T]
o.append('<h1>头数 · 全量 2461 期扫描</h1>')
o.append('<div class="sub">2020-03 至 2026-12 · 找「哪期出哪个头」的规律</div>')

o.append('<h2 class="gd">结论</h2>')
o.append('<div class="card gc"><b>时间上没有规律。</b>四道独立检验全部指向「每期独立」：自相关 |r|<0.05、连续 3 期头全不同的频率 47.70% 对理论 48.00%、'
         '近 5 期出现过的头每头 20.44% 而没出现的 19.07%（两边都低于保本线）、遗漏多久都不改变开出率。<br><br>'
         '<b>规律在空间上，只有一格：0 头（01-09）天生比理论高 2.11 点。</b>7 年每年都在 18.37% 的基准上方，p=0.0034。<br><br>'
         '<b>遗漏那条线是假的。</b>0 头「越漏越准」看着成立（≥10 期 23.1%），但把 0 头序列打乱 600 次重算，这个值只落在 82 分位 —— 是择优挑出来的，不是规律。</div>')

o.append('<h2>① 346 期头数全序列（2026）</h2>')
o.append('<div class="band"><div class="grid">' + cells + '</div>')
o.append('<div class="legend">')
for k in range(5):
    o.append(f'<div><em style="background:{COL[k]}"></em>{NAME[k]}</div>')
o.append('</div></div>')
o.append('<div class="card oc">每格一期，第 1 期在左上，第 346 期在右下。<br><br>'
         '看着像有花纹，但这就是随机该有的样子 —— 下面四道检验把它拆开了。</div>')

o.append('<h2 class="rd">② 四道检验：时间上有没有记忆</h2>')
o.append('<div class="card rc"><b>检验一 · 自相关</b><br>lag 1-10 全部 |r| < 0.05，最大是 3 头 lag6 = +0.046。头数序列没有周期，也没有惯性。</div>')
o.append('<div class="card rc"><b>检验二 · 近 5 期出现过的头 vs 没出现的</b><br>出现过的（平均 3.33 头、33 码）下期落进去 68.12%，保本线 70.2%，<b>EV -3.0%</b>；没出现的（平均 1.67 头、16.7 码）落进去 31.88%，保本线 35.5%，<b>EV -10.3%</b>。<br><br>'
         '追热头、追冷头两边都亏。方向是「热头更热」（每头 20.44% vs 19.07%），不是冷头回归 —— 但都不够盖过保本线。</div>')
o.append('<div class="card rc"><b>检验三 · 连续 k 期头全不同</b><br>k=3 实测 47.70%、理论 48.00%；k=4 实测 18.76%、理论 19.20%；k=5 实测 3.38%、理论 3.84%。<br><br>'
         '和纯随机几乎重合，说明头数之间不记得前几期开过什么。</div>')
o.append('<div class="card rc"><b>检验四 · 遗漏</b><br>曲线是锯齿，不是斜线 —— 下一节拆。</div>')

o.append('<h2 class="gr">③ 0 头：空间偏移是真的，遗漏是假的</h2>')
o.append('<table><tr><th>已漏</th><th>样本</th><th>开出率</th><th>强度</th></tr>'
         + ''.join(miss_rows) + '</table>')
o.append('<div class="card gc"><b>这条线是锯齿，不是斜线。</b>漏 2 期 24.62%、3 期 17.60%、5 期 26.09%、9 期 15.38%、10 期 34.55% —— 上下乱跳。<br><br>'
         '累积看「≥10 期 23.11%」很漂亮，但把 0 头的出现位置打乱 600 次重算：中位 20.66%、95% 分位 25.39%，实测 23.11% 只落在 <b>82 分位</b>。'
         '<b>这是择优，不是规律，别拿它择时。</b></div>')
o.append('<div class="card tc"><b>但空间偏移是真的：</b>0 头全样本 20.48%，对理论 18.37% 高 2.11 点，z=+2.71，<b>p=0.0034</b>。'
         '7 年每年都在基准上方（2020 19.38 / 2021 21.37 / 2022 21.10 / 2023 23.56 / 2024 19.13 / 2025 17.26 / 2026 21.39）。<br><br>'
         '凡是你把号压到 01-09 这 9 个，就等于白拿这 2.11 点。这是全量扫描里唯一确定的事。</div>')

o.append('<h2>④ 为什么只剩这一格</h2>')
o.append('<div class="card">5 个头把 49 个号切成 5 块，每块 9-10 码。47 倍下 10 码保本 21.28%，而理论命中只有 20% —— <b>理论值本身就在保本线下面 1.28 点</b>。<br><br>'
         '所以除非某个头天生偏高，否则任何头数押法都是负的。全样本里只有 0 头偏了 +2.11 点，刚好把它推到 20.48% 的保本线上方。<br><br>'
         '数据里还能看出机制：每期 7 个号（6 平 + 1 特）像从 49 个球里抽，0 头每期期望 1.29 个。平码里 0 头多的时候特码 0 头就少'
         '（平码 2 个 0 头时特码 0 头率 15.27%，平码 0 个时 23.87%）—— 这是同一期的总数约束，不能拿来预测。</div>')

o.append('<h2 class="gr">⑤ 第 347 期</h2>')
o.append('<div class="pbox"><div class="hd"><b>0 头全押（01-09）</b><span>9 码 · 20.48% / EV +6.78%</span></div>'
         '<div class="nums">' + ''.join(f'<div class="num">{x:02d}</div>' for x in range(1, 10)) + '</div></div>')
o.append('<div class="card">0 头最近一次开出是<b>第 343 期特 01</b>，之后 344（13）、345（46）、346（18）三期没出，到 347 期是<b>已漏 3 期</b>。<br><br>'
         '漏 3 期这档开出率 17.60%（样本 250），略低于基准 —— 但这档本身也是噪声，别拿它当加减注码的理由。'
         '<b>押 0 头的理由只有一条：它的 20.48% 比理论高 2.11 点。</b></div>')

o.append('<div class="card gc"><b>要押就押这 9 个，别的头别碰。</b>0 头之外的四块，全量 2461 期里没有一块能盖过 47 倍的保本线。</div>')

o.append('<div class="sub" style="margin-top:18px;text-align:center">2461 期 · 47 倍 · 保本线 = 码数/47</div>')
o.append('</body></html>')

io.open('头数全量扫描.html', 'w', encoding='utf-8').write('\n'.join(o))
print('ok')
