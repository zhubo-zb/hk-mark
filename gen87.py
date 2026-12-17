import json
d=json.load(open('stat86.json'))
S=d['stat']; ONE=d['one']; L=d['last']
CSS="""
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0d1117;color:#c9d1d9;font-family:-apple-system,'Noto Sans SC',system-ui,sans-serif;padding:14px;max-width:1080px;margin:0 auto}
h1{font-size:19px;color:#f0f6fc;margin-bottom:4px}
.sub{color:#8b949e;font-size:12px;margin-bottom:14px}
.card{background:#161b22;border:1px solid #30363d;border-radius:10px;padding:14px;margin-bottom:12px}
.one{display:flex;gap:18px;align-items:center;flex-wrap:wrap}
.big{font-size:56px;font-weight:800;color:#f2c14e;line-height:1;letter-spacing:1px}
.lab{color:#8b949e;font-size:11px;letter-spacing:1px}
.cd{font-family:ui-monospace,monospace;color:#58a6ff;font-size:14px;line-height:1.9;word-spacing:3px}
.mi{color:#ff7b72;font-size:14px;margin-top:6px}
.mi2{color:#8b949e;font-size:12px;margin-top:3px}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:9px}
.k{background:#161b22;border:1px solid #30363d;border-radius:9px;padding:10px}
.kv{font-size:22px;font-weight:700;color:#f0f6fc}
.kv.g{color:#3fb950}.kv.r{color:#ff7b72}.kv.y{color:#f2c14e}
.kl{font-size:11px;color:#8b949e;margin-top:3px}
table{width:100%;border-collapse:collapse;font-size:12px}
th,td{padding:4px 6px;border-bottom:1px solid #21262d;color:#c9d1d9;text-align:left}
th{color:#8b949e;font-weight:600;position:sticky;top:0;background:#161b22}
.ok{color:#3fb950}.no{color:#ff7b72}.rs{color:#f2c14e}
.sc{max-height:420px;overflow:auto;border:1px solid #21262d;border-radius:8px}
.tag{font-size:10px;padding:1px 5px;border-radius:4px;background:#1f2937;color:#8b949e}
.tag.r{background:#3d1f22;color:#ff7b72}
h2{font-size:13px;color:#f0f6fc;margin:0 0 8px}
.note{font-size:12px;color:#8b949e;line-height:1.8}
"""

mon=''
for x in d['mon']:
    cls='ok' if x['net']>0 else 'no'
    mon+=f"<tr><td>{x['m']}</td><td>{x['n']}</td><td>{x['v']}</td><td>{x['hit']:.1f}%</td><td>{x['c']}</td><td class='{cls}'>{x['net']:+d}</td></tr>"

runs=''
for x in d['runs']:
    runs+=f"<tr><td>{x['a']} → {x['b']}</td><td>{x['n']} 期</td><td>{x['resc']} 期救援</td></tr>"

det=''
for x in reversed(d['det']):
    c='ok' if x['hit'] else 'no'
    tg="<span class='tag r'>救援</span>" if x['resc'] else "<span class='tag'>13码</span>"
    det+=(f"<tr><td>{x['d']}</td><td>{x['p']}</td><td>{x['pos']}</td><td>{x['g']}头/{x['hsp']:02d}</td>"
          f"<td>{x['k']}</td><td>{x['cs']}</td><td>{x['a']:02d}</td><td class='{c}'>{'中' if x['hit'] else '未中'}</td><td>{tg}</td></tr>")

kpi=[('命中率',f"{S['hit']:.2f}%",'g'),('均码',f"{S['avg']:.2f}",'y'),('净合计',f"{S['net']:+d}",'g'),
     ('月净',f"{S['mn']:.0f}",'g'),('赚月',f"{S['mwin']}/{S['mtot']}",''),('最长连错',f"{S['mx']}",'r'),
     ('连错≥6串',f"{S['c6']}",'r'),('救援期',f"{S['resc']}",'y')]


WF=[(800,1000,200,58,29.00,32.89,-497),(1000,1200,200,77,38.50,30.80,601),(1200,1400,200,70,35.00,35.17,-157),
    (1400,1600,200,78,39.00,39.05,-161),(1600,1800,200,85,42.50,37.76,295),(1800,2000,200,71,35.50,40.32,-614),
    (2000,2200,200,78,39.00,39.61,-216),(2200,2400,200,81,40.50,38.32,52)]
WFR=''.join(f"<tr class='{'g' if net>0 else 'r'}'><td>{a}–{b}</td><td>{n}</td><td>{k}</td><td>{h:.2f}%</td><td>{e:.2f}%</td><td>{net:+d}</td><td>{net/n:+.2f}</td></tr>" for a,b,n,k,h,e,net in WF)
TRI_R=[('环形位移','(特码−上期特码) mod 49，49 个桶','最大单桶 2.39σ（49 桶多重比较阈值 2.8）','无信号'),
('环距','min(d,49−d)，25 个桶','最大 1.89σ','无信号'),
('环形邻域','押上期号码 ±1/±2/±3（3/5/7 码）','命中 5.52/9.46/13.77%，比期望低 1.2σ','反向，无效'),
('7×7 矩阵','同格 / 同行 / 同列 / 异格对角','同行 −0.10σ，同列 +1.40σ，对角 −1.2σ','无信号'),
('行列位移','7×7 里的行位移、列位移各 7 个桶','最大 1.40σ / 1.60σ','无信号'),
('段环位移','10 个段排成环，位移 10 个桶','最大 2.14σ（阈值 2.6）','无信号'),
('码遗漏','49 码各自遗漏 0/1/2/3/4/5-7/8-11/12-19/20-29/30+ 期','最大偏差 +0.18pt，样本 8116，不显著','无信号'),
('段遗漏','10 段遗漏分 6 桶','排除准确率 87.3%（基线 90）','低于基线'),
('段方向','10 段的正负位移分 10 桶','87.9%（基线 90）','低于基线'),
('补 20-29','11+2 / 10+3 / 12+1 强制补 20-29','净 −44 / −298 / −199','更差'),
('强制分散','每段最多 2 / 3 / 4 码','净 −239 / −339 / −244，最长连错回到 10-11 期','更差'),
('剔冷码','剔掉训练段最冷 1-5 码','验证段 +14/+14/+14/+14/−30','噪声级'),
('减码','全 49 码按 CR 剪到 8/9/10/11/12 码','净 −1084/−896/−748/−157/+144；验证段全部更差','12 码接近，验证更差'),
('预警救援','上一期开在池外段就提前救援','命中 +1.3pt，净 −181，≥6 连串 13','不采纳')]
TRI=''.join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td><td class='r'>{d}</td></tr>" for a,b,c,d in TRI_R)
kp=''.join(f"<div class='k'><span class='kv {c}'>{v}</span><span class='kl'>{n}</span></div>" for n,v,c in kpi)
codes=' '.join('%02d'%c for c in ONE['codes'])
html=f"""<!doctype html><html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>澳彩特码·连错救援版统计</title>
<style>{CSS}</style></head><body>
<h1>澳彩特码 · 连错救援版统计</h1>
<div class="sub">全量 {S['n']} 期回测 · 平时 13 码，连错到 3 期自动补段救援 · 每期出手</div>

<div class="card one">
<div><span class="lab">第 {ONE['p']} 期 · 推一码</span><div class="big">{ONE['c']:02d}</div>
<div class="lab" style="margin-top:6px">pos{ONE['pos']} · 港{ONE['g']}头/特{ONE['hsp']:02d} · 训练命中 {100*ONE['cr']:.2f}%</div></div>
<div style="flex:1;min-width:260px"><span class="lab">本期 13 码</span><div class="cd">{codes}</div>
<div class="mi">谜面：一三得三，三生万物</div>
<div class="mi2">一解：串读「一三」即 13；二解：九九表「一三得三」落 3（03 也在 13 码内）</div></div>
</div>

<div class="grid">{kp}</div>
<div class="card" style="margin-top:12px"><h2>连错救援规则</h2><div class="note">
平时 13 码 = 11 个主段最优码 + 2 个池外跨段保险码（防段漂移）。<b>连错到 2 期就救援</b>，退回纯主段底座，补段数随连错深度递增（2 期 5 段、3 期 6 段、4 期起 7 段），平均 23.9 码；中一次立刻退回 13 码。<b>港头×尾增量为 0，已去掉</b>。<br>712 个救援期里，命中率从 38.2% 拉到 59.6%——这是这次动刀的地方。<br>
根因：港头→澳段映射会随时间翻转（港 4 头训练期 01-05 最热 13.3%、20-24 只 7.4%；验证期 25-29/45-49 各 13.1%、30-34 只剩 5.9%）。
</div></div>

<div class="card"><h2>试过的方向（{len(TRI_R)} 项，全部实测）</h2><div class="sc" style="max-height:340px">
<table><tr><th>方向</th><th>做法</th><th>实测结果</th><th>裁决</th></tr>{TRI}</table></div>
<div class="note" style="margin-top:8px">σ 阈值口径：49 桶多重比较峰值阈值 ≈2.8，10 桶 ≈2.6；没越过阈值的都当噪声。以上方向全部未采纳，线上仍是 11+2 + 递增救援。</div></div>
<div class="card"><h2>真实前瞻回测（walk-forward，1600 期）</h2><div class="sc" style="max-height:300px">
<table><tr><th>测试区间</th><th>期数</th><th>命中</th><th>命中率</th><th>随机期望</th><th>净</th><th>每期</th></tr>{WFR}</table></div>
<div class="note" style="margin-top:8px"><b>这一节必须看：</b>每折只用该折之前的数据重建全部参数（位置底座、码命中率、港头映射、救援段），不含任何未来信息。1600 期合计命中 598 期，随机期望 588 期，<b>净 −697 注，每期 −0.44 注，月净约 −13 注</b>。<br>
上面那个 +10578 是在全量 2463 期上一次性定参数得到的，位置底座这类结构带着"事后挑最好"的偏差，真前瞻看不到这部分收益。47 倍赔率对 49 分之一，等于每注先天 −4%，码越多亏越多。</div></div>
<div class="card"><h2>按月汇总（{S['mtot']} 个月，赚 {S['mwin']}）</h2><div class="sc">
<table><tr><th>月份</th><th>期数</th><th>中</th><th>命中率</th><th>注数</th><th>净</th></tr>{mon}</table></div></div>

<div class="card"><h2>连错 ≥6 期的错串（{S['c6']} 串，原 13 码版 68 串，救援版上线前 23 串）</h2><div class="sc">
<table><tr><th>起止</th><th>长度</th><th>其中救援期</th></tr>{runs}</table></div></div>

<div class="card"><h2>逐期明细（倒序，{S['n']} 期）</h2><div class="sc" style="max-height:560px">
<table><tr><th>日期</th><th>期</th><th>pos</th><th>港头/特</th><th>码数</th><th>买号</th><th>实开</th><th>结果</th><th>档</th></tr>{det}</table></div></div>
</body></html>"""
open('救援版统计.html','w').write(html)
print('ok',len(html),'bytes; 行数',html.count('<tr>'))
