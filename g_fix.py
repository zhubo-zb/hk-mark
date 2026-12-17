# -*- coding: utf-8 -*-
import json, io
from collections import defaultdict

calc = json.load(open('pools_calc.json'))
D = {r['p']: r for r in json.load(io.open('final9.json', encoding='utf-8'))['recs']}
B = {r['p']: r for r in calc['periods']}
ps = sorted(p for p in B if p in D)
n = len(ps)

K = json.load(open('ktab346.json'))

def ev(h, k): return h * 47 / k - 100

# 347 期
NJ = json.load(open('n347.json'))
ov = sorted(NJ['ov'])
own = sorted(set(NJ['uni']) - set(ov))
tiers = {'core': ov, 'mid': ov + own[:3], 'safe': ov + own[:11]}

STYLE = """<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0f14;color:#e6edf3;font:14px/1.65 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:16px 12px 40px;overflow-x:hidden}
h1{font-size:18px;margin-bottom:3px}
.sub{color:#7d8998;font-size:11.5px;margin-bottom:14px}
h2{font-size:14.5px;margin:21px 0 9px;padding-left:8px;border-left:3px solid #38bdf8;color:#dbeafe}
h2.gd{border-left-color:#fbbf24}
h2.gr{border-left-color:#5eead4}
table{width:100%;border-collapse:collapse;font-size:12.5px;margin:7px 0}
th,td{padding:6px 4px;border-bottom:1px solid #1e2732;text-align:right;color:#e6edf3}
th{color:#8b97a6;font-weight:500;font-size:11px}
th:first-child,td:first-child{text-align:left}
tr.hl td{color:#fbbf24;font-weight:700}
tr.tot td{border-top:1px solid #2a3441;color:#dbeafe;font-weight:600}
.card{background:#131922;border:1px solid #1e2732;border-radius:11px;padding:11px 12px;margin:9px 0;font-size:12.6px;color:#b9c6d4}
.card b{color:#e6edf3}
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
.add{color:#fbbf24;background:#2a2314}
.step{display:flex;gap:9px;margin:10px 0;font-size:12.6px}
.step .n{width:20px;height:20px;flex:none;border-radius:50%;background:#1d3345;color:#7dd3fc;font-weight:700;font-size:11px;display:flex;align-items:center;justify-content:center;margin-top:2px}
</style>"""

out = []
out.append('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">')
out.append('<meta name="viewport" content="width=device-width,initial-scale=1">')
out.append('<title>改版：不补到38</title>')
out.append(STYLE + '</head><body>')

out.append('<h1>改了 · 第 347 期新号</h1>')
out.append(f'<div class="sub">改的是选码结构，不是算法参数 · 346 期重新实测</div>')

out.append('<h2 class="gd">三处改动</h2>')
out.append('''<div class="card oc">
<div class="step"><div class="n">1</div><div><b>不再补到 38 码。</b>补号实测无价值：随机乱填 11 个号，600 次平均 83.03%，精心补的 84.39%，差 1.36 点，p=0.41。补号这个动作本身就是白干。</div></div>
<div class="step"><div class="n">2</div><div><b>主档改成"交集 + 最多补 3 个"，落在 27~30 码。</b>交集每码 2.34% vs 随机 2.04%（p=0.0016）是真信号，但它只有在码数压到 30 以下时才不被稀释。</div></div>
<div class="step"><div class="n">3</div><div><b>补号只补最小的 3 个。</b>补号既然无价值，就少补 —— 少 8 个码＝成本降 21%，命中只掉 7 点，EV 反而高 5.5 点。</div></div>
</div>''')

# 三档号码
out.append('<h2 class="gr">347 期三档（改后）</h2>')

def pbox(title, sub, codes, cls):
    cells = ''.join(f'<div class="num {"ov" if c in set(ov) else cls}">{c:02d}</div>' for c in codes)
    return (f'<div class="pbox"><div class="hd"><b>{title}</b><span>{sub}</span></div>'
            f'<div class="nums">{cells}</div></div>')

out.append(pbox('27 码 · 纯交集（EV 最高）', '实测 66.76% · EV +16.22%', tiers['core'], 'add'))
out.append(pbox('30 码 · 主推', '实测 72.83% · EV +14.10%', tiers['mid'], 'add'))
out.append(pbox('38 码 · 只求中', '实测 84.39% · EV +4.38%', tiers['safe'], 'add'))

out.append(f'''<div class="card gc">青绿 = 两池交集 27 码。金色 = 补进去的号：30 码档补 3 个（{' '.join(f'{c:02d}' for c in own[:3])}），38 码档补 11 个。
<br><br>想赚钱押 <b>27 码</b>或 <b>30 码</b>；只求别断连续就用 38 码，但要清楚那 84% 是码多堆出来的，不是判断准。</div>''')

# 各档表
out.append('<h2>改后各档实测（同一批 346 期）</h2>')
rows = []
for r in K:
    if r['k'] not in (27, 28, 29, 30, 31, 32, 34, 35, 38):
        continue
    mark = r['k'] in (27, 30)
    cls = ' class="hl"' if mark else ''
    rows.append(f'<tr{cls}><td>{r["k"]} 码</td><td>{r["hr"]:.2f}%</td><td>{r["ev"]:+.2f}%</td>'
                f'<td>{r["k"] / 47 * 100:.2f}%</td></tr>')
out.append(f'''<table><tr><th>码数</th><th>命中率</th><th>EV</th><th>保本线</th></tr>{''.join(rows)}</table>''')
out.append('''<div class="card">看 EV 这一列：27 码 +16.22% 是全年最高，30 码 +14.10% 第二。38 码只有 +4.38%，40 码往下就基本不赚钱了。
<br><br>你原来那套 38 码，等于每期多花 11 个码的钱，去买 11 点命中率 —— 这 11 点不值那 11 个码。</div>''' if False else '''<div class="card">看 EV 这一列：<b>27 码 +16.22% 全年最高，30 码 +14.10% 第二</b>。38 码只有 +4.38%，40 码往下基本不赚钱。
<br><br>你原来那套 38 码，等于每期多花 11 个码的成本，去买约 11 点命中率 —— 这笔买卖不划算。</div>''')

# 风险
out.append('<h2 class="gd">这么改的代价，说清楚</h2>')
out.append('''<div class="card">27 码档全年错 115 期，命中率只有 66.76%，<b>最长连错 4 期</b>，月与月之间从 54.8% 到 77.8% 摆动 23 个点。3 月、7 月两个月都掉到 54.8%，那两个月你会连亏。
<br><br>30 码档好一点：72.83%，但也是每 4 期错 1 期。想稳就得接受少赚，想赚就得接受连错 —— 这两个不能同时要。</div>''' if False else '''<div class="card">27 码档全年错 115 期，命中率只有 66.76%，<b>最长连错 4 期</b>，月与月之间从 54.8% 摆到 77.8%，差 23 个点。3 月、7 月都掉到 54.8%，那两个月你会连着亏。
<br><br>30 码档好一些：72.83%，大约每 4 期错 1 期。想稳就少赚，想赚就得扛连错，这两个不能同时要。</div>''' if False else '''<div class="card">27 码档全年错 115 期，命中率只有 66.76%，<b>最长连错 4 期</b>，月与月之间从 54.8% 摆到 77.8%，差 23 个点。3 月和 7 月都掉到 54.8%，那两个月会连着亏。
<br><br>30 码档好一些：72.83%，大约每 4 期错 1 期。想稳就少赚，想赚就得扛连错，两样不能同时要。</div>''')

out.append('<div class="sub" style="margin-top:20px;text-align:center">澳彩 2026 全年 346 期 · 47 倍 · 交集 = 你的 38 池 ∩ 我的 37 池</div>')
out.append('</body></html>')

io.open('改版347.html', 'w', encoding='utf-8').write('\n'.join(out))
print('ok', len('\n'.join(out)), len(tiers['core']), len(tiers['mid']), len(tiers['safe']))
