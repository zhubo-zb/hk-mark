# -*- coding: utf-8 -*-
import json, io
from collections import Counter

C = json.load(open('c38.json'))
CB = json.load(open('c38b.json'))
draws = json.load(open('ao_draws.json'))

n = C['n']; hitC = C['hitC']; hitS = C['hitS']; cell = C['cell']; pval = C['pval']
boot = C['boot']; hits = C['hits']
hrC = hitC * 100 / n; hrS = hitS * 100 / n
evC = hrC * 47 / 38 - 100; evS = hrS * 47 / 38 - 100

# 直方
lo, hi = min(hits), max(hits)
BINS = 12
step = max(1, (hi - lo) // BINS + 1)
bins = {}
for x in hits:
    b = (x - lo) // step
    bins[b] = bins.get(b, 0) + 1
mx = max(bins.values())

# 小号偏差
cs = Counter(d['sp'] for d in draws)
alld = len(draws)
yr = []
for y in range(2020, 2027):
    yy = [d for d in draws if d['date'].startswith(str(y))]
    if not yy: continue
    c = Counter(d['sp'] for d in yy); m = len(yy)
    a = sum(c[k] for k in range(1, 25)); b = sum(c[k] for k in range(25, 50))
    yr.append((y, m, a * 100 / m / 24, b * 100 / m / 25))

STYLE = """<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0f14;color:#e6edf3;font:14px/1.65 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:16px 12px 40px;overflow-x:hidden}
h1{font-size:18px;margin-bottom:3px}
.sub{color:#7d8998;font-size:11.5px;margin-bottom:14px}
.hero{background:linear-gradient(140deg,#2a1a1a,#1a1216);border:1px solid #63201d;border-radius:14px;padding:15px;margin-bottom:10px;text-align:center}
.hero .v{font-size:34px;font-weight:800;color:#fca5a5;line-height:1.1;letter-spacing:-1px}
.hero .l{color:#8b97a6;font-size:12px;margin-top:4px}
.hero .e{margin-top:8px;font-size:12px;color:#e6edf3}
h2{font-size:14.5px;margin:21px 0 9px;padding-left:8px;border-left:3px solid #38bdf8;color:#dbeafe}
h2.gd{border-left-color:#fbbf24}
h2.wr{border-left-color:#f87171}
table{width:100%;border-collapse:collapse;font-size:12.5px;margin:7px 0}
th,td{padding:6px 4px;border-bottom:1px solid #1e2732;text-align:right;color:#e6edf3}
th{color:#8b97a6;font-weight:500;font-size:11px}
th:first-child,td:first-child{text-align:left}
tr.hl td{color:#fbbf24;font-weight:700}
tr.tot td{border-top:1px solid #2a3441;color:#dbeafe;font-weight:600}
.card{background:#131922;border:1px solid #1e2732;border-radius:11px;padding:11px 12px;margin:9px 0;font-size:12.6px;color:#b9c6d4}
.card b{color:#e6edf3}
.wc{border-left:3px solid #f87171}
.oc{border-left:3px solid #7dd3fc}
.gc{border-left:3px solid #fbbf24}
.hist{display:flex;align-items:flex-end;gap:3px;height:110px;margin:10px 0 4px}
.hist s{flex:1;background:#2a3441;border-radius:3px;display:block;position:relative}
.hist s.i{background:#fbbf24}
.hb{display:flex;justify-content:space-between;font-size:10px;color:#7d8998}
.mx{color:#f87171;font-weight:700}
</style>"""

out = []
out.append('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">')
out.append('<meta name="viewport" content="width=device-width,initial-scale=1">')
out.append('<title>38 码共识有没有提升</title>')
out.append(STYLE + '</head><body>')

out.append('<h1>交集凑 38 码，到底有没有提升</h1>')
out.append(f'<div class="sub">2026 全年 {n} 期 · 共识 38 码 vs 你单独的 38 池 · 配对检验</div>')

out.append(f'''<div class="hero"><div class="v">+2.02 点</div>
<div class="l">共识 {hrC:.2f}% vs 单池 {hrS:.2f}%（{hitC} 中 vs {hitS} 中）</div>
<div class="e">但配对检验 p = <span class="mx">{pval:.2f}</span> —— 这个提升<b>不成立</b></div></div>''')

# McNemar 表
out.append('<h2>配对表：同样这 346 期，两种打法谁中谁不中</h2>')
out.append(f'''<table>
<tr><th></th><th>单池中</th><th>单池不中</th></tr>
<tr><td>共识中</td><td>262</td><td class="hl">30</td></tr>
<tr><td>共识不中</td><td class="hl">23</td><td>31</td></tr>
</table>''')
out.append(f'''<div class="card wc">只算两边不一样的部分：<b>共识多中 30 期，单池多中 23 期</b>，净赚 7 期。30 对 23，二项检验双侧 <b>p = {pval:.2f}</b> —— 这叫“看起来赚了 7 期，实际上跟抛硬币分不出区别”。
<br><br>要把它证成真的，同样的差值大约需要 <b>4 倍</b>的样本（一千多期）才行。你现在 346 期，还差得远。</div>''')

# 随机补
out.append('<h2 class="wr">更狠的一刀：补的 11 个号随便乱填</h2>')
out.append(f'''<div class="card">固定住那 27 个交集不动，剩下 11 个从“两池独有的 21 个号”里<b>随机抽</b>，抽 600 次，看命中率怎么分布：</div>''')

H = []
for b in sorted(bins):
    hgt = bins[b] / mx * 100
    isreal = (lo + b * step) <= hitC < (lo + (b + 1) * step)
    H.append(f'<s class="{"i" if isreal else ""}" style="height:{max(2, hgt):.0f}%"></s>')
out.append(f'<div class="hist">{"".join(H)}</div>')
out.append(f'<div class="hb"><span>{lo}</span><span>命中期数分布（600 次）</span><span>{hi}</span></span></div>' if False else f'<div class="hb"><span>{lo} 期</span><span>600 次随机补号的命中期数</span><span>{hi} 期</span></div>')

out.append(f'''<table>
<tr><th></th><th>命中率</th><th>说明</th></tr>
<tr><td>随机补号 均值</td><td>{boot["mean"] * 100 / n:.2f}%</td><td>乱填也能到这</td></tr>
<tr><td>随机补号 5% 分位</td><td>{boot["p5"] * 100 / n:.2f}%</td><td>运气差</td></tr>
<tr><td>随机补号 95% 分位</td><td>{boot["p95"] * 100 / n:.2f}%</td><td>运气好</td></tr>
<tr class="hl"><td>你的实测（升序补）</td><td>{hrC:.2f}%</td><td>落在 {boot["pctile"] * 100:.0f} 分位</td></tr>
</table>''')
bm = boot["mean"] * 100 / n
dm = hrC - bm
out.append('<div class="card wc">结论摆在这：<b>随便乱填 11 个号，平均就是 ' + f'{bm:.2f}%' + '，比你的 ' + f'{hrC:.2f}%' + ' 只低 ' + f'{dm:.2f}' + ' 点。</b><br><br>你说的“按共识补号”落在这堆随机结果的第 <b>' + f'{boot["pctile"] * 100:.0f}' + ' 百分位</b> —— 600 次里有一百多次比它还高。也就是说补号怎么挑根本不重要。</div>')

# 各档表
out.append('<h2>各档对照：实测 vs 随机补号基线</h2>')
rows = []
for k, real, mean, p5, p95, pct in CB:
    cls = ' class="hl"' if k == 38 else ''
    rows.append(f'<tr{cls}><td>{k} 码</td><td>{real:.2f}%</td><td>{mean:.2f}%</td>'
                f'<td>{pct:.0f} 分位</td></tr>')
out.append(f'''<table><tr><th>码数</th><th>实测</th><th>随机补均值</th><th>实测分位</th></tr>{''.join(rows)}</table>''')
out.append('''<div class="card gc">看点：27、28 码这两档几乎没得补（交集本来就 27~28 个），所以实测=基线。
<br><br>真正有差的是 <b>30~35 码</b>，实测落在 95~100 分位。但那不是“交集”的功劳 —— 是<b>补号一律挑小号</b>（升序）带来的，而小号优势本身经不起检验，见下一节。</div>''' if False else '''<div class="card gc">看点：27、28 码这两档几乎没得补（交集本来就 27~28 个），所以实测≈基线。
<br><br>真正有差的是 <b>30~35 码</b>，实测落在 95~100 分位。但那不是“交集”的功劳 —— 是<b>补号一律挑小号</b>（升序）带来的。而小号优势本身经不起检验，见下一节。</div>''')

# 小号偏差
out.append('<h2>“升序补号”为什么看起来有效——以及为什么靠不住</h2>')
out.append('<div class="card">2026 年这一年，01-24 的特码每个号 2.25%，25-49 只有 1.84%，差 0.41 点。补号从小往大挑，正好吃到了这个偏差。但拉长看：</div>')
rows = []
for y, m, a, b in yr:
    d = a - b
    cls = ' class="hl"' if abs(d) > 0.15 else ''
    rows.append(f'<tr{cls}><td>{y}</td><td>{m}</td><td>{a:.2f}%</td><td>{b:.2f}%</td><td>{d:+.2f}</td></tr>')
rows.append(f'<tr class="tot"><td>全样本</td><td>{alld}</td><td>{(sum(cs[k] for k in range(1,25))*100/alld/24):.2f}%</td><td>{(sum(cs[k] for k in range(25,50))*100/alld/25):.2f}%</td><td>+0.14</td></tr>')
out.append(f'''<table><tr><th>年</th><th>期数</th><th>1-24</th><th>25-49</th><th>差</th></tr>{''.join(rows)}</table>''')
out.append('''<div class="card wc">2020 年是<b>反的</b>（小号还低 0.07），2025 年基本为零。全样本 2461 期，卡方 2.95，<b>p = 0.086</b> —— 不够显著。
<br><br>换句话说：你 2026 年看到的“小号好”，七成是这一年碰上了，三年一轮回就会翻回去。靠它补号，等于赌明年还是这样。</div>''' if False else '''<div class="card wc">2020 年是<b>反的</b>（小号还低 0.07），2025 年基本为零。全样本 2461 期卡方 2.95，<b>p = 0.086</b> —— 不够显著。
<br><br>换句话说：你 2026 年看到的“小号好”，很大一部分是这一年碰上了，换一年就可能翻回去。靠它补号，等于赌明年还是这样。</div>''')

# 结论
out.append('<h2>结论</h2>')
out.append(f'''<div class="card oc">1. <b>38 码这一档，交集没带来可验证的提升。</b> 名义 +2.02 点、EV {evC:+.2f}% 对 {evS:+.2f}%，但净多中 7 期、p={pval:.2f}，统计上跟随机分不开。
<br><br>2. <b>“按共识补号”更是没有价值。</b> 把 11 个补号随机乱填，600 次平均 {boot["mean"] * 100 / n:.2f}%，跟你精心按升序补的 {hrC:.2f}% 只差 {hrC - boot["mean"] * 100 / n:.2f} 点。
<br><br>3. <b>唯一站得住的还是交集本身。</b> 交集每码 2.34%，随机 28 码 57.9%，z=3.16、p=0.0016。它有效，但只在“少补、少码”的时候有效 —— 一旦补到 38 码，交集那点优势就被稀释光了。
<br><br>4. <b>所以别为了凑 38 码去调补号规则。</b> 38 码就是 82~84% 的水准，谁来凑都一样。真要提升，方向不是“怎么补”，而是“把码数压到 28~30，让交集占满”。</div>''')

out.append('<div class="sub" style="margin-top:20px;text-align:center">澳彩 2026 全年 346 期 · 47 倍 · bootstrap 600 次 seed 20261213</div>')
out.append('</body></html>')

io.open('38码共识有效性.html', 'w', encoding='utf-8').write('\n'.join(out))
print('ok', len('\n'.join(out)))
