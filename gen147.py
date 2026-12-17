import json
d = json.load(open('stat13.json'))
rec = d['rec']; n = d['n']; ok = d['ok']; net = d['net']; amt = d['amt']
rate = 100*ok/n; be = 100*13/47
# --- 分段 ---
srows = ''
for s in d['seg200']:
    cls = 'cold' if s[6] < 0 else 'hot'
    srows += f"<tr><td>{s[0]} ~ {s[1]}</td><td>{s[2]}</td><td>{s[4]:.2f}%</td><td>{s[3]}</td><td class='{cls}'>{s[5]:+d}</td><td class='{cls}'>{s[6]:+.2f}</td></tr>"
# --- 连错 ---
dist = {int(k): v for k, v in d['dist'].items()}
mx = d['longest']; tot = mx
drows = ''
for L in range(1, mx+1):
    c = dist.get(L, 0)
    bar = int(100*c/max(dist.values()))
    drows += f"<tr><td>连错 {L} 期</td><td>{c} 次</td><td><div class=bar style=width:{bar}%></div></td><td>{L*c} 期</td></tr>"
drows += f"<tr class=tot><td>合计</td><td>{sum(dist.values())} 次</td><td></td><td>{sum(L*c for L,c in dist.items())} 期</td></tr>"
# --- 头分布 ---
mh = {int(k): v for k, v in d['miss_head'].items()}; hh = {int(k): v for k, v in d['hit_head'].items()}
tot_m = sum(mh.values()); tot_h = sum(hh.values())
hrows = ''
best = max((hh.get(g,0)/tot_h) - (mh.get(g,0)/tot_m) for g in range(5))
for g in range(5):
    mr = 100*mh.get(g,0)/tot_m; hr = 100*hh.get(g,0)/tot_h
    gap = hr-mr
    cls = 'hot' if gap > 0 else 'cold'
    hrows += (f"<tr><td>{g} 头</td><td>{mh.get(g,0)}</td><td>{mr:.1f}%</td><td>{hh.get(g,0)}</td><td>{hr:.1f}%</td>"
              f"<td class='{cls}'>{gap:+.1f}</td></tr>")
# --- 月 ---
mons = d['mons'][-18:]
mrow = ''
for m in mons:
    v = d['mon'][m]; nn = v[0]; oo = v[1]; aa = v[2]; netm = oo*47-aa
    cls = 'cold' if netm < 0 else 'hot'
    mrow += f"<tr><td>{m}</td><td>{nn}</td><td>{100*oo/nn:.2f}%</td><td class='{cls}'>{netm:+d}</td><td class='{cls}'>{netm/nn:+.2f}</td></tr>"
# --- 明细最近 110 期 ---
rrow = ''
cur = 0
for x in rec[-110:]:
    cur = 0 if x['hit'] else cur+1
    cls = 'hit' if x['hit'] else 'miss'
    codes = ' '.join('%02d' % c for c in x['cd'])
    rrow += (f"<tr class={cls}><td>{x['d']}</td><td>{x['pos']}</td><td>{x['hs']:02d}</td><td class=b>{x['a']:02d}</td>"
             f"<td>{codes}</td><td>{'中' if x['hit'] else '错'}</td><td>{cur}</td></tr>")
# --- 12 连错段 ---
lp = d['lpos']; seg12 = rec[max(0, lp-11):lp+1]
xrow = ''
for i, x in enumerate(seg12):
    xrow += (f"<tr class=miss><td>−{12-i}</td><td>{x['d']}</td><td>{x['hs']:02d}</td><td class=b>{x['a']:02d}</td>"
             f"<td>{' '.join('%02d'%c for c in x['cd'])}</td><td>{x['a']//10} 头</td></tr>")
html = f"""<!doctype html><html lang=zh><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>13 码统计</title><style>
body{{background:#0f1115;color:#c9d1d9;font:14px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;margin:0;padding:16px}}
h1{{font-size:19px;color:#e6edf3;margin:0 0 4px}}
h2{{font-size:14px;color:#7ee787;margin:22px 0 8px;border-left:3px solid #2ea043;padding-left:8px}}
.sub{{color:#8b949e;font-size:12px;margin-bottom:10px;line-height:1.7}}
.kpi{{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin:12px 0}}
.k{{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:10px 12px}}
.k span{{display:block;color:#8b949e;font-size:11px}} .k b{{font-size:17px}}
.good{{color:#7ee787}} .bad{{color:#ff7b72}}
table{{width:100%;border-collapse:collapse;font-size:12px;background:#161b22;border-radius:8px;overflow:hidden;margin-bottom:10px}}
th{{background:#1c2128;color:#e6edf3;font-weight:600;padding:7px 5px;text-align:left;font-size:11px}}
td{{padding:5px;border-top:1px solid #21262d}}
td.b{{color:#e6edf3;font-weight:600}} .cold{{color:#ff7b72}} .hot{{color:#7ee787}}
.hit td{{background:#12261a}} .hit td:last-child{{color:#7ee787}}
.miss td{{background:#1f1416}} .miss td:last-child{{color:#8b949e}}
tr.tot td{{border-top:2px solid #30363d;color:#e3b341;font-weight:600}}
.bar{{height:9px;background:linear-gradient(90deg,#ff7b72,#d29922);border-radius:4px;min-width:2px}}
.note{{background:#161b22;border:1px solid #21262d;border-left:3px solid #d29922;border-radius:8px;padding:11px 13px;font-size:12.5px;margin:10px 0}}
.note b{{color:#e3b341}}
.formula{{background:#0d1117;border:1px solid #30363d;border-radius:8px;padding:11px;text-align:center;color:#7ee787;font-size:13px;margin:10px 0}}
.tag{{display:inline-block;background:#1f6feb22;border:1px solid #1f6feb;color:#79c0ff;border-radius:5px;padding:1px 6px;font-size:11px;margin-right:5px}}
</style></head><body>
<h1>13 码方案 · 完整统计</h1>
<div class=sub>口径：11 个池内码 + 2 个池外码（跨段补齐），<b>不上救援</b>。每折只用之前的数据重建参数，walk-forward 第 800–2400 期，共 1600 期。<br>赔率 47 倍（含本金）。保本线 = 13 ÷ 47 = <b>{be:.2f}%</b>。</div>
<div class=kpi>
<div class=k><span>命中率</span><b class=good>{rate:.2f}%</b></div>
<div class=k><span>保本线</span><b>{be:.2f}%</b></div>
<div class=k><span>每期净</span><b class=good>+{net/n:.2f} 注</b></div>
<div class=k><span>月净 · 1600 期总净</span><b class=good>+{net/n*30:.0f} · +{net}</b></div>
<div class=k><span>最长连错</span><b class=bad>{mx} 期</b></div>
<div class=k><span>每期投入</span><b>13 码固定</b></div>
</div>
<div class=formula>{ok} 中 / {n} 期 &nbsp;→&nbsp; {rate:.2f}% ，比保本线 {be:.2f}% 高 <b>{rate-be:+.2f}</b> 个点</div>
<h2>一、分段看，赚钱不是每段都赚</h2>
<table><tr><th>区间</th><th>期数</th><th>命中</th><th>中</th><th>净(注)</th><th>每期</th></tr>{srows}</table>
<div class=note><b>8 段里 5 段赚、3 段亏。</b>最差是 2025-02 到 2025-09 那 200 期，命中只有 24.50%，每期 −1.49——这一段如果单拎出来，就是"打十个月倒亏"。最好的是 2026-03 之后，命中 31.50%、每期 +1.80。<br>
所以这个正数不是稳定的，是"好段补坏段"的净结果。
</div>
<h2>二、连错长度分布（这是真正要盯的东西）</h2>
<div class=sub>1600 期里共出现 {sum(dist.values())} 段连错，累计 {sum(L*c for L,c in dist.items())} 期在错。</div>
<table><tr><th>长度</th><th>出现次数</th><th>占比</th><th>累计期数</th></tr>{drows}</table>
<div class=note>连错 1–2 期的有 <b>{dist.get(1,0)+dist.get(2,0)} 次</b>，占全部连错段的 {(dist.get(1,0)+dist.get(2,0))*100/sum(dist.values()):.0f}%；但 5 期以上还有 <b>{sum(c for L,c in dist.items() if L>=5)} 次</b>，其中 10 期以上 10 次、最长 {mx} 期。<br>
13 码每错一期亏 13 注，连错 12 期就是 <b>156 注</b>——一次就吃掉 10 个月的净利（月 +15）。
</div>
<h2>三、错在哪：按开奖头拆</h2>
<table><tr><th>开奖头</th><th>错时次数</th><th>错时占比</th><th>中时次数</th><th>中时占比</th><th>差</th></tr>{hrows}</table>
<div class=note><b>0 头是 13 码唯一真正打得准的头</b>：中时占 {100*hh.get(0,0)/tot_h:.1f}%，错时只占 {100*mh.get(0,0)/tot_m:.1f}%，差 {100*hh.get(0,0)/tot_h-100*mh.get(0,0)/tot_m:+.1f} 个点。<b>1 头和 2 头正好反过来</b>：1 头错 273 次、中只有 55 次；2 头错 269 次、中只有 40 次——开 1 头 2 头的时候，13 码基本是白押。<br>
这和 0 头 20.50% vs 理论 18.37%（+2.6σ）是同一件事：13 码里的 5 个 0 头码（02 03 05 08 09）撑起了整个方案的命中率。
</div>
<h2>四、最近 18 个月</h2>
<table><tr><th>月份</th><th>期数</th><th>命中</th><th>净(注)</th><th>每期</th></tr>{mrow}</table>
<h2>五、那次 12 连错，逐期长什么样</h2>
<table><tr><th>序号</th><th>日期</th><th>港特</th><th>开出</th><th>13 码</th><th>开头</th></tr>{xrow}</table>
<h2>六、最近 110 期明细</h2>
<div class=sub>绿底=中，红底=错；最后一列是该期为止的连错计数。</div>
<table><tr><th>日期</th><th>位</th><th>港特</th><th>开出</th><th>13 码</th><th>结果</th><th>连错</th></tr>{rrow}</table>
</body></html>"""
open('13码统计.html', 'w').write(html)
print('ok', len(html), 'tr', html.count('<tr'))
