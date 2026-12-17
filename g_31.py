# -*- coding: utf-8 -*-
import json, io
from collections import defaultdict

calc = json.load(open('pools_calc.json'))
D = {r['p']: r for r in json.load(io.open('final9.json', encoding='utf-8'))['recs']}
B = {r['p']: r for r in calc['periods']}
ps = sorted(p for p in B if p in D)

c31 = json.load(open('c31.json'))
det = json.load(open('det30.json'))
P31 = json.load(open('p347_31.json'))['codes']
add31 = json.load(open('p347_31.json'))['add']

# 分档全表
tab = defaultdict(lambda: [0, 0, 0, 0])
for p in ps:
    b = B[p]; sp = b['sp']
    ov = set(b['pool']) & set(D[p]['c'])
    t = tab[len(ov)]
    t[0] += 1; t[1] += (sp in ov); t[2] += (sp in set(b['pool'])); t[3] += (sp in set(D[p]['c']))

# 自证检验
grp = {'≤27': lambda k: k <= 27, '28-29': lambda k: 28 <= k <= 29, '≥30': lambda k: k >= 30}
res = defaultdict(lambda: {'n': 0, 'ovh': 0, 'ovc': 0, 'o38h': 0, 'o38c': 0, 'o37h': 0, 'o37c': 0})
for p in ps:
    b = B[p]; sp = b['sp']; P = set(b['pool']); Q = set(D[p]['c']); ov = P & Q
    g = next(g for g, f in grp.items() if f(len(ov)))
    t = res[g]; t['n'] += 1
    t['ovc'] += len(ov); t['ovh'] += (sp in ov)
    t['o38c'] += len(P - ov); t['o38h'] += (sp in (P - ov))
    t['o37c'] += len(Q - ov); t['o37h'] += (sp in (Q - ov))

hit31 = sum(1 for x in c31 if x['ok'])
h38_31 = sum(1 for x in c31 if x['h38'])
h37_31 = sum(1 for x in c31 if x['h37'])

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
h2.wr{border-left-color:#f87171}
table{width:100%;border-collapse:collapse;font-size:12.5px;margin:7px 0}
th,td{padding:6px 4px;border-bottom:1px solid #1e2732;text-align:right;color:#e6edf3}
th{color:#8b97a6;font-weight:500;font-size:11px}
th:first-child,td:first-child{text-align:left}
tr.hl td{color:#fbbf24;font-weight:700}
tr.warn td{color:#f87171}
tr.tot td{border-top:1px solid #2a3441;color:#dbeafe;font-weight:600}
.g{color:#7dd3fc}.r{color:#f87171}
.card{background:#131922;border:1px solid #1e2732;border-radius:11px;padding:11px 12px;margin:9px 0;font-size:12.6px;color:#b9c6d4}
.card b{color:#e6edf3}
.wc{border-left:3px solid #f87171}
.oc{border-left:3px solid #7dd3fc}
.gc{border-left:3px solid #fbbf24}
.pbox{background:#101820;border:1px solid #1d3345;border-radius:12px;padding:10px 8px;margin:8px 0}
.nums{display:flex;flex-wrap:wrap;gap:4px}
.num{width:26px;height:24px;display:flex;align-items:center;justify-content:center;border-radius:5px;background:#16202c;font:600 12px/1 ui-monospace,monospace}
.ov{color:#5eead4;background:#10262a}
.add{color:#fbbf24;background:#2a2314}
.dt{width:100%;border-collapse:collapse;font-size:12px;font-family:ui-monospace,monospace}
.dt th{font-size:10.5px;padding:5px 3px}
.dt td{padding:5px 3px;border-bottom:1px solid #151c26}
.dt .miss td{background:#1d1318;color:#f87171}
</style>"""

out = []
out.append('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">')
out.append('<meta name="viewport" content="width=device-width,initial-scale=1">')
out.append('<title>交集 31 码档拆解</title>')
out.append(STYLE + '</head><body>')

out.append('<h1>交集 31 码档 · 拆开看</h1>')
out.append(f'<div class="sub">2026 全年 346 期 · 交集恰好 31 个号的那 15 期</div>')

out.append(f'''<div class="hero"><div class="v">{hit31 / len(c31) * 100:.1f}%</div>
<div class="l">31 码档命中 {hit31}/{len(c31)} 期</div>
<div class="e">同期你的 38 池 {h38_31}/{len(c31)} = {h38_31 / len(c31) * 100:.0f}%</div></div>''')

out.append(f'''<div class="card gc">先说结论：这 15 期你的 38 池 <b>{h38_31}/{len(c31)} 全中</b>，比分交集还高。所以 86.7% 不是"31 码这个打法强"，而是"这 15 期本身就是好期" —— 你的 38 池在那 15 期一个都没漏。</div>''')

# 明细
out.append('<h2>这 15 期到底是哪几期</h2>')
rs = []
for x in c31:
    cls = '' if x['ok'] else ' class="miss"'
    rs.append(f'<tr{cls}><td>{x["p"]}</td><td>{x["d"]}</td><td>{x["sp"]:02d}</td>'
              f'<td>{"中" if x["ok"] else "未"}</td><td>{"中" if x["h38"] else "错"}</td>'
              f'<td>{"中" if x["h37"] else "错"}</td></tr>')
out.append(f'''<table class="dt"><tr><th>期</th><th>日期</th><th>特</th><th>交集</th><th>38池</th><th>37池</th></tr>{''.join(rs)}</table>''')
out.append('''<div class="card wc">交集错的 2 期：第 56 期（特 48）、第 130 期（特 29）—— <b>这 2 期你的 38 池都中了</b>。也就是说这 15 期里，38 池 15 中，交集 13 中。</div>''')

# 自证检验
out.append('<h2 class="wr">关键检验：是不是"交集长大"造成的假象</h2>')
rows = []
for g in ['≤27', '28-29', '≥30']:
    t = res[g]
    rows.append(f'<tr><td>{g}</td><td>{t["n"]}</td><td>{t["ovh"] * 100 / t["ovc"]:.2f}%</td>'
                f'<td>{t["o38h"] * 100 / t["o38c"]:.2f}%</td>'
                f'<td>{t["o37h"] * 100 / t["o37c"]:.2f}%</td></tr>')
out.append(f'''<table><tr><th>交集大小</th><th>期数</th><th>交集每码</th><th>38池独有每码</th><th>37池独有每码</th></tr>{''.join(rows)}</table>''')
out.append(f'''<div class="card wc">看第三列：交集每码从 {res['≤27']['ovh'] * 100 / res['≤27']['ovc']:.2f}% 涨到 {res['≥30']['ovh'] * 100 / res['≥30']['ovc']:.2f}%，但<b>第四列 38 池独有号几乎是平的</b>（{res['≤27']['o38h'] * 100 / res['≤27']['o38c']:.2f}% → {res['≥30']['o38h'] * 100 / res['≥30']['o38c']:.2f}%，差 0.09 点）。
<br><br>意思很直接：<b>交集大 = 交集占了 38 池的大部分面积</b>，命中率跟着涨是被面积撑起来的，不是这期号更好打。把 38 池里属于交集的号剥掉，剩下的号命中率一点没变。</div>''')

# 交集码数全表
out.append('<h2>交集码数 → 三组命中率（全表）</h2>')
rows = []
for k in sorted(tab):
    t = tab[k]
    cls = ' class="hl"' if k == 31 else ''
    rows.append(f'<tr{cls}><td>{k} 码</td><td>{t[0]}</td><td>{t[1] * 100 / t[0]:.1f}%</td>'
                f'<td>{t[2] * 100 / t[0]:.1f}%</td><td>{t[3] * 100 / t[0]:.1f}%</td></tr>')
out.append(f'''<table><tr><th>交集码数</th><th>期数</th><th>交集</th><th>38池</th><th>37池</th></tr>{''.join(rows)}</table>''')

# 固定31
out.append('<h2 class="gd">但"每期都取 31 码"是另一回事</h2>')
out.append('''<div class="card oc">上面那 15 期是"交集恰好有 31 个号"才落进去的。如果不挑期、<b>每期都按共识排序取前 31 码</b>：
<br><br>· 命中 <b>257/346 = 74.28%</b>，EV <b>+12.61%</b>（47 倍，保本 65.96%）
<br><br>· 对比 32 码档 74.86% / +9.94%、35 码档 80.92% / +8.67%
<br><br>也就是说 31 码固定档命中率低 12 个多点，但<b>EV 反而是这几档里最高的一档</b> —— 少 1 个码，成本降 3.2%，只掉 0.6 点命中。</div>''')

# 347
ovn = json.load(open('n347.json'))['ov']
out.append('<h2 class="gd">第 347 期 · 31 码档</h2>')
cells = ''.join(f'<div class="num {"ov" if c in set(ovn) else "add"}">{c:02d}</div>' for c in P31)
out.append(f'<div class="pbox"><div class="nums">{cells}</div></div>')
out.append(f'''<div class="card">青绿 = 两池交集 27 码；金色 = 补进去的 4 个（{' '.join(f'{c:02d}' for c in add31)}），砍掉的最外一个是 12。
<br><br>这期交集只有 27 码，落在"交集 ≤27"那组（94 期，38 池 75.5%）。<b>但注意，这组 38 池命中率低是因为交集面积小，不是因为号难打</b> —— 前面第四列已经证明，剥掉交集后独有号命中率并不低。</div>''')

out.append('<h2>结论</h2>')
out.append(f'''<div class="card oc">1. <b>31 码档 86.7% 不能当打法复制。</b> 它是 15 期"好期"的平均，那些期你的 38 池 100% 全中；同期我的 37 池也是 86.7%，跟交集一模一样。
<br><br>2. <b>"交集越大越好打"是假信号。</b> 38 池独有号的每码命中率在交集 27 码以内在 1.60%、交集 30 码以上是 1.69%，几乎不动。交集大只是把 38 池填满了，命中率是被面积抬上去的。
<br><br>3. <b>真能用的只有固定档。</b> 每期都取前 31 码：74.28% / EV +12.61%，是 30~38 码区间里 EV 最高的一档。想省钱就押这个。
<br><br>4. 唯一可留的"信号"判断：交集 ≤27 的期，38 池只有 75.5%；≥30 的期 94.2%。<b>但这个差值全部来自交集面积的膨胀，剥掉交集后不存在</b>，不能拿来挑期。</div>''')

out.append('<div class="sub" style="margin-top:20px;text-align:center">澳彩 2026 全年 346 期 · 47 倍 · 交集 = 你的 38 池 ∩ 我的 37 池</div>')
out.append('</body></html>')

io.open('交集31码拆解.html', 'w', encoding='utf-8').write('\n'.join(out))
print('ok', len('\n'.join(out)))
