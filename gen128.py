import json
from collections import Counter
d = json.load(open('err_stat.json'))
errs = d['errs']
allc = d['allcnt']; errc = d['errcnt']
HD = ['0头', '1头', '2头', '3头', '4头']
N = len(errs)
wc = Counter(e['why'] for e in errs)
whyrows = ''.join(
    f"<tr><td>{w}</td><td class='b'>{c}</td><td class='b'>{100*c/N:.1f}%</td></tr>"
    for w, c in wc.most_common())
xh = []
for g in range(5):
    cells = []
    for i in range(5):
        a = allc.get(f'{g}|{i}', 0); e = errc.get(f'{g}|{i}', 0)
        r = 100*e/a if a else 0
        cls = 'cold' if r >= 70 else ('hot' if r < 45 else '')
        cells.append(f"<td class='{cls}'>{a}<br><b>{r:.0f}%</b><small>{e}错</small></td>")
    xh.append(f"<tr><td>{g}头</td>{''.join(cells)}</tr>")
hrows = []
for i in range(5):
    n = sum(allc.get(f'{g}|{i}', 0) for g in range(5))
    e = sum(errc.get(f'{g}|{i}', 0) for g in range(5))
    sub = Counter(x['why'] for x in errs if x['head'] == i)
    top = '；'.join(f"{a} {b}" for a, b in sub.most_common(2))
    hrows.append(f"<tr><td>{HD[i]}</td><td>{n}</td><td class='b'>{e}</td><td class='b'>{100*e/n:.1f}%</td><td>{top}</td></tr>")
# 港头 → 澳彩 4 头 的专项
t4 = []
for g in range(5):
    n = sum(allc.get(f'{g}|{i}', 0) for i in range(5))
    a4 = allc.get(f'{g}|4', 0)
    e4 = errc.get(f'{g}|4', 0)
    t4.append(f"<tr><td>{g}头</td><td>{n}</td><td class='b'>{a4}</td><td class='b'>{100*a4/n:.1f}%</td><td>{e4}错</td></tr>")
det = []
for e in errs[-140:][::-1]:
    det.append(f"<tr><td>{e['d']}</td><td>{e['pos']}</td><td>{e['hs']:02d}</td><td class='b'>{e['a']:02d}</td>"
               f"<td>{HD[e['head']]}</td><td>{e['k']}</td><td>{e['why']}</td></tr>")
html = f"""<!doctype html><html lang=zh><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>错因解剖</title><style>
body{{background:#0f1115;color:#c9d1d9;font:14px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;margin:0;padding:16px}}
h1{{font-size:19px;color:#e6edf3;margin:0 0 4px}} h2{{font-size:14px;color:#7ee787;margin:24px 0 8px;border-left:3px solid #2ea043;padding-left:8px}}
.sub{{color:#8b949e;font-size:12px;margin-bottom:14px}}
.kpi{{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin:12px 0}}
.k{{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:10px 12px}}
.k span{{display:block;color:#8b949e;font-size:11px}} .k b{{font-size:19px;color:#58a6ff}}
table{{width:100%;border-collapse:collapse;font-size:12px;background:#161b22;border-radius:8px;overflow:hidden}}
th{{background:#1c2128;color:#e6edf3;font-weight:600;padding:7px 5px;text-align:left;font-size:11px}}
td{{padding:6px 5px;border-top:1px solid #21262d;color:#c9d1d9;vertical-align:top}}
td.b{{color:#e6edf3;font-weight:600}} small{{color:#8b949e;display:block}}
tr.cold td{{background:#2a0f12}} tr.cold td.b{{color:#ff7b72}}
tr.hot td{{background:#0d2818}} tr.hot td.b{{color:#7ee787}}
.sc{{max-height:520px;overflow:auto;border-radius:8px}}
.note{{background:#161b22;border:1px solid #21262d;border-left:3px solid #d29922;border-radius:8px;padding:11px 13px;font-size:12.5px;margin-top:12px}}
.note b{{color:#e3b341}}
</style></head><body>
<h1>错因解剖 · 1002 个错期逐条归因</h1>
<div class=sub>口径：walk-forward 无泄漏（1600 期，每折只用之前数据重建参数），错 1002 期</div>
<div class=kpi>
<div class=k><span>最大错因</span><b>押对头、码没选到 · 47.2%</b></div>
<div class=k><span>最差开奖头</span><b>2头 76.1% 错</b></div>
<div class=k><span>港头与澳 4 头</span><b>无关联（18–22%）</b></div>
<div class=k><span>特例规则</span><b>192 错 · 19.2%</b></div>
</div>
<h2>一、错在哪一环（四类归因）</h2>
<table><tr><th>错因</th><th>期数</th><th>占比</th></tr>{whyrows}</table>
<h2>二、港头 × 澳彩开奖头（每格：总期数 / 错率 / 错数）</h2>
<table><tr><th>港头</th><th>0头</th><th>1头</th><th>2头</th><th>3头</th><th>4头</th></tr>{''.join(xh)}</table>
<h2>三、按开奖头：错得多不多、错在哪</h2>
<table><tr><th>开奖头</th><th>期数</th><th>错</th><th>错率</th><th>最常见错因</th></tr>{''.join(hrows)}</table>
<h2>四、专门回答「开 4 头」：港彩开什么头，都不影响澳彩 4 头</h2>
<table><tr><th>港彩头</th><th>期数</th><th>澳彩落 4 头</th><th>占比</th><th>我们错了几次</th></tr>{''.join(t4)}</table>
<h2>五、逐期明细（最近 140 期错误）</h2>
<div class=sc><table><tr><th>日期</th><th>pos</th><th>港特</th><th>开出</th><th>开头</th><th>池码</th><th>错因</th></tr>{''.join(det)}</table></div>
<div class=note><b>怎么读：</b>「押对头、码没选到」占 47.2%——那 4 段里有这个头，但 11 个主码没挑中开出的那个号，这一层是纯概率，换码换不出来。
「特例规则」占 19.2%——港彩开小尾 + 大头时强行买 01-09 + 40-49（14 码），开在 1/2/3 头就必错；去掉这条特例实测更差（45.6%→42.5%），所以留着。
「底座本来就没有这个头」占 14.2%——4 段底座平均只覆盖 45%，有 5.5 个头只能押一半。
<b>2头 错率 76.1%、1头 75.3%</b> 是全场最差的两个头；0头 只错 43.2%、3头 57.4%、4头 61.4%。</div>
</body></html>"""
open('错因解剖.html', 'w').write(html)
print('ok', len(html), '字节', '明细', len(det), '条')
