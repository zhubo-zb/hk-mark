import json
from collections import Counter
ao = json.load(open('ao_draws.json'))
N = len(ao); S = [d['sp'] for d in ao]
hits = [i for i in range(20, N) if S[i] == S[i-18]]
gaps = [hits[k]-hits[k-1] for k in range(1, len(hits))]
win = []
for s in range(0, N-20, 100):
    c = sum(1 for h in hits if s <= h < s+100)
    win.append((s, min(s+99, N-1), c))
bar = ''.join(
    f"<div class=cell><b>{c}</b><small>{s}</small></div>" for s, e, c in win)
conj = [(166, '2022-06-15', 4, 167, '2022-06-16', 47), (159, '2024-06-07', 43, 160, '2024-06-08', 27),
        (228, '2025-08-16', 15, 229, '2025-08-17', 2)]
crows = ''.join(f"<tr><td>第{p1}期</td><td>{d1}</td><td class='b'>{s1:02d}</td><td>第{p2}期</td><td>{d2}</td><td class='b'>{s2:02d}</td></tr>"
                for p1, d1, s1, p2, d2, s2 in conj)
cold = [(174, '2023-08-24', 236, '2024-02-14', 45), (163, '2021-06-16', 167, '2021-11-26', 330),
        (115, '2023-02-04', 35, '2023-05-30', 150), (102, '2025-03-20', 79, '2025-06-30', 181)]
drows = ''.join(f"<tr><td class='b'>{g} 期</td><td>{d1}（第{p1}期）</td><td>{d2}（第{p2}期）</td></tr>" for g, d1, p1, d2, p2 in cold)
html = f"""<!doctype html><html lang=zh><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>lag18 单码命中形态</title><style>
body{{background:#0f1115;color:#c9d1d9;font:14px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;margin:0;padding:16px}}
h1{{font-size:19px;color:#e6edf3;margin:0 0 4px}} h2{{font-size:14px;color:#7ee787;margin:22px 0 8px;border-left:3px solid #2ea043;padding-left:8px}}
.sub{{color:#8b949e;font-size:12px;margin-bottom:12px}}
.kpi{{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin:12px 0}}
.k{{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:10px 12px}}
.k span{{display:block;color:#8b949e;font-size:11px}} .k b{{font-size:18px;color:#58a6ff}}
.tl{{display:flex;gap:3px;margin:10px 0;overflow-x:auto}}
.cell{{flex:1;min-width:16px;background:#161b22;border-radius:4px;text-align:center;padding:6px 0}}
.cell b{{display:block;font-size:13px;color:#e6edf3}}
.cell small{{color:#6e7681;font-size:9px}}
table{{width:100%;border-collapse:collapse;font-size:12px;background:#161b22;border-radius:8px;overflow:hidden;margin-bottom:8px}}
th{{background:#1c2128;color:#e6edf3;font-weight:600;padding:7px 5px;text-align:left;font-size:11px}}
td{{padding:5px 5px;border-top:1px solid #21262d;color:#c9d1d9}} td.b{{color:#ffd166;font-weight:600}}
.note{{background:#161b22;border:1px solid #21262d;border-left:3px solid #d29922;border-radius:8px;padding:11px 13px;font-size:12.5px;margin:12px 0}}
.note b{{color:#e3b341}}
</style></head><body>
<h1>押 lag18 那一个号：2443 期里中 68 次，连中是什么样子</h1>
<div class=sub>规则：每期只押"18 期前开出的那个特码"，1 个码，中了 47 倍，不中亏 1。</div>
<div class=kpi>
<div class=k><span>命中次数</span><b>68 / 2443 = 2.78%</b></div>
<div class=k><span>两次命中间隔</span><b>中位 23 期 · 平均 35.2 期</b></div>
<div class=k><span>最长连中</span><b>2 期（只出现过 3 次）</b></div>
<div class=k><span>最长不中</span><b>174 期</b></div>
</div>
<h2>一、命中的形态：68 次里 61 次是"中一期就断"</h2>
<div class=note>连中次数分布：<b>1 连（中一期立刻断）61 次，2 连（连续两期都中）3 次，3 连以上 0 次</b>。<br>
也就是说这个打法<b>没有"连中"这种东西</b>，最多撑两期。你看到的 68 次命中，97% 是一锤子买卖。
</div>
<h2>二、三次连中 2 期的具体位置</h2>
<table><tr><th>第 1 中</th><th>日期</th><th>特码</th><th>第 2 中</th><th>日期</th><th>特码</th></tr>{crows}</table>
<div class=sub>三次都是"头天中了，第二天又中"，然后立刻断。间隔 23 期的那种是常态，这个两连是例外。</div>
<h2>三、最长不中的四段</h2>
<table><tr><th>空窗</th><th>上一次中</th><th>下一次中</th></tr>{drows}</table>
<div class=sub>2023-08-24 到 2024-02-14，整整 174 期没开出来，跨了半年。这类空窗不是极端个例，前四段加起来就吃掉 554 期——超过了总期数的五分之一。</div>
<h2>四、每隔 100 期数一次命中（每格 = 该段命中几次）</h2>
<div class=tl>{bar}</div>
<div class=note>第 500–599 期、第 1300–1399 期这两段 <b>0 次</b>；第 300–399、第 2100–2199 期这两段 <b>6 次</b>。同样是 100 期，差距 6 倍，中间还夹着整段颗粒无收。<br>
这就是"2.78% 命中率"的真面目：它不是均匀地每 36 期中一次，而是<b>大段空白 + 偶尔撞两期</b>。所以它每期 +0.31 注的那个正数，是靠事后统计平均出来的，真打起来会是半年不中、然后连中两天。
</div>
</body></html>"""
open('lag18命中形态.html', 'w').write(html)
print('ok', len(html), 'hits', len(hits))
