import json
d = json.load(open('code_stat.json'))
NM = ['01-05','06-09','10-14','15-19','20-24','25-29','30-34','35-39','40-44','45-49']
base = d['base']
codes = d['codes']
segs = d['seg']
def cls(r):
    if r is None: return 'na'
    return 'cold' if r < base - 0.3 else ('hot' if r > base + 0.3 else '')
def fmt(v):
    return '—' if v is None else f'{v:.2f}'
def dev(v):
    return '—' if v is None else f'{v-base:+.2f}'
rows = []
for c in sorted(codes, key=lambda x: (x['r'] if x['r'] else 9)):
    r = c['r']
    rows.append(
        f"<tr class='{cls(r)}'><td class='num'>{c['c']:02d}</td><td>{NM[c['seg']]}</td>"
        f"<td>{c['n0']}</td><td>{c['m0']}</td><td>{fmt(c['r0'])}</td>"
        f"<td>{c['n1']}</td><td>{c['m1']}</td><td>{fmt(c['r1'])}</td>"
        f"<td>{c['n']}</td><td>{c['m']}</td><td class='b'>{fmt(r)}</td><td class='b'>{dev(r)}</td></tr>")
segrows = []
for s in segs:
    exp = 100 * s['w'] / 49
    act = 100 * s['open'] / d['n']
    k = 'cold' if act < exp - 0.3 else ('hot' if act > exp + 0.3 else '')
    segrows.append(f"<tr class='{k}'><td>{NM[s['i']]}</td><td>{s['w']}</td><td>{s['n']}</td>"
                   f"<td>{s['open']}</td><td class='b'>{act:.2f}%</td><td>{exp:.2f}%</td>"
                   f"<td class='b'>{act-exp:+.2f}</td></tr>")
cur = [(2,0),(3,0),(5,0),(8,1),(9,1),(11,2),(12,2),(13,2),(16,3),(17,3),(19,3),(32,6),(41,8)]
cnt = {}
for c,s in cur: cnt[s] = cnt.get(s,0)+1
currows = []
for i in range(10):
    n = cnt.get(i,0)
    if n == 0:
        currows.append(f"<tr class='cold'><td>{NM[i]}</td><td>0</td><td class='b'>空</td></tr>")
    else:
        currows.append(f"<tr><td>{NM[i]}</td><td>{n}</td><td class='b'>有码</td></tr>")
B = '<br>'
html = f"""<!doctype html><html lang=zh><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>码级冷暖表</title><style>
body{{background:#0f1115;color:#c9d1d9;font:14px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;margin:0;padding:16px}}
h1{{font-size:19px;color:#e6edf3;margin:0 0 4px}} h2{{font-size:15px;color:#7ee787;margin:26px 0 8px;border-left:3px solid #2ea043;padding-left:8px}}
.sub{{color:#8b949e;font-size:12px;margin-bottom:16px}}
.kpi{{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin:14px 0}}
.k{{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:10px 12px}}
.k span{{display:block;color:#8b949e;font-size:11px}} .k b{{font-size:19px;color:#58a6ff}}
table{{width:100%;border-collapse:collapse;font-size:12px;background:#161b22;border-radius:8px;overflow:hidden}}
th{{background:#1c2128;color:#e6edf3;font-weight:600;padding:7px 6px;text-align:left;font-size:11px}}
td{{padding:6px;border-top:1px solid #21262d;color:#c9d1d9}}
td.b{{color:#e6edf3;font-weight:600}} td.num{{color:#58a6ff;font-weight:700}}
tr.hot td{{background:#0d2818}} tr.hot td.b{{color:#7ee787}}
tr.cold td{{background:#2a0f12}} tr.cold td.b{{color:#ff7b72}}
tr.na td{{opacity:.55}}
.note{{background:#161b22;border:1px solid #21262d;border-left:3px solid #d29922;border-radius:8px;padding:11px 13px;color:#c9d1d9;font-size:12.5px;margin-top:14px}}
.note b{{color:#e3b341}}
</style></head><body>
<h1>码级冷暖表 · 澳彩特码</h1>
<div class=sub>{d['n']} 期（训练 {d['cut']} 期 / 验证 {d['n']-d['cut']} 期）· 每码期望 {base:.2f}%</div>
<div class=kpi>
<div class=k><span>13 码命中</span><b>43.48%</b></div>
<div class=k><span>最热段</span><b>01-05 · 11.73%</b></div>
<div class=k><span>最冷段</span><b>30-34 · 9.05%</b></div>
<div class=k><span>最强冷码</span><b>28 · 0.79%</b></div>
</div>
<h2>一、十个段的真实开出率</h2>
<table><tr><th>段</th><th>码宽</th><th>被选码次</th><th>开出</th><th>实际占比</th><th>期望</th><th>偏差</th></tr>
{''.join(segrows)}</table>
<h2>二、49 个码的冷暖（训练 / 验证两段对照）</h2>
<table><tr><th>码</th><th>段</th><th>训练选</th><th>中</th><th>训练%</th><th>验选</th><th>中</th><th>验证%</th><th>总选</th><th>总中</th><th>合计%</th><th>偏差</th></tr>
{''.join(rows)}</table>
<h2>三、当前 13 码落在哪些段</h2>
<table><tr><th>段</th><th>码数</th><th>状态</th></tr>{''.join(currows)}</table>
<div class=note><b>怎么读这张表：</b>单码每次被选中，开出概率固定 1/49≈2.04%。合计偏差 −0.6 以上的（<b>28 / 12 / 32 / 38</b>）是两段都偏冷的码；
偏差在 −0.3 以内的一律是噪声，不要当冷码。<br>
<b>要不要剔：</b>剔 1 个码只影响约 14% 的期数×0.6pt，折算到总命中不到 0.1pt——测不出来，实测剔 1~5 码净额 −30 到 +14。
<b>要补 20-29 吗：</b>实测补 20-29 的四种配比，净额分别 −44 / −314 / −298，全不如不补；因为 20-24 真实 10.43%、25-29 只有 9.18%，而 01-05 有 11.73%。</div>
</body></html>"""
open('码级冷暖.html','w').write(html)
print('ok', len(html), '字节')
