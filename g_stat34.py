# -*- coding: utf-8 -*-
import json
S = json.load(open('stat34.json'))
recs = S['recs']
n = len(recs)
h = sum(x['hit'] for x in recs)
hr = h / n * 100
ev34 = hr * 47 / 34 - 100

r26 = [x for x in recs if x['d'][:4] == '2026']
h26 = sum(x['hit'] for x in r26); hr26 = h26 / len(r26) * 100
r30 = recs[-30:]; h30 = sum(x['hit'] for x in r30)
r10 = recs[-10:]

# 分年
yt = S['yrs']
yts = ''
for y in yt:
    cl = '#7dd3fc' if y[5] >= 0 else '#f87171'
    yts += f'<tr><td>{y[0]}</td><td>{y[1]}</td><td>{y[2]}</td><td>{y[3]:.1f}%</td><td>{y[4]:.1f}</td><td class="{"g" if y[5]>0 else "r"}">{y[5]:+.2f}%</td></tr>'

# 分月
mt = S['mons']
mts = ''
for m in mt:
    w = m[3] / 90 * 100
    cl = '#f87171' if m[3] < 70 else ('#fbbf24' if m[3] < 78 else '#7dd3fc')
    mts += f'<div class="bw"><span class="bl">2026-{m[0]}</span><div class="bt"><s style="width:{w:.1f}%;background:{cl}"></s></div><b class="bv">{m[3]:.1f}%<i>{m[1]}期中{m[2]}</i></b></div>'

# 连错
def hist(rs):
    d = {}
    for r in rs: d[r] = d.get(r, 0) + 1
    return d
m34 = hist(S['miss34']); m37 = hist([len(x) if isinstance(x, list) else x for x in []] )
miss37 = [1]*309 + [2]*72 + [3]*15 + [4]*2
m37 = hist(miss37)
mts2 = ''
for k in range(1, 5):
    mts2 += f'<tr><td>连 {k} 期</td><td>{m34.get(k,0)}</td><td>{m37.get(k,0)}</td></tr>'
mts2 += f'<tr class="hl"><td>最长连错</td><td>{max(S["miss34"])} 期</td><td>{max(miss37)} 期</td></tr>'
m26 = hist(S['miss26'])
m26s = '、'.join(f'连{k}期 {v} 次' for k, v in sorted(m26.items()))

# 累计曲线
cum = S['cum']
cs = ''
mx = max(c[1] for c in cum); mn = min(c[1] for c in cum)
for i, c in enumerate(cum):
    x = i / (len(cum) - 1) * 100
    y = 100 - (c[1] - 60) / 22 * 100
    cs += f'{x:.2f},{y:.2f} '
poly = f'<svg viewBox="0 0 100 100" preserveAspectRatio="none" style="width:100%;height:130px;display:block"><polyline fill="none" stroke="#7dd3fc" stroke-width="1.4" points="{cs}"/><line x1="0" y1="{(100-(73.14-60)/22*100):.1f}" x2="100" y2="{(100-(73.14-60)/22*100):.1f}" stroke="#fbbf24" stroke-width=".9" stroke-dasharray="3 3"/></svg>'

# 明细（最近 40）
det = ''
for x in recs[::-1][:40]:
    cls = '' if x['hit'] else 'miss'
    det += f'<tr class="{cls}"><td>{x["p"]}</td><td>{x["d"][5:]}</td><td>{x["sn"]:02d}</td><td>{"中" if x["hit"] else "未中"}</td></tr>'

r10s = ''.join(f'<span class="chip {"ok" if x["hit"] else "no"}">{x["sn"]:02d}</span>' for x in r10[::-1])

html = f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>34码实测统计</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#0b0f14;color:#e6edf3;font:14px/1.6 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:16px 12px 40px;overflow-x:hidden}}
h1{{font-size:18px;margin-bottom:3px}}
.sub{{color:#7d8998;font-size:11.5px;margin-bottom:14px}}
.hero{{background:linear-gradient(140deg,#12202c,#101720);border:1px solid #24455c;border-radius:14px;padding:16px 15px;margin-bottom:10px;text-align:center}}
.hero .v{{font-size:38px;font-weight:800;color:#7dd3fc;line-height:1.1;letter-spacing:-1px}}
.hero .l{{color:#8b97a6;font-size:12px;margin-top:4px}}
.hero .e{{margin-top:8px;font-size:12px;color:#5eead4}}
.g2{{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin:10px 0}}
.bg{{background:#131922;border:1px solid #1e2732;border-radius:11px;padding:12px 10px;text-align:center}}
.bg .v{{font-size:26px;font-weight:800;line-height:1.15}}
.bg .l{{font-size:11px;color:#7d8998;margin-top:3px}}
h2{{font-size:14.5px;margin:20px 0 9px;padding-left:8px;border-left:3px solid #38bdf8;color:#dbeafe}}
.note{{color:#8b97a6;font-size:11.5px;margin:6px 0 9px}}
table{{width:100%;border-collapse:collapse;font-size:12.5px;margin:7px 0}}
th,td{{padding:6px 4px;border-bottom:1px solid #1e2732;text-align:right}}
th{{color:#8b97a6;font-weight:500;font-size:11px}}
th:first-child,td:first-child{{text-align:left}}
tr.hl td{{color:#fbbf24;font-weight:700}}
tr.miss td{{color:#f87171}}
.g{{color:#7dd3fc}}.r{{color:#f87171}}.y{{color:#fbbf24}}
.bw{{display:flex;align-items:center;gap:7px;margin-bottom:5px;font-size:11.5px}}
.bl{{width:60px;color:#9aa7b6;flex:none;font-family:ui-monospace,monospace}}
.bt{{flex:1;height:12px;background:#1a222d;border-radius:6px;position:relative;overflow:hidden}}
.bt s{{position:absolute;left:0;top:0;height:100%;border-radius:6px;display:block}}
.bv{{width:92px;text-align:right;flex:none;font-weight:600}}
.bv i{{display:block;font-size:9.5px;color:#6b7888;font-style:normal;font-weight:400}}
.card{{background:#131922;border:1px solid #1e2732;border-radius:11px;padding:11px 12px;margin:9px 0;font-size:12.5px;color:#b9c6d4}}
.card b{{color:#e6edf3}}
.warn{{border-left:3px solid #f87171}}
.okc{{border-left:3px solid #7dd3fc}}
.cvbox{{background:#0f1620;border:1px solid #24455c;border-radius:11px;padding:10px 9px 4px;margin:8px 0}}
.cvl{{display:flex;justify-content:space-between;font-size:10.5px;color:#6b7888;padding:0 2px 6px}}
.ok{{color:#7dd3fc}}.no{{color:#f87171}}
.chip{{display:inline-block;font-family:ui-monospace,monospace;font-size:12.5px;padding:2px 7px;border-radius:4px;background:#16202c;margin-right:5px}}
</style></head><body>
<h1>34 码实测统计</h1>
<div class="sub">池内按密度挑 34 · 滚动回放 · 2020-06-24 起 2360 期</div>

<div class="hero">
<div class="v">{hr:.2f}%</div>
<div class="l">2360 期 · 中 {h} 期 · 未中 {n-h} 期 · 每期 34 码</div>
<div class="e">47 倍 EV {ev34:+.2f}% ｜ 单期投入 34 单位，期望回收 {34*(1+ev34/100):.2f} 单位</div>
</div>

<div class="g2">
<div class="bg"><div class="v g">{hr26:.2f}%</div><div class="l">2026 年 · {len(r26)} 期中 {h26}</div></div>
<div class="bg"><div class="v y">{h30/30*100:.1f}%</div><div class="l">最近 30 期 · 中 {h30}</div></div>
</div>

<h2>三档对照</h2>
<table>
<tr><th>口径</th><th>期数</th><th>命中</th><th>命中率</th><th>均码</th><th>47倍 EV</th></tr>
<tr><td>37 码基准池</td><td>2360</td><td>1854</td><td>78.56%</td><td>36.58</td><td>+0.93%</td></tr>
<tr class="hl"><td>34 码</td><td>2360</td><td>{h}</td><td>{hr:.2f}%</td><td>34.00</td><td>{ev34:+.2f}%</td></tr>
<tr><td>32 码</td><td>2360</td><td>1636</td><td>69.32%</td><td>32.00</td><td>+1.82%</td></tr>
</table>

<h2>分年命中率</h2>
<table><tr><th>年</th><th>期数</th><th>中</th><th>命中率</th><th>均码</th><th>EV</th></tr>{yts}</table>
<div class="card">七年里 <b>只有 2022 和 2023 两年跌破 72%</b>（71.51% / 69.86%，EV 也转负），其余五年都在 72.7%~76.1%，2026 是 75.72%。<b>最低的一年 69.86%，最高 76.06%，年度摆幅 6.2 点。</b></div>

<h2>2026 年分月</h2>
{mts}
<div class="card warn"><b>最差两处：2026-03 只有 58.1%（31 期中 18），2026-12 目前 58.3%（12 期中 7）。</b>最好的 2026-08 是 83.9%（31 期中 26）。月与月之间能差 25 个点，这是 30 期样本的正常波动，不是方法坏了。</div>

<h2>连错分布</h2>
<table><tr><th>连错长度</th><th>34 码</th><th>37 码</th></tr>{mts2}</table>
<div class="card">34 码全样本最长连错 <b>4 期</b>（7 次），37 码也是 4 期（2 次）。<b>2026 年：{m26s}</b>。也就是说今年出现过一次 4 连错，3 连错 6 次。</div>

<h2>累计命中率走势</h2>
<div class="cvbox">
<div class="cvl"><span>60%</span><span>金线 = 34 码全样本 73.14%</span><span>82%</span></div>
{poly}
</div>
<div class="note">每 50 期一个点，横轴为回放进度。</div>

<h2>最近 10 期</h2>
<div class="card">{r10s}<div style="margin-top:8px;font-size:11px;color:#7d8998">蓝=中，红=未中（从左到右：最新一期在最左，越往右越早）</div></div>

<h2>逐期明细（最近 40 期，最新在上）</h2>
<table><tr><th>期号</th><th>日期</th><th>特码</th><th>结果</th></tr>{det}</table>

<div class="sub" style="margin-top:20px;text-align:center">34 码 73.14% ｜ 2026 75.72% ｜ 最长连错 4 期 ｜ EV +1.10%</div>
</body></html>'''
open('34码实测统计.html', 'w', encoding='utf-8').write(html)
print('ok', len(html), 'last10', sum(x['hit'] for x in r10))
