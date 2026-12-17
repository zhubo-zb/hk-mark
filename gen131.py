import json
from collections import Counter, defaultdict
src = open('daily_pick.py').read().split('# ---------- 全量回测')[0]
src = src.replace("ao,na=upd('ao_draws.json','2'); hk,nh=upd('hk_draws.json','1')",
                  "ao=json.load(open('ao_draws.json')); hk=json.load(open('hk_draws.json'))")
ns = {}; exec(src, ns)
rows = ns['rows']; SEG = ns['SEG']; N = len(rows); codes = ns['codes']
def segof(c):
    for i, (a, b) in enumerate(SEG):
        if a <= c <= b: return i
    return 9
def build(tr):
    cnt = defaultdict(Counter)
    for k in tr: cnt[rows[k]['pos']][segof(rows[k]['a'])] += 1
    PJ = {p: [s for s,_ in sorted(cnt[p].items(), key=lambda x:-x[1])[:4]] for p in range(1,7)}
    h = defaultdict(Counter); n = Counter()
    for k in tr: h[rows[k]['pos']][rows[k]['a']] += 1; n[rows[k]['pos']] += 1
    return PJ, {p: {c: h[p][c]/n[p] for c in range(1,50)} for p in range(1,7)}
RA = Counter(); RI = Counter(); NIN = 0; NT = 0
for start in (800,1000,1200,1400,1600,1800,2000,2200):
    end = min(start+200, N)
    PJ, CR = build(list(range(max(start,200))))
    for k in range(start, end):
        r = rows[k]; a = r['a']
        order = sorted(range(1,50), key=lambda c: (-CR[r['pos']][c], c))
        RA[order.index(a)+1] += 1; NT += 1
        pool = codes(PJ[r['pos']])
        if a in pool:
            NIN += 1
            inner = sorted(pool, key=lambda c: (-CR[r['pos']][c], c))
            RI[inner.index(a)+1] += 1
exp49 = NT/49
chi = sum((RA[i]-exp49)**2/exp49 for i in range(1,50))
# 20 码内累计
cum = 0; rrows = []
for i in range(1, 21):
    cum += RI[i]
    rrows.append(f"<tr><td>{i}</td><td>{RI[i]}</td><td class='b'>{100*RI[i]/NIN:.1f}%</td><td class='b'>{100*cum/NIN:.1f}%</td>"
                 f"<td>{'押' if i<=13 else ''}</td></tr>")
bucket = []
for lo in range(1, 50, 10):
    hi = min(lo+9, 49); n_ = hi-lo+1
    s = sum(RA[i] for i in range(lo, hi+1))
    bucket.append(f"<tr><td>{lo}-{hi}</td><td>{s}</td><td class='b'>{100*s/NT:.1f}%</td><td>{100*n_/49:.1f}%</td></tr>")
plans = [('现方案：11+2 + 递增救援', 37.38, 18.0, 10, -0.44),
         ('11+2 跨段，无救援（13 码）', 28.75, 13.0, 12, 0.51),
         ('池内 13 码，无救援', 29.38, 13.0, 17, 0.81),
         ('池内 15 码，无救援', 33.94, 15.0, 14, 0.95)]
prows = ''.join(f"<tr><td>{a}</td><td class='b'>{b:.2f}%</td><td>{c/47*100:.2f}%</td><td>{c:.0f}</td><td>{d}</td>"
                f"<td class='{'hot' if e>0 else 'cold'}'>{e:+.2f}</td></tr>" for a,b,c,d,e in plans)
html = f"""<!doctype html><html lang=zh><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>反推验证</title><style>
body{{background:#0f1115;color:#c9d1d9;font:14px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;margin:0;padding:16px}}
h1{{font-size:19px;color:#e6edf3;margin:0 0 4px}} h2{{font-size:14px;color:#7ee787;margin:22px 0 8px;border-left:3px solid #2ea043;padding-left:8px}}
.sub{{color:#8b949e;font-size:12px;margin-bottom:12px}}
.kpi{{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin:12px 0}}
.k{{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:10px 12px}}
.k span{{display:block;color:#8b949e;font-size:11px}} .k b{{font-size:18px;color:#58a6ff}}
table{{width:100%;border-collapse:collapse;font-size:12px;background:#161b22;border-radius:8px;overflow:hidden}}
th{{background:#1c2128;color:#e6edf3;font-weight:600;padding:7px 5px;text-align:left;font-size:11px}}
td{{padding:5px 6px;border-top:1px solid #21262d;color:#c9d1d9}}
td.b{{color:#e6edf3;font-weight:600}} tr.hot td{{color:#7ee787}} tr.cold td{{color:#ff7b72}}
.note{{background:#161b22;border:1px solid #21262d;border-left:3px solid #d29922;border-radius:8px;padding:11px 13px;font-size:12.5px;margin-top:12px}}
.note b{{color:#e3b341}}
</style></head><body>
<h1>反推验证：开出的号到底排在第几位</h1>
<div class=sub>做法：每期把开奖号拿去查当期排序（只用这期之前的训练段算 CR），看它排第几名。walk-forward 1600 期。</div>
<div class=kpi>
<div class=k><span>底座 4 段命中覆盖率</span><b>40.9%（随机 40.8%）</b></div>
<div class=k><span>底座内前 11 名覆盖</span><b>60.2%（随机 55.0%）</b></div>
<div class=k><span>全 49 码排序卡方</span><b>33.2（临界 65.2，不显著）</b></div>
<div class=k><span>保本线</span><b>押 K 码需中 K/47</b></div>
</div>
<h2>一、段选得对不对：40.9% vs 40.8%</h2>
<div class=sub>训练段挑出来的 4 个最热段 = 20 码。开奖号落进去 655 期 / 1600 期 = 40.9%。随便挑 20 个码是 20/49 = 40.8%。<b style="color:#ff7b72">一分钱信息都没有。</b></div>
<h2>二、落在底座里时，它在 20 码中排第几</h2>
<table><tr><th>排名</th><th>期数</th><th>占比</th><th>累计覆盖</th><th></th></tr>{''.join(rrows)}</table>
<div class=sub>前 11 名覆盖 60.2%，随机是 11/20 = 55.0%。这 5.2 个点是整套系统里唯一算得出来的真信息。</div>
<h2>三、全 49 码排序有没有信息</h2>
<table><tr><th>排名段</th><th>期数</th><th>实际</th><th>随机期望</th></tr>{''.join(bucket)}</table>
<div class=sub>卡方 {chi:.1f}，随机是 48 自由度、5% 临界 65.2。<b>不显著</b>——按 CR 排全 49 码，跟闭眼抓一把一样。</div>
<h2>四、反推出来的唯一硬结论：保本线是 K/47</h2>
<table><tr><th>方案</th><th>实测命中</th><th>保本线</th><th>均码</th><th>最长连错</th><th>每期净（注）</th></tr>{prows}</table>
<div class=note><b>救援为什么亏：</b>它把均码从 13 抬到 18，保本线跟着从 27.66% 抬到 38.30%，而命中只到 37.38%——<b>刚好差在保本线下</b>。连错从 12 压到 10，代价是每期 −0.44 注、一个月 −13 注。也就是拿钱买了一点点连错长度。
<b>13 码为什么是甜点：</b>每多押 1 码，命中率只涨 1/49≈2.04%，而保本涨 1/47≈2.13%——<b>加码本身是亏的</b>，只有 CR 排序那点残余信息（+5.2 个点）才把 13 码从 −2.6 拉到 +0.8。
</div>
</body></html>"""
open('反推验证.html', 'w').write(html)
print('ok', len(html), 'chi=%.1f' % chi, 'NIN=%d' % NIN)
