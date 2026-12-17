# -*- coding: utf-8 -*-
import json, io
from collections import defaultdict

calc = json.load(open('pools_calc.json'))
D = {r['p']: r for r in json.load(io.open('final9.json', encoding='utf-8'))['recs']}
B = {r['p']: r for r in calc['periods']}
ps = sorted(p for p in B if p in D)

rows = []
for p in ps:
    b = B[p]; sp = b['sp']
    ov = set(b['pool']) & set(D[p]['c'])
    rows.append([p, b['d'], sp, len(ov), 1 if sp in ov else 0])

n = len(rows); hit = sum(r[4] for r in rows)
codes = sum(r[3] for r in rows)
hr = hit / n * 100
per = hit / codes * 100
ev = hr * 47 / (codes / n) - 100

json.dump({'rows': rows, 'n': n, 'hit': hit, 'codes': codes}, open('inter_rows.json', 'w'))

buck = defaultdict(lambda: [0, 0, 0])
for r in rows:
    k = r[3]; buck[k][0] += 1; buck[k][1] += r[4]; buck[k][2] += k

# 连错
mx = 0; cur = 0; tail = 0; dist = []
for i, r in enumerate(rows):
    if r[4] == 0:
        cur += 1; mx = max(mx, cur)
        if i == len(rows) - 1: tail = cur
    else:
        if cur: dist.append(cur)
        cur = 0
if cur and (not dist or rows[-1][4] == 1):
    pass

mons = defaultdict(lambda: [0, 0])
for r in rows:
    m = int(r[1][:2]); mons[m][0] += 1; mons[m][1] += r[4]

STYLE = """<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0f14;color:#e6edf3;font:14px/1.65 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:16px 12px 40px;overflow-x:hidden}
h1{font-size:18px;margin-bottom:3px}
.sub{color:#7d8998;font-size:11.5px;margin-bottom:14px}
.hero{background:linear-gradient(140deg,#0d2333,#101720);border:1px solid #1d4a63;border-radius:14px;padding:15px;margin-bottom:10px;text-align:center}
.hero .v{font-size:36px;font-weight:800;color:#7dd3fc;line-height:1.1;letter-spacing:-1px}
.hero .l{color:#8b97a6;font-size:12px;margin-top:4px}
.hero .e{margin-top:8px;font-size:12px;color:#5eead4}
h2{font-size:14.5px;margin:21px 0 9px;padding-left:8px;border-left:3px solid #38bdf8;color:#dbeafe}
h2.gd{border-left-color:#fbbf24}
table{width:100%;border-collapse:collapse;font-size:12.5px;margin:7px 0}
th,td{padding:6px 4px;border-bottom:1px solid #1e2732;text-align:right;color:#e6edf3}
th{color:#8b97a6;font-weight:500;font-size:11px}
th:first-child,td:first-child{text-align:left}
tr.tot td{border-top:1px solid #2a3441;color:#dbeafe;font-weight:600}
.card{background:#131922;border:1px solid #1e2732;border-radius:11px;padding:11px 12px;margin:9px 0;font-size:12.6px;color:#b9c6d4}
.card b{color:#e6edf3}
.wc{border-left:3px solid #f87171}
.oc{border-left:3px solid #7dd3fc}
.gc{border-left:3px solid #fbbf24}
.bw{display:flex;align-items:center;gap:7px;margin-bottom:4px;font-size:11.5px}
.bl{width:42px;color:#9aa7b6;flex:none}
.bt{flex:1;height:11px;background:#1a222d;border-radius:6px;position:relative;overflow:hidden}
.bt s{position:absolute;left:0;top:0;height:100%;border-radius:6px;display:block}
.bv{width:52px;text-align:right;flex:none;font-weight:600}
.dt{width:100%;border-collapse:collapse;font-size:12px;font-family:ui-monospace,monospace}
.dt th{font-size:10.5px;padding:5px 3px}
.dt td{padding:5px 3px;border-bottom:1px solid #151c26}
.dt .miss td{background:#1d1318;color:#f87171}
.dt .ok td{color:#8b97a6}
.dt .ok td.h{color:#5eead4;font-weight:700}
.dt .miss td.h{color:#f87171;font-weight:700}
.stick{position:sticky;top:0;background:#0b0f14;z-index:2}
</style>"""

out = []
out.append('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">')
out.append('<meta name="viewport" content="width=device-width,initial-scale=1">')
out.append('<title>交集逐期命中</title>')
out.append(STYLE + '</head><body>')

out.append('<h1>交集逐期命中明细</h1>')
out.append(f'<div class="sub">两池交集号 · 2026-01-01 ~ 12-12 · {n} 期逐期实测</div>')

out.append(f'''<div class="hero"><div class="v">{hr:.2f}%</div>
<div class="l">交集命中 {hit}/{n} · 平均交集 {codes / n:.2f} 码</div>
<div class="e">每码 {per:.2f}% · 47 倍下 EV {ev:+.2f}%</div></div>''')

# 分档表
out.append('<h2>交集码数越多，命中率越高（线性）</h2>')
rs = []
for k in sorted(buck):
    t, h, c = buck[k]
    rs.append(f'<tr><td>{k} 码</td><td>{t}</td><td>{h}</td><td>{h * 100 / t:.1f}%</td><td>{h * 100 / c:.2f}%</td></tr>')
out.append(f'''<table><tr><th>交集码数</th><th>期数</th><th>命中</th><th>命中率</th><th>每码</th></tr>{''.join(rs)}</table>''')

# 分月
out.append('<h2>分月命中率</h2>')
bars = []
for m in range(1, 13):
    if m not in mons: continue
    t, h = mons[m]
    r = h * 100 / t
    w = r / 100 * 100
    col = '#5eead4' if r >= 66 else ('#fbbf24' if r >= 55 else '#f87171')
    bars.append(f'<div class="bw"><div class="bl">{m:02d}月</div><div class="bt"><s style="width:{w:.0f}%;background:{col}"></s></div><div class="bv" style="color:{col}">{r:.1f}%</div></div>')
out.append(''.join(bars))

# 连错
out.append(f'''<div class="card wc">最长连错 <b>{mx} 期</b>，连错段共 <b>{len(dist)}</b> 次（连1 {dist.count(1)}、连2 {dist.count(2)}、连3 {dist.count(3)}、连4 {dist.count(4)}）。最近一期（第 346 期）{'处于连错第 ' + str(tail) + ' 期' if tail else '命中'}。</div>''')

# 明细
out.append('<h2 class="gd">逐期明细（未命中标红）</h2>')
dr = []
for p, d, sp, ov, ok in rows:
    cls = 'ok' if ok else 'miss'
    dr.append(f'<tr class="{cls}"><td>{p}</td><td>{d}</td><td class="h">{sp:02d}</td><td>{ov}</td><td class="h">{"中" if ok else "未"}</td></tr>')
out.append(f'''<table class="dt"><tr class="stick"><th>期</th><th>日期</th><th>特</th><th>交集</th><th>结果</th></tr>{''.join(dr)}</table>''')

out.append('<div class="sub" style="margin-top:20px;text-align:center">交集 = 你的 38 池 ∩ 我的 37 池 · 每期取当期的交集，不含任何补号</div>')
out.append('</body></html>')

io.open('交集逐期命中.html', 'w', encoding='utf-8').write('\n'.join(out))
print('ok', len('\n'.join(out)), 'mx', mx, 'dist', {k: dist.count(k) for k in (1, 2, 3, 4)}, 'tail', tail)
