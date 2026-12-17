# -*- coding: utf-8 -*-
import json
tab = json.load(open('tab2.json'))
K = [(46,96.07,-0.86),(45,95.47,0.01),(44,93.66,0.10),(43,91.24,-0.27),(42,90.03,0.75),
     (41,89.12,2.17),(40,87.61,2.95),(39,85.80,3.40),(38,83.69,3.51),(37,81.57,3.62),
     (36,80.97,5.71),(35,80.36,7.92),(34,77.64,7.33),(33,76.13,8.43),(32,74.62,9.60)]
inter_m = [(1,77.42),(2,60.71),(3,54.84),(4,56.67),(5,64.52),(6,70.00),(7,54.84),(8,74.19),(9,70.00),(10,70.97),(11,77.78)]

rows = ''
for m, n, e38, e37, bo in tab:
    cls = ' class="warn"' if bo >= 2 else ''
    rows += f'<tr{cls}><td>{m:02d} 月</td><td>{n}</td><td>{e38}</td><td>{e37}</td><td>{bo}</td></tr>'
rows += f'<tr class="tot"><td>合计</td><td>331</td><td>60</td><td>62</td><td>11</td></tr>'

im = ''
for m, p in inter_m:
    w = p / 85 * 100
    cl = '#f87171' if p < 60 else ('#fbbf24' if p < 70 else '#7dd3fc')
    im += f'<div class="bw"><span class="bl">{m:02d} 月</span><div class="bt"><s style="width:{w:.1f}%;background:{cl}"></s></div><b class="bv">{p:.1f}%</b></div>'

kt = ''
for k, hr, ev in K:
    cls = ' class="hl"' if k in (38, 35, 32) else ''
    tag = ' ← 命中优先' if k == 38 else (' ← 均衡' if k == 35 else (' ← 省钱' if k == 32 else ''))
    kt += f'<tr{cls}><td>{k} 码{tag}</td><td>{hr:.2f}%</td><td class="{"g" if ev>0 else "r"}">{ev:+.2f}%</td><td>{k*100/47:.2f}%</td></tr>'

html = f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>两池互补</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#0b0f14;color:#e6edf3;font:14px/1.65 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:16px 12px 40px;overflow-x:hidden}}
h1{{font-size:18px;margin-bottom:3px}}
.sub{{color:#7d8998;font-size:11.5px;margin-bottom:14px}}
.hero{{background:linear-gradient(140deg,#0d2333,#101720);border:1px solid #1d4a63;border-radius:14px;padding:15px;margin-bottom:10px;text-align:center}}
.hero .v{{font-size:36px;font-weight:800;color:#7dd3fc;line-height:1.1;letter-spacing:-1px}}
.hero .l{{color:#8b97a6;font-size:12px;margin-top:4px}}
.hero .e{{margin-top:8px;font-size:12px;color:#5eead4}}
.g2{{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin:10px 0}}
.bg{{background:#131922;border:1px solid #1e2732;border-radius:11px;padding:11px 9px;text-align:center}}
.bg .v{{font-size:24px;font-weight:800;line-height:1.15}}
.bg .l{{font-size:11px;color:#7d8998;margin-top:3px}}
h2{{font-size:14.5px;margin:21px 0 9px;padding-left:8px;border-left:3px solid #38bdf8;color:#dbeafe}}
h2.gd{{border-left-color:#fbbf24}}
table{{width:100%;border-collapse:collapse;font-size:12.5px;margin:7px 0}}
th,td{{padding:6px 4px;border-bottom:1px solid #1e2732;text-align:right;color:#e6edf3}}
th{{color:#8b97a6;font-weight:500;font-size:11px}}
th:first-child,td:first-child{{text-align:left}}
tr.hl td{{color:#fbbf24;font-weight:700}}
tr.warn td{{color:#f87171}}
tr.tot td{{border-top:1px solid #2a3441;color:#dbeafe;font-weight:600}}
.g{{color:#7dd3fc}}.r{{color:#f87171}}
.card{{background:#131922;border:1px solid #1e2732;border-radius:11px;padding:11px 12px;margin:9px 0;font-size:12.6px;color:#b9c6d4}}
.card b{{color:#e6edf3}}
.wc{{border-left:3px solid #f87171}}
.oc{{border-left:3px solid #7dd3fc}}
.gc{{border-left:3px solid #fbbf24}}
.bw{{display:flex;align-items:center;gap:7px;margin-bottom:5px;font-size:11.5px}}
.bl{{width:50px;color:#9aa7b6;flex:none}}
.bt{{flex:1;height:12px;background:#1a222d;border-radius:6px;position:relative;overflow:hidden}}
.bt s{{position:absolute;left:0;top:0;height:100%;border-radius:6px;display:block}}
.bv{{width:48px;text-align:right;flex:none;font-weight:600}}
.n{{display:inline-block;font-family:ui-monospace,monospace;font-size:12px;padding:2px 6px;border-radius:4px;background:#16202c;color:#f87171;margin:2px 3px 2px 0}}
.kb{{display:flex;gap:6px;margin:9px 0}}
.kb>div{{flex:1;background:#1b1830;border:1px solid #2a2440;border-radius:10px;padding:9px 5px;text-align:center}}
.kb .v{{font-size:19px;font-weight:800}}
.kb .l{{font-size:10px;color:#8b85a0;margin-top:2px}}
</style></head><body>
<h1>你的 38 池 vs 我的 37 池：几乎互补</h1>
<div class="sub">同期 2026-01-01 ~ 11-27，331 期，逐期对齐</div>

<div class="hero">
<div class="v">96.68%</div>
<div class="l">两池并集（均 46.06 码）· 331 期中 320</div>
<div class="e">两池同时漏的只有 11 期 = 3.3%</div>
</div>

<div class="g2">
<div class="bg"><div class="v">81.87%</div><div class="l">你的 38 池 · 38.00 码</div></div>
<div class="bg"><div class="v">81.27%</div><div class="l">我的 37 池 · 36.42 码</div></div>
</div>

<h2 class="gd">先说你关心的 3、4 月</h2>
<table><tr><th>月份</th><th>期数</th><th>38池错</th><th>37池错</th><th>两池都错</th></tr>{rows}</table>
<div class="card wc"><b>7 月你错 9 期，比 3 月和 4 月都多一期</b>——这个你之前说“没超过 8”，实际 7 月是 9 期。<br><br><b>4 月那 8 期，我的 37 池全部命中，两池都错的期数是 0。</b>所以 4 月不是市场异常，是 38 池自己的码表判断失误。<br><br>3 月的 8 期里，7 期被我的池补上，只有第 71 期（特 48）是两池共同盲区。</div>

<h2 class="gd">两池同时漏的 11 期（真盲区）</h2>
<div class="card">{"".join(f'<span class="n">第{p}期 特{sn:02d}</span>' for p, sn in [(24,28),(29,1),(52,38),(71,48),(128,37),(190,16),(200,39),(211,1),(222,26),(274,33),(289,38)])}</div>
<div class="card oc">11/331 = <b>3.3%</b>。两个各 18% 漏率的池，如果互相独立，共同漏率正好是 0.18×0.18 = 3.3% —— <b>实测完全吻合，说明这两套池彼此几乎独立，漏的东西不是同一批号</span>。</b></div>

<h2>并集：46 码只漏 11 期</h2>
<div class="card">两池并起来平均 <b>46.06 码</b>（范围 42~49，重叠只有 28.37 码），命中 <b>320/331 = 96.68%</b>。分月：1 月 93.5%、2 月 96.4%、3 月 96.8%、<b>4 月 100%</b>、7 月 90.3%、<b>6/9/11 月 100%</b>。<br><br>但 47 倍下 46 码的保本线是 <b>96.91%</b>，96.68% 还差 0.23 点 —— <b>全包两池不赚钱，只是确定性极高</b>。</div>

<h2>真正的发现：两池的“交集”比两池本身更值钱</h2>
<div class="kb">
<div><div class="v g">2.34%</div><div class="l">交集码 每码开出</div></div>
<div><div class="v">2.04%</div><div class="l">49 号随机均分</div></div>
<div><div class="v r">1.71%</div><div class="l">单池独有码 每码</div></div>
</div>
<div class="card oc">两池都含的号（平均 <b>28.37 码</b>）命中 <b>220/331 = 66.47%</b>，每码 <b>2.34%</b>，比 49 号均分的 2.04% 高 <b>14.7%</b>，二项检验 <b>p = 0.0016</b>——这是本次核对里唯一统计显著的结构信号。<br><br>相反，只在一边出现的号（17.7 码）每码只有 <b>1.71%</b>，比随机还低。<b>所以“两套算法都说它行”的号是真金，“只有一套说它行”的号是陪跑。</b></div>

<h2>交集 28 码的逐月表现</h2>
{im}
<div class="card wc">交集 28 码全年 66.47%，47 倍下 <b>EV +10.1%</b>，但月与月之间从 54.8% 到 77.8%，<b>差 23 个点</b>。连错 74 段：连 1 期 49 次、连 2 期 15 次、连 3 期 8 次、连 4 期 2 次，最长 4。<b>EV 很高，但波动大，要扛得住连错。</b></div>

<h2 class="gd">按“两池共识度”重排码，各档实测</h2>
<div class="sub" style="margin:0 0 6px">排序规则：两池都含的号排前面，只一池含的排后面，同档内不再细分</div>
<table><tr><th>码数</th><th>命中率</th><th>47倍EV</th><th>保本线</th></tr>{kt}</table>
<div class="card gc"><b>38 码共识版：83.69%，EV +3.51%</b>——同样 38 码，比单用你的池（81.87% / +1.26%）多 1.8 点命中、EV 多 2.25 点。<br><br><b>35 码：80.36%，EV +7.92%</b>。<b>32 码：74.62%，EV +9.60%</b>——比单池 34 码（75.83% / +4.83%）少 2 码、EV 高 4.8 点。<br><br>46 码以上开始亏（保本 96.91%），44 码以下才真正转正。</div>

<h2>结论</h2>
<div class="card oc">1. <b>3、4 月不是市场异常。</b>4 月你错 8 期，我的池全中；3 月你错 8 期，7 期被补。全年真正两池都漏的只有 11 期。<br><br>2. <b>7 月才是你最差的一月（9 期）</b>，而且 7 月有 3 期是共同盲区。<br><br>3. <b>单池没有优化空间，两池的“共识”有。</b>交集码每码 2.34% vs 独有码 1.71%，这个差是 p=0.0016 的真实信号，不是噪声。<br><br>4. <b>可落地三档</b>：38 码共识（83.69% / +3.51%，稳）、35 码（80.36% / +7.92%）、32 码（74.62% / +9.60%，省）。</div>

<div class="card wc"><b>下期（第 347 期，12-13）还算不出来：</b>你这份 HIST 只到第 331 期（11-27），缺 11-28 ~ 12-12 共 15 期。要出当期的共识码，需要你把 export_pools.py 重跑一次、生成到最新一期的 38 码表再发我。有了当期两个池的码，交集按上面规则一算就能出。</div>

<div class="sub" style="margin-top:20px;text-align:center">331 期逐期对齐 · 共同盲区 11 期 · 交集每码 2.34% p=0.0016 · 32 码 EV +9.60%</div>
</body></html>'''
open('两池互补.html', 'w', encoding='utf-8').write(html)
print('ok', len(html))
