import json

D = json.load(open('bo_data.json'))
W = ['红', '蓝', '绿']
COL = {'红': '#ff6b6b', '蓝': '#5b9bff', '绿': '#3fd68c'}


def zc(z):
    if z is None:
        return '#111'
    if z >= 2.5:
        return '#0f5132'
    if z >= 1.5:
        return '#14532d'
    if z <= -2.5:
        return '#5c1a1a'
    if z <= -1.5:
        return '#4a1d1d'
    return '#1a1d23'


# 一、分布
drows = ''
for x in D['dist']:
    cls = 'pos' if x['z'] > 0 else 'neg'
    drows += ('<tr><td><span style="color:{c}">● {w}波</span></td><td><span>{k}</span></td>'
              '<td><span>{th:.2f}%</span></td><td><span>{ac:.2f}%</span></td><td><span>{n}</span></td>'
              '<td><span class="{cls}">{z:+.2f}</span></td><td><span>{y:.2f}%</span></td></tr>').format(
        c=COL[x['w']], w=x['w'], k=x['codes'], th=x['theo'], ac=x['act'], n=x['n'],
        cls=cls, z=x['z'], y=D['dist26'][x['w']])

# 二、转移
trows = ''
for r in D['trans']['rows']:
    cells = ''
    for v in r['p']:
        cls = 'hot' if v > 34 else ''
        cells += '<td><span class="{c}">{v:.2f}%</span></td>'.format(c=cls, v=v)
    trows += ('<tr><td><span style="color:{c}">上期{w}</span></td>{cells}<td><span>{n}</span></td></tr>').format(
        c=COL[r['w']], w=r['w'], cells=cells, n=r['n'])


def ctab(lst, lim):
    rows = ''
    for c in lst[:lim]:
        ps = ''.join('<td><span>{v:.1f}%</span></td>'.format(v=v) for v in c['p'])
        kk = c['k']
        rows += ('<tr><td><span>{r}</span></td><td><span>{b}</span></td><td><span>{g}</span></td>'
                 '<td><span>{n}</span></td>{ps}</tr>').format(r=kk[0], b=kk[1], g=kk[2], n=c['n'], ps=ps)
    return rows


comp_html = ctab(D['comp'], 12)
hk_html = ctab(D['hk'], 10)

# 五、波×尾
j10 = ''.join('<th><span>尾{}</span></th>'.format(t) for t in range(10))
bw_html = ''
for w in W:
    cells = ''
    for t in range(10):
        x = [y for y in D['bwt'] if y['w'] == w and y['t'] == t][0]
        if x['k'] == 0:
            cells += '<td class="cell" style="background:#111"><span class="zo">无码</span></td>'
        else:
            zv = '{:+.1f}'.format(x['z'])
            zo = '{}/{}'.format(x['o'], int(round(x['e'])))
            cells += ('<td class="cell" style="background:{bg}"><span class="zv">{zv}</span><br>'
                      '<span class="zo">{zo}</span></td>').format(bg=zc(x['z']), zv=zv, zo=zo)
    bw_html += '<tr><td><span style="color:{c}">● {w}</span></td>{cells}</tr>'.format(c=COL[w], w=w, cells=cells)

# 六、波×头
h5 = ''.join('<th><span>头{}</span></th>'.format(h) for h in range(5))
bwh_html = ''
for w in W:
    cells = ''
    for h in range(5):
        x = [y for y in D['bwh'] if y['w'] == w and y['h'] == h][0]
        zv = '{:+.2f}'.format(x['z'])
        zo = '{}/{}码{}'.format(x['o'], int(round(x['e'])), x['k'])
        cells += ('<td class="cell" style="background:{bg}"><span class="zv">{zv}</span><br>'
                  '<span class="zo">{zo}</span></td>').format(bg=zc(x['z']), zv=zv, zo=zo)
    bwh_html += '<tr><td><span style="color:{c}">● {w}</span></td>{cells}</tr>'.format(c=COL[w], w=w, cells=cells)


def srows(lst):
    out = ''
    for x in lst:
        r = x['r']
        if not r:
            continue
        cls = 'pos' if r['per'] > 0 else 'neg'
        out += ('<tr><td><span>{n}</span></td><td><span>{t}</span></td><td><span>{sz:.1f}</span></td>'
                '<td><span>{h:.2f}%</span></td><td><span>{bk:.2f}%</span></td>'
                '<td><span class="{cls}">{per:+.2f}</span></td><td><span>{net:+d}</span></td>'
                '<td><span>{mx}</span></td></tr>').format(
            n=x['n'], t=r['t'], sz=r['sz'], h=r['h'], bk=r['bk'], cls=cls, per=r['per'], net=int(r['net']), mx=r['mx'])
    return out


plan = D['plan']
red = ' '.join('{:02d}'.format(n) for n in plan['red'])
x10 = ' '.join('{:02d}'.format(n) for n in plan['x10'])

html = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>波色实测统计</title><style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0d1117;color:#c9d1d9;font:14px/1.6 -apple-system,"Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif;padding:16px}
.wrap{max-width:1080px;margin:0 auto}
h1{font-size:20px;color:#e6edf3;margin-bottom:4px}
.sub{font-size:12px;color:#7d8590;margin-bottom:18px}
.card{background:#161b22;border:1px solid #30363d;border-radius:10px;padding:14px;margin-bottom:14px}
h2{font-size:15px;color:#e6edf3;margin-bottom:10px;display:flex;align-items:center;gap:8px}
h2 i{display:inline-block;width:3px;height:14px;background:#58a6ff;border-radius:2px}
table{width:100%;border-collapse:collapse;font-size:13px}
th{color:#8b949e;font-weight:500;text-align:center;padding:5px 4px;border-bottom:1px solid #30363d;white-space:nowrap}
th:first-child{text-align:left}
td{text-align:center;padding:5px 4px;border-bottom:1px solid #21262d}
td:first-child{text-align:left;white-space:nowrap}
.pos{color:#3fb950}.neg{color:#f85149}.hot{color:#f0b03c}
.cell{text-align:center;padding:4px 2px}
.zv{font-size:12px;font-weight:600;color:#e6edf3}
.zo{font-size:10px;color:#8b949e}
.note{font-size:12px;color:#7d8590;margin-top:8px;line-height:1.75}
.tag{display:inline-block;padding:1px 7px;border-radius:4px;font-size:11px;background:#21262d;color:#8b949e;margin-left:6px}
.nums{font:600 15px/1.9 ui-monospace,SFMono-Regular,monospace;color:#e6edf3;background:#0b0e13;border:1px solid #30363d;border-radius:8px;padding:10px 12px;letter-spacing:1px}
.warn{border-left:3px solid #d29922;padding-left:10px;color:#c9a227;font-size:12.5px;margin-top:10px;line-height:1.75}
.flexrow{display:flex;gap:12px;flex-wrap:wrap}
.flexrow>div{flex:1;min-width:240px}
</style></head><body><div class="wrap">
<h1>波色实测统计</h1>
<div class="sub">澳门六合彩特码 · __D0__ → __D1__ · 全样本 __N__ 期 · 2026 年 __N26__ 期</div>

<div class="card"><h2><i></i>一、三波分布<span class="tag">基线由码数决定</span></h2>
<table><thead><tr><th>波</th><th>码数</th><th>理论</th><th>实际</th><th>次数</th><th>z</th><th>2026年</th></tr></thead>
<tbody>__DROWS__</tbody></table>
<div class="note">红 17 码、蓝绿各 16 码。实际开出与码数比例几乎重合，三波之间没有冷热。2026 年红波 37.64%，比理论高 2.95 点，是今年独有的年份效应。</div></div>

<div class="card"><h2><i></i>二、上期波 → 下期波 转移</h2>
<table><thead><tr><th>上期</th><th>→红</th><th>→蓝</th><th>→绿</th><th>样本</th></tr></thead>
<tbody>__TROWS__</tbody></table>
<div class="note">卡方 __CHI1__，df=__DF1__，<b>p=__P1__</b>；二阶转移卡方 __CHI2__，df=__DF2__，p=__P2__。<br>两阶都不显著 —— 波色没有记忆，上期开什么波不影响下期。</div></div>

<div class="card"><h2><i></i>三、上期 7 个号（6平码+特码）波色构成 → 下期特波</h2>
<div class="note" style="margin:0 0 8px">共 __NCOMP__ 种构成组合，卡方 __CHI3__，df=__DF3__，p=__P3__。下表按出现次数排前 12。</div>
<table><thead><tr><th>红</th><th>蓝</th><th>绿</th><th>样本</th><th>→红</th><th>→蓝</th><th>→绿</th></tr></thead><tbody>__COMP__</tbody></table></div>

<div class="card"><h2><i></i>四、港彩当天 7 个号构成 → 澳彩次日特波</h2>
<div class="note" style="margin:0 0 8px">同一套构成法，把前一个港彩日整期 7 个号拿来当输入。卡方 __CHI4__，df=__DF4__，p=__P4__。</div>
<table><thead><tr><th>红</th><th>蓝</th><th>绿</th><th>样本</th><th>→红</th><th>→蓝</th><th>→绿</th></tr></thead><tbody>__HK__</tbody></table>
<div class="note">跨彩种也是平的。港彩的波色结构对澳彩没有传导。</div></div>

<div class="card"><h2><i></i>五、波 × 尾 30 格热力<span class="tag">上排 z 值 / 下排 实际·期望</span></h2>
<table><thead><tr><th>波</th>__J10__</tr></thead><tbody>__BWT__</tbody></table>
<div class="note">每格基线 = 该格码数 ÷ 49，不是均匀分布。绿波里<b>没有尾 0 的码</b>（10/20/30/40 全不在绿波），红波里的尾 7 只有 07 一个码。<br><b>绿+尾9（39、49）z=+3.10</b>，实际 131 次 vs 期望 100.5 次，是 30 格里唯一超过多重比较线（z≈2.9）的格子。押这两码每期期望 +0.50，但 95% 不中，连错会长到 80 期以上，实战不可用。</div></div>

<div class="card"><h2><i></i>六、波 × 头 15 格</h2>
<table><thead><tr><th>波</th>__H5__</tr></thead><tbody>__BWH__</tbody></table>
<div class="note">绿波偏 2/3 头（23.1%/23.8%），蓝波偏 4 头（24.2%），红波偏 0 头（25.5%）—— 这些同样是码表结构造成的，不是开奖偏差：绿波的 2、3 头码本来就多。</div></div>

<div class="card"><h2><i></i>七、押波策略实测<span class="tag">walk-forward 全样本 1663 期</span></h2>
<table><thead><tr><th>策略</th><th>期数</th><th>均码</th><th>命中</th><th>保本</th><th>每期</th><th>净</th><th>连错</th></tr></thead>
<tbody>__STRAT__</tbody></table>
<div class="note">押 1 波平均 16.3 码，保本 34.78%。只有「押上期同波」和「上两期同波→押该波」是正的，分别 +0.24 和 +0.58/期，z 都不够 1.5。所有「固定押某波」和「追热/押冷」全部为负。</div></div>

<div class="card"><h2><i></i>八、2026 年分段<span class="tag">348 期</span></h2>
<div class="flexrow">
<div><table><thead><tr><th>策略</th><th>均码</th><th>命中</th><th>保本</th><th>每期</th></tr></thead>
<tbody>__S26__</tbody></table></div>
<div><table><thead><tr><th>30码叠加</th><th>均码</th><th>命中</th><th>保本</th><th>每期</th></tr></thead>
<tbody>__S26B__</tbody></table></div>
</div>
<div class="note">2026 年「押上期同波」38.22% 对保本 34.84%，+1.59/期，是因为今年红波开得多；全样本只有 +0.24。30 码 ∩ 上期同波压到 10 码时 +1.71，但这套叠加在全样本上是 −0.07（38池 ∩ 同波），两边对不上。</div></div>

<div class="card"><h2><i></i>九、结论与今晚用号</h2>
<div class="note" style="margin:0 0 10px">波色本身不能当独立打法：押 1 波保本 34.78%，最正的策略只有 36%，连错 16 期。它唯一的价值是当过滤器，把 30 码压成 10 码。</div>
<div style="font-size:12px;color:#8b949e;margin-bottom:5px">上期（348期）特码 <b style="color:#ff6b6b">__LAST__ = __LASTW__波</b> → 按同波延续押红波 __NRED__ 码</div>
<div class="nums">__RED__</div>
<div style="font-size:12px;color:#8b949e;margin:12px 0 5px">30 码（38池 ∩ 杀3/9尾）∩ 红波 → __N10__ 码<span class="tag">保本 21.36%</span></div>
<div class="nums">__X10__</div>
<div class="warn">十码这版口径只有 348 期支撑（命中 25.00%、每期 +1.71、连错 12）。全样本上波色与 38 池叠加是 −0.07，并不成立。当成窄口尝试，不要当稳定打法。</div>
</div>
<div class="sub" style="text-align:center;margin-top:6px">数据源 ao_draws.json / hk_draws.json / mat_tail2.txt · 生成于 2026-12-15</div>
</div></body></html>"""

rep = {
    '__D0__': D['meta']['d0'], '__D1__': D['meta']['d1'],
    '__N__': str(D['meta']['n']), '__N26__': str(D['meta']['n26']),
    '__DROWS__': drows, '__TROWS__': trows,
    '__CHI1__': '{:.2f}'.format(D['trans']['chi']), '__DF1__': str(D['trans']['df']),
    '__P1__': '{:.3f}'.format(D['trans']['p']),
    '__CHI2__': '{:.2f}'.format(D['trans']['chi2']), '__DF2__': str(D['trans']['df2']),
    '__P2__': '{:.3f}'.format(D['trans']['p2']),
    '__NCOMP__': str(len(D['comp'])),
    '__CHI3__': '{:.2f}'.format(D['comp_chi']['chi']), '__DF3__': str(D['comp_chi']['df']),
    '__P3__': '{:.3f}'.format(D['comp_chi']['p']),
    '__CHI4__': '{:.2f}'.format(D['hk_chi']['chi']), '__DF4__': str(D['hk_chi']['df']),
    '__P4__': '{:.3f}'.format(D['hk_chi']['p']),
    '__COMP__': comp_html, '__HK__': hk_html,
    '__J10__': j10, '__BWT__': bw_html, '__H5__': h5, '__BWH__': bwh_html,
    '__STRAT__': srows(D['strat']), '__S26__': srows(D['s26']), '__S26B__': srows(D['s26b']),
    '__LAST__': '{:02d}'.format(plan['last']), '__LASTW__': plan['lastw'],
    '__NRED__': str(len(plan['red'])), '__RED__': red,
    '__N10__': str(len(plan['x10'])), '__X10__': x10,
}
for k, v in rep.items():
    html = html.replace(k, v)
open('波色实测统计.html', 'w', encoding='utf-8').write(html)
print('OK', len(html), 'remaining placeholders:', [x for x in rep if '__' + x.strip('_') + '__' in html])
