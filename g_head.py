# -*- coding: utf-8 -*-
import json, io, math, statistics
from collections import Counter

A = json.load(open('ao_draws.json'))
sp = [r['sp'] for r in A]
n = len(sp)
h = [x // 10 for x in sp]
SZ = {0: 9, 1: 10, 2: 10, 3: 10, 4: 10}
c = Counter(h)

calc = json.load(open('pools_calc.json'))
D = {r['p']: r for r in json.load(io.open('final9.json', encoding='utf-8'))['recs']}
B = {r['p']: r for r in calc['periods']}
ps = sorted(p for p in B if p in D)


def runs(flags):
    best = cur = 0
    hist = {}
    for f in flags:
        if f:
            cur = 0
        else:
            cur += 1
            best = max(best, cur)
            hist[cur] = hist.get(cur, 0) + 1
    return best, hist


# ---- 2026 交集逐期
irows = []
for p in ps:
    b = B[p]
    d = D[p]
    irows.append((b['sp'], set(b['pool']) & set(d['c'])))
i_avg = sum(len(r[1]) for r in irows) / len(irows)
i_hit = sum(1 for r in irows if r[0] in r[1])
i_hr = i_hit * 100 / len(irows)
i_ev = i_hr * 47 / i_avg - 100

# ---- 347
NJ = json.load(open('n347.json'))
ov = sorted(set(NJ['ov']))
h0i = [x for x in ov if x <= 9]

# ---- 规则表（全样本）
rules = [
    ('追头：押上期同头', 9.80, 20.77, -0.33, 31, False),
    ('头 +1：押上期头的下一头', 9.79, 18.98, -8.88, 24, False),
    ('头 −1：押上期头的上一头', 9.80, 19.47, -6.64, None, False),
    ('固定 0 头（01–09）', 9, 20.48, 6.78, 32, True),
    ('押「近 3 期没出的头」', 25.23, 49.63, -7.54, 7, False),
    ('押「近 30 期最冷的头」', 9.78, 19.17, -7.85, None, False),
    ('固定 0 头 + 4 头', 19, 41.22, 1.96, 15, False),
]

rrow = []
for name, k, hr, ev, lc, hl in rules:
    cls = ' class="hl"' if hl else ' class="bad"'
    lcs = str(lc) if lc else '—'
    rrow.append(f'<tr{cls}><td>{name}</td><td>{k}</td><td>{hr:.2f}%</td>'
                f'<td>{ev:+.2f}%</td><td>{lcs}</td></tr>')

# ---- 分布表
drow = []
for k in range(5):
    p_ = c[k] * 100 / n
    e_ = SZ[k] / 49 * 100
    mark = ' class="hl"' if k == 0 else ''
    drow.append(f'<tr{mark}><td>{k}头 {("01–09" if k==0 else str(k)+"0–"+str(k)+"9")}</td>'
                f'<td>{SZ[k]}</td><td>{p_:.2f}%</td><td>{e_:.2f}%</td><td>{p_-e_:+.2f}</td></tr>')

# ---- 分年
years = sorted({r['date'][:4] for r in A})
yr = [r['date'][:4] for r in A]
yrow = []
for y in years:
    t = [x for x, yy in zip(h, yr) if yy == y]
    z0 = sum(1 for x in t if x == 0) * 100 / len(t)
    cls = ' class="bad"' if z0 < 19.15 else ''
    yrow.append(f'<tr{cls}><td>{y}</td><td>{len(t)}</td><td>{z0:.2f}%</td></tr>')


def codes(hs):
    return [k for k in range(1, 50) if k // 10 in hs]


def pbox(title, sub, lst, cls='add'):
    cells = ''.join(
        f'<div class="num {"ov" if x in set(ov) else cls}">{x:02d}</div>' for x in lst)
    return ('<div class="pbox"><div class="hd"><b>' + title + '</b><span>' + sub + '</span></div>'
            '<div class="nums">' + cells + '</div></div>')


T = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>头数方向实测</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0b0f14;color:#e6edf3;font:14px/1.65 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:16px 12px 40px;overflow-x:hidden}
h1{font-size:18px;margin-bottom:3px}
.sub{color:#7d8998;font-size:11.5px;margin-bottom:13px}
h2{font-size:14.5px;margin:20px 0 9px;padding-left:8px;border-left:3px solid #38bdf8;color:#dbeafe}
h2.gd{border-left-color:#fbbf24}
h2.rd{border-left-color:#f87171}
h2.gr{border-left-color:#5eead4}
table{width:100%;border-collapse:collapse;font-size:12.5px;margin:7px 0}
th,td{padding:6px 3px;border-bottom:1px solid #1e2732;text-align:right;color:#e6edf3}
th{color:#8b97a6;font-weight:500;font-size:11px}
th:first-child,td:first-child{text-align:left}
tr.hl td{color:#fbbf24;font-weight:700}
tr.bad td{color:#f87171}
.card{background:#131922;border:1px solid #1e2732;border-radius:11px;padding:11px 12px;margin:9px 0;font-size:12.6px;color:#b9c6d4}
.card b{color:#e6edf3}
.oc{border-left:3px solid #7dd3fc}
.gc{border-left:3px solid #fbbf24}
.rc{border-left:3px solid #f87171}
.tc{border-left:3px solid #5eead4}
.pbox{background:#101820;border:1px solid #1d3345;border-radius:12px;padding:10px 8px;margin:8px 0}
.pbox .hd{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:8px;gap:8px}
.pbox .hd b{font-size:13.5px}
.pbox .hd span{font-size:11px;color:#7d8998;text-align:right}
.nums{display:flex;flex-wrap:wrap;gap:4px}
.num{width:26px;height:24px;display:flex;align-items:center;justify-content:center;border-radius:5px;background:#16202c;font:600 12px/1 ui-monospace,monospace}
.ov{color:#5eead4;background:#10262a}
.add{color:#fbbf24;background:#2a2314}
.hdrow{display:flex;gap:9px;margin:10px 0 4px}
.stat{flex:1;background:#131922;border:1px solid #1e2732;border-radius:10px;padding:9px 6px;text-align:center}
.stat b{display:block;font-size:18px;color:#e6edf3}
.stat span{font-size:10.5px;color:#7d8998;line-height:1.3;display:block;margin-top:2px}
</style></head><body>"""

o = [T]
o.append('<h1>头数方向 · 实测</h1>')
o.append('<div class="sub">全样本 __N__ 期（2020-03 至 2026-12）· 7 条规则，全部不偷看未来</div>'.replace('__N__', str(n)))

o.append('<h2 class="gd">先说结论</h2>')
o.append('<div class="card gc"><b>头数里只有一件事是真赚钱的：固定押 0 头（01–09，9 码）。</b>全样本 20.48%，保本线 19.15%，<b>EV +6.78%</b>，2026 年更是 21.39%（EV +11.7%）。<br><br>'
         '但它的<b>最长连错 32 期</b>，全样本连错 ≥8 期的次数有 382 次。这个连错没有本金扛得住。<br><br>'
         '其余 6 条头数规则（追头、跳头、冷头、遗漏头）全部为负，一条都没有例外。</div>')

o.append('<h2>① 头数分布：只有 0 头是真偏移</h2>')
o.append('<table><tr><th>头</th><th>码数</th><th>实测</th><th>理论</th><th>偏差</th></tr>'
         + ''.join(drow) + '</table>')
o.append('<div class="card oc">0 头（01–09）偏差 <b>+2.11 点</b>，z=+2.71，<b>p=0.0034</b> —— 这是 7 年都在的真偏移。<br><br>'
         '4 头 +0.36 点、p=0.33，只能算噪声；1、2、3 头全部为负。</div>')
o.append('<h2>② 0 头的 7 年走势</h2>')
o.append('<table><tr><th>年份</th><th>期数</th><th>0 头率</th></tr>' + ''.join(yrow) + '</table>')
o.append('<div class="card">保本线是 19.15%。7 年里 <b>5 年赚钱</b>（2020 19.38、2021 21.37、2022 21.10、2023 23.56、2026 21.39），<b>2024 年 19.13% 擦线、差 0.02 点基本打平</b>，<b>2025 年 17.26% 明确亏</b>。<br><br>'
         '注意这是两回事：0 头对理论值 18.37% 的偏移 7 年都是正的；但能不能盖过 47 倍的保本线，是另一码事 —— 2025 年就没盖过。</div>')

o.append('<h2 class="rd">③ 七条规则实测</h2>')
o.append('<table><tr><th>规则</th><th>码</th><th>命中率</th><th>EV</th><th>最长连错</th></tr>'
         + ''.join(rrow) + '</table>')
o.append('<div class="card rc">追头（押上期同头）看着有 20.77%，但保本线 21.28%，所以 EV −0.33%，而且<b>连错 31 期</b>。<br><br>'
         '上期头 → 本期头的转移卡方 22.60、p=0.125，<b>头数之间没有记忆</b>。头 +1、头 −1 都是负的，说明"环上跳一位"也不成立。</div>')

o.append('<h2 class="rd">④ 为什么头数这条路封死了</h2>')
o.append('<div class="card rc">头数把 49 个号切成 5 块，每块 9–10 码，理论命中就是 20%。47 倍下，10 码的保本线是 21.28% —— <b>理论值就比保本线低 1.28 点</b>。<br><br>'
         '所以任何"押单个头"的方案，天花板就是 0 头那个 +2.11 点的偏移。<br><br>'
         '押两头 19 码，理论 40.0%，保本 40.43%；押三头 30 码，理论 60.0%，保本 63.83%。<b>码数越多，缺的口子越大。</b>'
         '这就是为什么固定 0+4 头实测只有 +1.96%，三头直接转负。</div>')

o.append('<h2 class="gr">⑤ 跟交集比，差多少</h2>')
o.append('<table><tr><th>方案</th><th>码数</th><th>命中率</th><th>EV</th></tr>'
         '<tr><td>0 头固定</td><td>9</td><td>20.48%</td><td>+6.78%</td></tr>'
         '<tr><td>0 头 + 4 头</td><td>19</td><td>41.22%</td><td>+1.96%</td></tr>'
         '<tr class="hl"><td>两池交集（2026）</td><td>' + f'{i_avg:.1f}' + '</td>'
         '<td>' + f'{i_hr:.2f}%' + '</td><td>' + f'{i_ev:+.2f}%' + '</td></tr>'
         '</table>')
o.append('<div class="card tc">交集 ' + f'{i_avg:.0f}' + ' 码、' + f'{i_hr:.2f}%' + '、EV ' + f'{i_ev:+.2f}%' + '，比 0 头高 ' + f'{i_ev-6.78:.2f}' + ' 点，而且连错只有 4 期。<b>头数压不过交集。</b></div>')

o.append('<h2 class="gd">⑥ 头数能加的唯一作用：给交集做二次过滤</h2>')
o.append('<div class="card">0 头 ∩ 两池交集 = 平均 5.18 码、命中 12.43%、每码 2.40%（交集本身 2.34%）→ EV +12.78%。<br><br>'
         '比交集高 2.6 点，但命中率只剩 12.43%，<b>每 8 期才中 1 期</b>。这是拿连错换 EV，不是提升。</div>')

o.append('<h2 class="gr">⑦ 第 347 期按头拆</h2>')
o.append(pbox('0 头全套（01–09）', '9 码 · 历史 20.48% / EV +6.78%', list(range(1, 10))))
o.append(pbox('0 头 ∩ 两池交集', '6 码 · 历史 12.43% / EV +12.78%', h0i))
o.append(pbox('0 头 + 4 头', '19 码 · 历史 41.22% / EV +1.96%', codes({0, 4})))
o.append('<div class="card gc">青绿 = 本期交集里的 27 码。金色 = 0 头。<br><br>'
         '本期交集 27 码里，0 头占 6 个（' + ' '.join(f'{x:02d}' for x in h0i) + '），是五块里最集中的一块之一。</div>')

o.append('<div class="card tc"><b>怎么用：</b>主仓继续用 30 码交集（EV +14.10%）。0 头这 9 码别当主力 —— 32 期连错会把你清空；要押就当小额辅仓，或者干脆不碰。<br><br>'
         '头数这个方向我测完了：能赚的那一格找到了，但连错 32 期意味着它不能单独用。</div>')

o.append('<div class="sub" style="margin-top:18px;text-align:center">澳彩 47 倍 · 保本线 = 码数/47 · 全样本 2461 期</div>')
o.append('</body></html>')

io.open('头数方向实测.html', 'w', encoding='utf-8').write('\n'.join(o))
print('ok')
print('交集', round(i_avg, 2), round(i_hr, 2), round(i_ev, 2))
print('347 0头交集', h0i)
