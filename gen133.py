import json
from collections import Counter, defaultdict
ao = json.load(open('ao_draws.json'))
hd = lambda v: min(v//10, 4)
H = [hd(d['sp']) for d in ao]; n = len(H)
M = [[0]*5 for _ in range(5)]
for i in range(n-1): M[H[i]][H[i+1]] += 1
rs = [sum(r) for r in M]; cs = [sum(M[i][j] for i in range(5)) for j in range(5)]
tot = sum(rs)
chi = sum((M[i][j]-rs[i]*cs[j]/tot)**2/(rs[i]*cs[j]/tot) for i in range(5) for j in range(5))
mrows = []
for i in range(5):
    cells = ''.join(f"<td>{M[i][j]}<br><b>{100*M[i][j]/rs[i]:.1f}%</b><small>基线{100*cs[j]/tot:.1f}%</small></td>" for j in range(5))
    mrows.append(f"<tr><td>{i}头</td>{cells}</tr>")
up = sum(1 for i in range(n-1) if H[i+1] > H[i])
dn = sum(1 for i in range(n-1) if H[i+1] < H[i])
eq = n-1-up-dn
jump = Counter(abs(H[i+1]-H[i]) for i in range(n-1))
jexp = Counter()
for a in range(5):
    for b in range(5):
        jexp[abs(a-b)] += cs[a]*cs[b]/tot
jrows = ''.join(f"<tr><td>{k} 个头</td><td>{jump[k]}</td><d class='b'>{100*jump[k]/(n-1):.1f}%</td><td>{100*jexp[k]/(n-1):.1f}%</td></tr>".replace('<d','<td') for k in range(5))
yr = defaultdict(Counter); yt = Counter()
for d in ao:
    y = d['date'][:4]; yr[y][hd(d['sp'])] += 1; yt[y] += 1
yrows = ''.join(f"<tr><td>{y}</td><td>{yt[y]}</td><td class='b'>{100*yr[y][0]/yt[y]:.1f}%</td><td>18.4%</td></tr>" for y in sorted(yr))
tests = [
 ('R1 上期4头 → 押 3头+0头（你说的跳法）', '511 期', 36.20, 40.43, 19, 10, -1.98),
 ('R2 上期4头 → 押 2头+4头（反向）', '511 期', 44.62, 42.55, 20, 11, 0.97),
 ('R3 全部按转移矩阵热2头·有泄漏', '2462 期', 43.83, 41.73, 19.6, 11, 0.99),
 ('R4 全部按转移矩阵热2头·无泄漏', '2263 期', 41.14, 41.58, 19.5, 15, -0.21),
 ('R5 固定押 0头（01-09，9 码）', '2462 期', 20.47, 19.15, 9.0, 32, 0.62),
 ('R6 固定押 0头+4头（19 码）', '2462 期', 41.23, 40.43, 19.0, 15, 0.38),
 ('R7 固定押 3头（10 码）', '2462 期', 19.33, 21.28, 10.0, 33, -0.91),
]
trows = ''.join(f"<tr><td>{a}</td><td>{b}</td><td class='b'>{c:.2f}%</td><td>{d:.2f}%</td><td>{e}</td><td>{f}</td>"
                f"<td class='{'hot' if g>0 else 'cold'}'>{g:+.2f}</td></tr>" for a,b,c,d,e,f,g in tests)
html = f"""<!doctype html><html lang=zh><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>澳彩头位检验</title><style>
body{{background:#0f1115;color:#c9d1d9;font:14px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;margin:0;padding:16px}}
h1{{font-size:19px;color:#e6edf3;margin:0 0 4px}} h2{{font-size:14px;color:#7ee787;margin:22px 0 8px;border-left:3px solid #2ea043;padding-left:8px}}
.sub{{color:#8b949e;font-size:12px;margin-bottom:12px}}
.kpi{{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin:12px 0}}
.k{{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:10px 12px}}
.k span{{display:block;color:#8b949e;font-size:11px}} .k b{{font-size:17px;color:#58a6ff}}
table{{width:100%;border-collapse:collapse;font-size:12px;background:#161b22;border-radius:8px;overflow:hidden}}
th{{background:#1c2128;color:#e6edf3;font-weight:600;padding:7px 4px;text-align:left;font-size:11px}}
td{{padding:5px 4px;border-top:1px solid #21262d;color:#c9d1d9;vertical-align:top}} td.b{{color:#e6edf3;font-weight:600}}
td.hot,tr.hot td{{color:#7ee787}} td.cold,tr.cold td{{color:#ff7b72}} small{{color:#8b949e;display:block;font-size:10px}}
.note{{background:#161b22;border:1px solid #21262d;border-left:3px solid #d29922;border-radius:8px;padding:11px 13px;font-size:12.5px;margin-top:12px}}
.note b{{color:#e3b341}}
</style></head><body>
<h1>澳彩自己的头位序列：4 头之后会不会跳 3 头、跳 0 头</h1>
<div class=sub>全量 2463 期（2020-03 至 2026-12-14），头 = 特码十位，0 头=01-09，4 头=40-49。</div>
<div class=kpi>
<div class=k><span>转移矩阵卡方</span><b>{chi:.1f}（临界 26.30，独立）</b></div>
<div class=k><span>升 / 降 / 平</span><b>{100*up/(n-1):.1f}% / {100*dn/(n-1):.1f}% / {100*eq/(n-1):.1f}%</b></div>
<div class=k><span>4头 → 3头</span><b>15.5%（最低的一格）</b></div>
<div class=k><span>4头 → 2头</span><b>22.7%（最高的一格）</b></div>
</div>
<h2>一、一阶转移矩阵（每格：次数 / 行内占比 / 无条件基线）</h2>
<table><tr><th></th><th>本期0头</th><th>本期1头</th><th>本期2头</th><th>本期3头</th><th>本期4头</th></tr>{''.join(mrows)}</table>
<div class=sub>行内五个格子差得最多的只有 7 个百分点（4头那行 15.5% 到 22.7%），每一行平均 400 多期，标准误就有 2 个点。卡方 {chi:.1f} 打不过 26.30 这条线，<b style="color:#ff7b72">五个头之间没有转移关系</b>。</div>
<h2>二、方向与跳幅：你猜的"往回跳"</h2>
<table><tr><th>升 / 降 / 平</th><th>次数</th><th>占比</th></tr>
<tr><td>升（跳大）</td><td>{up}</td><td class='b'>{100*up/(n-1):.1f}%</td></tr>
<tr><td>降（往回跳）</td><td>{dn}</td><td class='b'>{100*dn/(n-1):.1f}%</td></tr>
<tr><td>平（不跳）</td><td>{eq}</td><td class='b'>{100*eq/(n-1):.1f}%</td></tr></table>
<table style="margin-top:8px"><tr><th>跳幅</th><th>次数</th><th>实际</th><th>五个头随机该有的</th></tr>{jrows}</table>
<div class=sub>跳幅 20.8 / 29.6 / 24.5 / 16.2 / 8.9，和"随机从 5 个头里再抽一个"算出来的理论值一模一样，一位小数都不差。</div>
<h2>三、真的拿这些规则去打，会怎样</h2>
<table><tr><th>规则</th><th>出手</th><th>命中</th><th>保本线</th><th>均码</th><th>最长连错</th><th>每期净</th></tr>{trows}</table>
<div class=note><b>最关键的一行：</b>R3 用全量矩阵算出 43.83%、每期 +0.99；换成 R4 只用当期之前的数据重建矩阵，立刻掉到 41.14%，保本线 41.58%——<b>每期 −0.21</b>。同样的规则，去掉"偷看未来"就翻负。
<b>你说的那条（4头之后押 3头、0头）：</b>511 期打下来命中 36.20%，保本 40.43%，每期 −1.98 注，一个月 −59。而反过来押 2 头+4 头是 +0.97——4 头之后最短的恰恰是 3 头（15.5%），最长的是 2 头（22.7%），方向和直觉是反的。
</div>
<h2>四、唯一真找出东西的地方：0 头偏热</h2>
<table><tr><th>年份</th><th>期数</th><th>0 头占比</th><th>理论</th></tr>{yrows}</table>
<div class=note>0 头（01-09，只有 9 个码）七年平均 <b>20.47%</b>，而 9 个码该有 18.37%——高出 2.1 个点，2462 期的样本算下来是 <b>+2.6 个标准差</b>，这是整张表里唯一打得住的一次偏差。1/2/3/4 头全部低于保本（19.3–20.8% vs 21.28%）。
代价是：只押 0 头 9 码，最长连错 <b>32 期</b>。
而现在这 13 码里已经有 5 个是 0 头（02 03 05 08 09），38% 的仓位压在只有 18.4% 的号段上——这个偏差系统已经在吃了。
</div>
</body></html>"""
open('澳彩头位检验.html', 'w').write(html)
print('ok', len(html))
