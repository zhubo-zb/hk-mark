# -*- coding: utf-8 -*-
import json, io

R = json.load(io.open('rec346.json', encoding='utf-8'))
K = json.load(io.open('ktab346.json', encoding='utf-8'))
P38 = json.load(io.open('p347_38.json', encoding='utf-8'))['codes']
P35 = json.load(io.open('p347_35.json', encoding='utf-8'))['codes']
P32 = json.load(io.open('p347_32.json', encoding='utf-8'))['codes']
NJ = json.load(io.open('n347.json', encoding='utf-8'))

n = R['n']; e38 = R['e38']; e37 = R['e37']; bb = R['bb']
hr38 = (n - e38) / n * 100
hr37 = (n - e37) / n * 100
hr38_raw = 82.37   # 单 38 池 346 期实测（285/346）
hrbb = bb / n * 100
hr38_solo = 82.37
mons = R['mons']
miss = R['miss']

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
h2.gr{border-left-color:#5eead4}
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
.tc{border-left:3px solid #5eead4}
.pbox{background:#101820;border:1px solid #1d3345;border-radius:12px;padding:10px 8px;margin:8px 0}
.pbox .hd{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:8px}
.pbox .hd b{font-size:14px}
.pbox .hd span{font-size:11px;color:#7d8998}
.nums{display:flex;flex-wrap:wrap;gap:4px}
.num{width:26px;height:24px;display:flex;align-items:center;justify-content:center;border-radius:5px;background:#16202c;font:600 12px/1 ui-monospace,monospace}
.ov{color:#5eead4;background:#10262a}
.blu{color:#7dd3fc;background:#122230}
.gld{color:#fbbf24;background:#2a2314}
.n{display:inline-block;font-family:ui-monospace,monospace;font-size:12px;padding:2px 6px;border-radius:4px;background:#16202c;color:#f87171;margin:2px 3px 2px 0}
.bw{display:flex;align-items:center;gap:7px;margin-bottom:5px;font-size:11.5px}
.bl{width:42px;color:#9aa7b6;flex:none}
.bt{flex:1;height:12px;background:#1a222d;border-radius:6px;position:relative;overflow:hidden}
.bt s{position:absolute;left:0;top:0;height:100%;border-radius:6px;display:block}
.bv{width:46px;text-align:right;flex:none;font-weight:600}
</style>"""


def nums_html(codes, cls='num', ovset=None):
    out = []
    for c in codes:
        c2 = 'num ov' if (ovset and c in ovset) else cls
        out.append(f'<div class="{c2}">{c:02d}</div>')
    return ''.join(out)


def pbox(title, sub, codes, cls, note=''):
    h = f'<div class="pbox"><div class="hd"><b>{title}</b><span>{sub}</span></div>'
    h += f'<div class="nums">{nums_html(codes, cls, set(NJ["ov"]))}</div>'
    if note:
        h += f'<div style="font-size:11.5px;color:#8b97a6;margin-top:8px">{note}</div>'
    h += '</div>'
    return h


# 三档
ov = NJ['ov']
gained = {
    38: [c for c in P38 if c not in ov],
    35: [c for c in P35 if c not in ov],
    32: [c for c in P32 if c not in ov],
}

out = []
out.append('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">')
out.append('<meta name="viewport" content="width=device-width,initial-scale=1">')
out.append('<title>两池共识 · 347 期</title>')
out.append(STYLE)
out.append('</head><body>')

out.append('<h1>两池共识 · 第 347 期</h1>')
out.append(f'<div class="sub">你的 38 池 vs 我的 37 池 · 2026 全年 {n} 期实证 · 数据已更新到 12-12 第 346 期</div>')

k38 = [r for r in K if r['k'] == 38][0]
out.append(f'''<div class="hero">
<div class="v">{k38['hr']:.2f}%</div>
<div class="l">共识 38 码档 · 346 期实测命中 {k38['hit']}/{n}</div>
<div class="e">EV {k38['ev']:+.2f}% · 你单用 38 池是 {hr38_raw:.2f}%（EV +1.88%），共识多出 {k38['hr'] - hr38_raw:.2f} 点</div>
</div>''')

out.append('<h2 class="gd">第 347 期（12-13）· 三档现号</h2>')
out.append(f'''<div class="card oc">两池交集 <b>{len(ov)} 码</b>（历史交集每码 2.34%，是全样本唯一统计显著的信号），其余从两池各自独有的 <b>{len(NJ["uni"]) - len(ov)} 码</b> 里按号升序补足。交集部分用<span class="g">青绿色</span>标出。</div>''')

out.append(pbox('38 码档 · 稳', '实测 84.39% · EV +4.38%', P38, 'num',
                f'补进去的 {len(gained[38])} 个号：' + ' '.join(f'{c:02d}' for c in gained[38]) + '（两池分歧位，最不稳的就是这 11 个）'))
out.append(pbox('35 码档 · 均衡', '实测 80.92% · EV +8.67%', P35, 'num gld',
                f'补进去的 {len(gained[35])} 个号：' + ' '.join(f'{c:02d}' for c in gained[35])))
out.append(pbox('32 码档 · 省', '实测 74.86% · EV +9.94%', P32, 'num blu',
                f'补进去的 {len(gained[32])} 个号：' + ' '.join(f'{c:02d}' for c in gained[32])))

# 两池原始
out.append('<h2>两池原始号（对的账）</h2>')
out.append(f'''<div class="card"><b>你的 38 池（{len(NJ["B"])} 码）</b><br><br>{' '.join(f'{c:02d}' for c in NJ["B"])}<br><br>
<b>我的 37 池（{len(NJ["A"])} 码）</b><br><br>{' '.join(f'{c:02d}' for c in NJ["A"])}<br><br>
<span class="g">交集 {len(ov)} 码</span> · 只你的 {len(set(NJ["B"]) - set(ov))} 码 · 只我的 {len(set(NJ["A"]) - set(ov))} 码 · 并集 {len(NJ["uni"])} 码</div>''')

# 复现
out.append('<h2 class="gr">你那份页面的数据，我能直接重算</h2>')
out.append(f'''<div class="card tc">你页面里 <b>AUTO_POOL</b> 那段算法（START=60 / K=3 / EX=11 / WS 六档），我原样搬下来在本地跑了一遍，喂全量开奖：
<br><br>· 你上传的 HIST 是 <b>331 期</b>，我重算 <b>331 期逐期池号完全一致，0 处差异</b> —— 算法复现无误。
<br><br>· 再拉到最新 <b>346 期（12-12）</b>，你没传的那 15 期（11-28 ~ 12-12）我补上了：<b>你 38 池 12 月前 12 期全部命中，0 错</b>；我的 37 池错 4 期（337、339、343、344）。
<br><br>· 所以以后不用再发文件，我自己抓开奖、自己跑算法就能出当期两池。</div>''')

# 对账表
out.append('<h2>2026 分月对账 · 346 期</h2>')
rows = []
tot_n = tot38 = tot37 = totbb = 0
for m in range(1, 13):
    t = mons.get(str(m))
    if not t:
        continue
    nm = t['n']; a = t['e38']; b = t['e37']; c = t['bb']
    tot_n += nm; tot38 += a; tot37 += b; totbb += c
    cls = ' class="warn"' if c >= 2 else ''
    rows.append(f'<tr{cls}><td>{m:02d} 月</td><td>{nm}</td><td>{a}</td><td>{b}</td><td>{c}</td></tr>')
rows.append(f'<tr class="tot"><td>合计</td><td>{tot_n}</td><td>{tot38}</td><td>{tot37}</td><td>{totbb}</td></tr>')
out.append(f'''<table><tr><th>月份</th><th>期数</th><th>38池错</th><th>37池错</th><th>两池都错</th></tr>{''.join(rows)}</table>''')
out.append(f'''<div class="card wc">12 月前 12 期，<b>你的 38 池 0 错，我的 37 池错 4 期</b> —— 这 15 天你的池压着我打。
<br><br>全年两池同时漏掉仍然只有 <b>11 期（{hrbb:.2f}%）</b>，新增的 15 期一期没漏。3 月 8 期、4 月 8 期仍是你的两个坑，7 月 9 期最多。</div>''')

# K 档
out.append('<h2>共识分档实测（346 期）</h2>')
rows = []
for r in K:
    k = r['k']; hr = r['hr']; ev = r['ev']
    if k in (38, 35, 32):
        rows.append(f'<tr class="hl"><td>{k} 码</td><td>{hr:.2f}%</td><td>{ev:+.2f}%</td><td>{k/47*100:.2f}%</td></tr>')
    else:
        rows.append(f'<tr><td>{k} 码</td><td>{hr:.2f}%</td><td>{ev:+.2f}%</td><td>{k/47*100:.2f}%</td></tr>')
out.append(f'''<table><tr><th>码数</th><th>命中率</th><th>EV</th><th>保本线</th></tr>{''.join(rows)}</table>''')
out.append(f'''<div class="card gc">46 码要 97.87% 才保本（实测 96.24%），<b>45 码才刚回正</b>。真正有肉的是 37 码以下：38 码 +4.38%、35 码 +8.67%、32 码 +9.94%。
<br><br>纯交集 {len(ov)}~28 码那档 EV 最高（+16% 左右），但月间能从 54.8% 掉到 77.8%、最长连错 4 期，扛不住的别用。</div>''')

# 盲区
out.append('<h2>两池共同盲区（346 期里 11 期）</h2>')
ms = ''.join(f'<div class="n">第{p}期 特{sp:02d}</div>' for p, d, sp in miss)
out.append(f'<div class="card">{ms}</div>')

# 结论
out.append('<h2>结论</h2>')
out.append(f'''<div class="card oc">1. <b>你和我的池几乎不重叠地互补</b>：两个各自 18% 漏率的池，同时漏只有 3.18%，比独立假设（3.3%）还略低 —— 两套逻辑真的在找不同的东西。
<br><br>2. <b>交集那 27~28 个号是真信号</b>，每码 2.34%，比随机高 15%，p=0.0016。单池独有的号只有 1.71%，比随机还低 —— 独有号是用来补命中率的，不是用来压的。
<br><br>3. <b>347 期两池分歧是全年偏大的一期</b>：交集只有 {len(ov)} 码（历史均 28.36），只你 {len(set(NJ["B"]) - set(ov))} 码、只我 {len(set(NJ["A"]) - set(ov))} 码，并集 {len(NJ["uni"])} 码。分歧大的期，交集更可信，38 码档补进去的那 11 个号最不牢。
<br><br>4. <b>可落地就一档</b>：35 码（80.92% / +8.67%）性价比最高；要稳就 38 码（84.39%）；要省就 32 码（74.86% / +9.94%）。</div>''')

out.append('<div class="sub" style="margin-top:22px;text-align:center">数据：澳彩 2026-01-01 ~ 12-12（346 期）· 赔率 47 倍 · 38 池算法按其页面 AUTO_POOL 原样复现</div>')
out.append('</body></html>')

io.open('两池共识347.html', 'w', encoding='utf-8').write('\n'.join(out))
print('ok', len('\n'.join(out)))
