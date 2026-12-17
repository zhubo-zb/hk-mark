import json
d = json.load(open('stat13r.json'))
rec = d['rec']; n = d['n']; ok = d['ok']; net = d['net']; amt = d['amt']
sub = {}
for kind in ('normal','rescue'):
    s = [x for x in rec if x['kind']==kind]
    o = sum(x['hit'] for x in s); a = sum(x['n'] for x in s)
    sub[kind] = (len(s), a/len(s), 100*o/len(s), a/len(s)/47*100, o*47-a, (o*47-a)/len(s))
# 同批 13 码
d13 = json.load(open('stat13.json'))
# 分段
srows = ''
for s in d['seg200']:
    cls = 'cold' if s[6] < 0 else 'hot'
    srows += (f"<tr><td>{s[0]} ~ {s[1]}</td><td>{s[2]}</td><td>{s[4]:.2f}%</td><td>{s[7]:.1f}</td>"
              f"<td class='{cls}'>{s[5]:+d}</td><td class='{cls}'>{s[6]:+.2f}</td></tr>")
dist = {int(k): v for k, v in d['dist'].items()}
mx = d['longest']; mxv = max(dist.values())
drows = ''
for L in range(1, mx+1):
    c = dist.get(L, 0)
    drows += f"<tr><td>连错 {L} 期</td><td>{c} 次</td><td><div class=bar style=width:{int(100*c/mxv)}%></div></td><td>{L*c} 期</td></tr>"
drows += f"<tr class=tot><td>合计</td><td>{sum(dist.values())} 次</td><td></td><td>{sum(L*c for L,c in dist.items())} 期</td></tr>"
mh = {int(k): v for k, v in d['miss_head'].items()}; hh = {int(k): v for k, v in d['hit_head'].items()}
tm = sum(mh.values()); th = sum(hh.values())
hrows = ''
for g in range(5):
    mr = 100*mh.get(g,0)/tm; hr = 100*hh.get(g,0)/th; gap = hr-mr
    hrows += (f"<tr><td>{g} 头</td><td>{mh.get(g,0)}</td><td>{mr:.1f}%</td><td>{hh.get(g,0)}</td><td>{hr:.1f}%</td>"
              f"<td class='{'hot' if gap>0 else 'cold'}'>{gap:+.1f}</td></tr>")
mons = d['mons'][-18:]
mrow = ''
for m in mons:
    v = d['mon'][m]; nn, oo, aa = v[0], v[1], v[2]; netm = oo*47-aa
    mrow += (f"<tr><td>{m}</td><td>{nn}</td><td>{aa/nn:.1f}</td><td>{100*oo/nn:.2f}%</td>"
             f"<td class='{'cold' if netm<0 else 'hot'}'>{netm:+d}</td><td class='{'cold' if netm<0 else 'hot'}'>{netm/nn:+.2f}</td></tr>")
lp = d['lpos']; seg = rec[max(0, lp-mx+1):lp+1]
xrow = ''
for i, x in enumerate(seg):
    xrow += (f"<tr class=miss><td>−{mx-i}</td><td>{x['d']}</td><td>{x['hs']:02d}</td><td class=b>{x['a']:02d}</td>"
             f"<td>{x['n']}</td><td>{x['a']//10} 头</td><td>{'救援' if x['kind']=='rescue' else '正常'}</td></tr>")
rrow = ''
cur = 0
for x in rec[-110:]:
    cur = 0 if x['hit'] else cur+1
    cls = 'hit' if x['hit'] else 'miss'
    codes = (f"<span class=dim>{' '.join('%02d'%c for c in x['cd'][:13])}</span>" +
             (f" <span class=add>+{' '.join('%02d'%c for c in x['cd'][13:])}</span>" if len(x['cd'])>13 else ''))
    rrow += (f"<tr class={cls}><td>{x['d']}</td><td>{x['pos']}</td><td>{x['hs']:02d}</td><td class=b>{x['a']:02d}</td>"
             f"<td>{codes}</td><td>{x['n']}</td><td>{'中' if x['hit'] else '错'}</td><td>{cur}</td></td></tr>")
html = f"""<!doctype html><html lang=zh><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>救援版统计</title><style>
body{{background:#0f1115;color:#c9d1d9;font:14px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;margin:0;padding:16px}}
h1{{font-size:19px;color:#e6edf3;margin:0 0 4px}}
h2{{font-size:14px;color:#7ee787;margin:22px 0 8px;border-left:3px solid #2ea043;padding-left:8px}}
.sub{{color:#8b949e;font-size:12px;margin-bottom:10px;line-height:1.7}}
.kpi{{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin:12px 0}}
.k{{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:10px 12px}}
.k span{{display:block;color:#8b949e;font-size:11px}} .k b{{font-size:17px}}
.good{{color:#7ee787}} .bad{{color:#ff7b72}}
table{{width:100%;border-collapse:collapse;font-size:12px;background:#161b22;border-radius:8px;overflow:hidden;margin-bottom:10px}}
th{{background:#1c2128;color:#e6edf3;font-weight:600;padding:7px 5px;text-align:left;font-size:11px}}
td{{padding:5px;border-top:1px solid #21262d}}
td.b{{color:#e6edf3;font-weight:600}} .cold{{color:#ff7b72}} .hot{{color:#7ee787}}
.hit td{{background:#12261a}} .hit td:last-child{{color:#7ee787}}
.miss td{{background:#1f1416}}
tr.tot td{{border-top:2px solid #30363d;color:#e3b341;font-weight:600}}
.bar{{height:9px;background:linear-gradient(90deg,#ff7b72,#d29922);border-radius:4px;min-width:2px}}
.note{{background:#161b22;border:1px solid #21262d;border-left:3px solid #d29922;border-radius:8px;padding:11px 13px;font-size:12.5px;margin:10px 0}}
.note b{{color:#e3b341}}
.dim{{color:#6e7681}} .add{{color:#d29922}}
</style></head><body>
<h1>救援版 · 完整统计（连错 2 期起补段）</h1>
<div class=sub>规则：平时 13 码（11 池内 + 2 池外）；连错 2 期起，按生肖 / 港特再补 3+连错 段，段数越多补得越多。walk-forward 1600 期，每折只用之前数据。<br>赔率 47 倍。保本线随每期码数浮动。</div>
<div class=kpi>
<div class=k><span>命中率</span><b class=bad>37.38%</b></div>
<div class=k><span>平均每期码数</span><b class=bad>18.00</b></div>
<div class=k><span>每期净</span><b class=bad>−0.44 注</b></div>
<div class=k><span>月净 · 总净</span><b class=bad>−13 · −697</b></div>
<div class=k><span>最长连错</span><b class=good>10 期</b></div>
<div class=k><span>连错 2 期以上</span><b>218 次</b></div>
</div>
<h2>一、把 1600 期拆成两半看，问题一下就出来了</h2>
<table><tr><th>状态</th><th>期数</th><th>均码</th><th>命中</th><th>保本线</th><th>净(注)</th><th>每期</th></tr>
<tr><td>正常期（13 码）</td><td>{sub['normal'][0]}</td><td>{sub['normal'][1]:.2f}</td><td class='b'>{sub['normal'][2]:.2f}%</td><td>{sub['normal'][3]:.2f}%</td><td class='cold'>{sub['normal'][4]:+d}</td><td class='cold'>{sub['normal'][5]:+.2f}</td></tr>
<tr><td>救援期（连错 2 期起）</td><td>{sub['rescue'][0]}</td><td>{sub['rescue'][1]:.2f}</td><td class='b'>{sub['rescue'][2]:.2f}%</td><td>{sub['rescue'][3]:.2f}%</td><td class='cold'>{sub['rescue'][4]:+d}</td><td class='cold'>{sub['rescue'][5]:+.2f}</td></tr></table>
<div class=note><b>救援期自己在亏，而且亏得更多。</b>补段之后平均押到 <b>27.37 个码</b>，保本线跟着抬到 <b>58.23%</b>，命中率只有 56.55%——<b>差 1.68 个点</b>，每期 −0.79 注。<br>
也就是说，"多押码"这件事把保本线抬得比命中率还快。补的那些段本身没带来额外信息，只是把成本抬上去了。
</div>
<h2>二、同一批 1600 期：13 码 · 救援版</h2>
<table><tr><th>方案</th><th>命中</th><th>均码</th><th>保本线</th><th>净(注)</th><th>每期</th><th>月净</th><th>最长连错</th></tr>
<tr><td>13 码（不救援）</td><td class='good'>{100*d13['ok']/d13['n']:.2f}%</td><td>13.00</td><td>27.66%</td><td class='good'>+{d13['net']}</td><td class='good'>+{d13['net']/d13['n']:.2f}</td><td class='good'>+{d13['net']/d13['n']*30:.0f}</td><td>12 期</td></tr>
<tr><td>救援版</td><td class=bad>{100*ok/n:.2f}%</td><td class=bad>{amt/n:.2f}</td><td>—</td><td class=bad>{net:+d}</td><td class=bad>{net/n:+.2f}</td><td class=bad>{net/n*30:+.0f}</td><td class=good>10 期</td></tr></table>
<div class=note><b>这一行对照是本页最该看的：</b>救援把最长连错从 12 压到 10，代价是月净从 <b>+15 变成 −13</b>，一个月差 28 注。<br>
换句话说，<b>用 28 注/月，买了 2 期连错长度。</b>这不是"救援救命"，是"花钱买心理安慰"。
</div>
<h2>三、分段：8 段里只有 3 段赚</h2>
<table><tr><th>区间</th><th>期数</th><th>命中</th><th>均码</th><th>净(注)</th><th>每期</th></tr>{srows}</table>
<div class=sub>最差是 2025-02~2025-09，命中 35.50% 但均码飙到 19.8，每期 −3.07——那 200 期正是救援被反复触发的阶段。</div>
<h2>四、连错长度（压到 10 期以内，但次数没少）</h2>
<table><tr><th>长度</th><th>出现次数</th><th></th><th>累计期数</th></tr>{drows}</table>
<div class=note>1–2 期的短串有 {dist.get(1,0)+dist.get(2,0)} 次，看着比 13 码版"顺"；但 3 期以上仍 {sum(c for L,c in dist.items() if L>=3)} 次、5 期以上 {sum(c for L,c in dist.items() if L>=5)} 次。<b>救援真正压掉的是最长的尾巴（12→10），中间的连错一次不少。</b>
</div>
<h2>五、错在哪：按开奖头</h2>
<table><tr><th>开奖头</th><th>错时次数</th><th>错时占比</th><th>中时次数</th><th>中时占比</th><th>差</th></tr>{hrows}</table>
<div class=sub>结构和 13 码版一样：0 头是唯一打得准的头，1 头、2 头是主要失血点。补段之后这一点没变——因为补的段大多是"没押过的段"，不代表猜对了头。</div>
<h2>六、最近 18 个月</h2>
<table><tr><th>月份</th><th>期数</th><th>均码</th><th>命中</th><th>净(注)</th><th>每期</th></tr>{mrow}</table>
<h2>七、最长那次 {mx} 连错，逐期</h2>
<table><tr><th>序号</th><th>日期</th><th>港特</th><th>开出</th><th>当期码数</th><th>开头</th><th>状态</th></tr>{xrow}</table>
<div class=sub>能看到码数一路从 13 涨上去：连错越久补得越多，但每一期还是没中——补进来的段跟开奖号没关系。</div>
<h2>八、最近 110 期明细</h2>
<div class=sub><span class=dim>灰字</span>是 13 码主体，<span class=add>橙字</span>是救援补进来的码。</div>
<table><tr><th>日期</th><th>位</th><th>港特</th><th>开出</th><th>当期号码</th><th>码数</th><th>结果</th><th>连错</th></tr>{rrow}</table>
</body></html>"""
open('救援版统计2.html', 'w').write(html)
print('ok', len(html), 'tr', html.count('<tr'))
