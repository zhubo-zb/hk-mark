import json
from collections import defaultdict, Counter
rec = json.load(open('stat13.json'))['rec']
runs = []; cur = []
for x in rec:
    if x['hit']:
        if cur: runs.append(cur); cur = []
    else: cur.append(x)
if cur: runs.append(cur)
big = [r for r in runs if len(r) >= 10]
tot = sum(len(r) for r in big)
same = sum(1 for r in big for x in r if any(c//10 == x['a']//10 for c in x['cd']))
allsame = sum(1 for x in rec if any(c//10 == x['a']//10 for c in x['cd']))
nh1 = sum(1 for r in big for x in r if x['hs']//10 == x['a']//10)
nh2 = sum(1 for x in rec if x['hs']//10 == x['a']//10)
# 矩阵
m = defaultdict(lambda: [0,0])
for r in big:
    for x in r: m[(x['hs']//10, x['a']//10)][0] += 1
for x in rec: m[(x['hs']//10, x['a']//10)][1] += 1
mrows = ''
for h in range(5):
    t = ''
    for a in range(5):
        e_full = m[(h,a)][1]
        pct = 100*m[(h,a)][0]/tot
        base = 100*e_full/len(rec)
        cls = 'hi' if pct > base*1.5 and m[(h,a)][0] >= 4 else ('lo' if pct < base*0.6 and m[(h,a)][0] <= 2 else '')
        t += f"<td class={cls}>{m[(h,a)][0]}<span class=g>{pct:.1f}%</span><span class=b>/{base:.1f}%</span></td>"
    mrows += f"<tr><th>{h} 头</th>{t}</tr>"
# 港特连续
cnt = []; prev = None; c = 0
for x in rec:
    if x['hs'] == prev: c += 1
    else: c = 1; prev = x['hs']
    cnt.append(c)
g = defaultdict(list)
for x, k in zip(rec, cnt): g[min(k,6)].append(x)
krows = ''
for k in sorted(g):
    v = g[k]; o = sum(x['hit'] for x in v); nn = len(v)
    hr = 100*o/nn
    cls = 'lo' if hr < 27 else ('hi' if hr > 31 else '')
    krows += f"<tr><td>{k}{'+' if k==6 else ''} 期</td><td>{nn}</td><td>{o}</td><td class='{cls}'>{hr:.2f}%</td><td>{o*47-nn*13:+d}</td><td>{(o*47-nn*13)/nn:+.2f}</td></tr>"
# 逐期
body = ''
for r in big:
    L = len(r)
    body += (f"<tr class=seg><td colspan=8>{L} 连错 · {r[0]['d']} ~ {r[-1]['d']} · "
             f"这 {L} 期港特：{' '.join(sorted(set('%02d'%x['hs'] for x in r)))}</td></tr>")
    for i, x in enumerate(r):
        sh = any(c//10 == x['a']//10 for c in x['cd'])
        d = '同头有' if sh else '同头无'
        cls = 'ok' if sh else 'no'
        body += (f"<tr><td>−{L-i}</td><td>{x['d']}</td><td>p{x['pos']}</td>"
                 f"<td class=hk>{x['hs']:02d}</td><td class=hk2>{x['hs']//10} 头</td>"
                 f"<td class=au>{x['a']:02d}</td><td class=au2>{x['a']//10} 头</td>"
                 f"<td class={cls}>{d}</td></tr>")
html = f"""<!doctype html><html lang=zh><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>连错期头位对照</title><style>
body{{background:#0f1115;color:#c9d1d9;font:14px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;margin:0;padding:16px}}
h1{{font-size:18px;color:#e6edf3;margin:0 0 4px}}
h2{{font-size:14px;color:#7ee787;margin:22px 0 8px;border-left:3px solid #2ea043;padding-left:8px}}
.sub{{color:#8b949e;font-size:12px;margin-bottom:10px;line-height:1.7}}
.grid{{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin:10px 0}}
.c{{background:#161b22;border:1px solid #21262d;border-radius:9px;padding:10px 12px}}
.c .t{{color:#8b949e;font-size:10.5px}} .c .v{{font-size:19px;font-weight:700}}
table{{width:100%;border-collapse:collapse;font-size:11.5px;background:#161b22;border-radius:8px;overflow:hidden}}
th{{background:#1c2128;color:#e6edf3;padding:6px 4px;text-align:left;font-size:11px;font-weight:600}}
td{{padding:5px 4px;border-top:1px solid #21262d}}
.hk{{color:#79c0ff}} .hk2{{color:#79c0ff;font-size:11px}}
.au{{color:#f0883e;font-weight:600}} .au2{{color:#f0883e;font-size:11px}}
.ok{{color:#7ee787}} .no{{color:#ff7b72;font-weight:600}}
tr.seg td{{background:#1c2128;color:#e3b341;font-size:11px;padding:6px 5px}}
.hi{{background:#2d1a1a;color:#ff7b72}} .lo{{background:#12261a;color:#7ee787}}
.g{{font-size:9.5px;color:#8b949e;display:block}} .b{{font-size:9.5px;color:#6e7681;display:block}}
.note{{background:#1c1410;border-left:3px solid #d29922;border-radius:8px;padding:10px 12px;font-size:12.5px;margin:10px 0;color:#c9d1d9}}
.note b{{color:#e3b341}}
.key{{background:#161b22;border-left:3px solid #ff7b72;border-radius:8px;padding:10px 12px;font-size:12.5px;margin:10px 0}}
.key b{{color:#ff7b72}}
</style></head><body>
<h1>连错期的港头与澳彩号码</h1>
<div class=sub>取 walk-forward 1600 期里所有 ≥10 期的连错段，共 <b>10 段 {tot} 期</b>，逐期列出港彩特码头、澳彩特码、以及"开出的头有没有落在 13 码里"。</div>
<div class=grid>
<div class=c><div class=t>连错期：开出头落在码内</div><div class=v ok>{100*same/tot:.1f}%</div><div class=t>全期 {100*allsame/1600:.1f}%</div></div>
<div class=c><div class=t>连错期：港头 = 澳头（同头）</div><div class=v>{100*nh1/tot:.1f}%</div><div class=t>全期 {100*nh2/1600:.1f}%</div></div>
</div>
<div class=key><b>第一个数字是答案：</b>连错期只有 {100*same/tot:.1f}% 是"头押对了但号码没排到"，全期是 {100*allsame/1600:.1f}%。<br>
也就是说连错期里，<b>近三成是连头都没押准</b>（全期只有一成七）。押准头的那部分，问题在段内 11 个码的排序。<br>
第二个数字：港头等于澳头的比例，连错期 {100*nh1/tot:.1f}%、全期 {100*nh2/1600:.1f}%——<b>一模一样，同头没有任何信号。</b>
</div>
<h2>一、港头 → 澳头 分布（连错期 % ／ 全期基线 %）</h2>
<table><tr><th>港头＼澳头</th><th>0 头</th><th>1 头</th><th>2 头</th><th>3 头</th><th>4 头</th></tr>{mrows}</table>
<div class=sub>红底 = 比基线高 1.5 倍以上；绿底 = 只有基线六成以下。多数格子贴着基线，<b>没有稳定的"港某头必接澳某头"</b>。</div>
<h2>二、港特连续卡同一个号，会不会更容易错</h2>
<table><tr><th>港特已连续</th><th>期数</th><th>命中</th><th>命中率</th><th>净(注)</th><th>每期</th></tr>{krows}</table>
<div class=note>这条路也走不通：第 1 期 29.10%、第 2 期 28.60%、第 3 期 26.67%，但第 4 期又回到 35.71%。<b>不是单调下降，是随机波动。</b><br>
12 连错里港特确实卡号（2023-01 连 6 期都是 23、2025-11 连 7 期都是 08），但那是连错段<b>恰好落在</b>港特卡号的日历上，不是卡号造成连错。
</div>
<h2>三、10 段连错逐期明细</h2>
<table><tr><th>−</th><th>日期</th><th>位</th><th>港特</th><th>港头</th><th>澳特</th><th>澳头</th><th>开出头</th></tr>{body}</table>
<div class=sub>"同头有" = 开出的那个头，13 码里确实有那个头的码，只是号码没排到；"同头无" = 连那个头都没押。</div>
</body></html>"""
open('连错期头位对照.html','w').write(html)
print('ok', len(html), 'tr', html.count('<tr'))
