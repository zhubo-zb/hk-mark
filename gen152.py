import json, math
d = json.load(open('leak.json'))
def row(tag, x, note, cls=''):
    return (f"<tr class={cls}><td>{tag}</td><td>{x['n']}</td><td class='b'>{x['hit']:.2f}%</td>"
            f"<td>{x['amt']:.2f}</td><td>{x['net']:+d}</td><td>{x['per']:+.2f}</td>"
            f"<td>{x['lng']}</td><td>{x['win']}/{x['mon']}</td><td class=sub2>{note}</td></tr>")
A=d['a']; B=d['b']; C=d['c']; D=d['d']
se = math.sqrt(C['hit']/100*(1-C['hit']/100)/C['n'])*100
lo, hi = C['hit']-1.96*se, C['hit']+1.96*se
be = C['amt']/47*100
bars = ''
for tag,x,col in [('全量建参（截图版）',A,'#ff7b72'),('前800期建参',B,'#d29922'),('前2200期建参',C,'#39c5cf'),('前800期·不救援',D,'#7ee787')]:
    w = x['hit']/50*100
    bars += (f"<div class=row><span class=lb>{tag}</span><div class=track>"
             f"<div class=fill style='width:{w:.1f}%;background:{col}'></div>"
             f"<div class=bl style='left:{x['amt']/47*100/50*100:.1f}%'></div></div>"
             f"<span class=vl style='color:{col}'>{x['hit']:.2f}%</span></div>")
html = f"""<!doctype html><html lang=zh><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>口径对照</title><style>
body{{background:#0f1115;color:#c9d1d9;font:14px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;margin:0;padding:16px}}
h1{{font-size:19px;color:#e6edf3;margin:0 0 4px}}
h2{{font-size:14px;color:#7ee787;margin:22px 0 8px;border-left:3px solid #2ea043;padding-left:8px}}
.sub{{color:#8b949e;font-size:12px;margin-bottom:10px;line-height:1.7}}
.card{{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:12px 14px;margin:10px 0}}
.card .t{{color:#8b949e;font-size:11px}} .card .v{{font-size:22px;font-weight:700}}
.grid{{display:grid;grid-template-columns:repeat(2,1fr);gap:8px}}
table{{width:100%;border-collapse:collapse;font-size:11.5px;background:#161b22;border-radius:8px;overflow:hidden}}
th{{background:#1c2128;color:#e6edf3;padding:7px 4px;text-align:left;font-size:10.5px;font-weight:600}}
td{{padding:6px 4px;border-top:1px solid #21262d}}
td.b{{color:#e6edf3;font-weight:700}} .sub2{{color:#6e7681;font-size:10px}}
.bad{{color:#ff7b72}} .good{{color:#7ee787}} .warn{{color:#e3b341}}
.row{{display:flex;align-items:center;gap:8px;margin:7px 0;font-size:11.5px}}
.lb{{width:118px;color:#8b949e;flex:none;font-size:11px}}
.track{{flex:1;height:16px;background:#0d1117;border-radius:4px;position:relative;overflow:hidden}}
.fill{{height:100%;border-radius:4px}}
.bl{{position:absolute;top:0;bottom:0;width:1.5px;background:#e6edf3;opacity:.75}}
.vl{{width:54px;text-align:right;font-weight:700;flex:none}}
.note{{background:#1c1410;border:1px solid #5a3a1a;border-left:3px solid #d29922;border-radius:8px;padding:11px 13px;font-size:12.5px;margin:10px 0}}
.note b{{color:#e3b341}}
.key{{background:#161b22;border:1px solid #21262d;border-left:3px solid #ff7b72;border-radius:8px;padding:11px 13px;font-size:12.5px;margin:10px 0}}
.key b{{color:#ff7b72}}
</style></head><body>
<h1>为什么"截图那版"是 +10578，我算的是 −697</h1>
<div class=sub>同一套算法、同一条救援规则（连错 2 期起补段）、同一个数据库。唯一改动的变量：<b>建参数的时候，允不允许看到后来的开奖</b>。</div>
<div class=grid>
<div class=card><div class=t>你截图那一版（全量建参）</div><div class=v good>+10578 注</div><div class=t>命中 {A['hit']:.2f}% · 均码 {A['amt']:.2f} · 最长连错 {A['lng']}</div></div>
<div class=card><div class=t>前 800 期建参（不知道后面）</div><div class=v bad>−1185 注</div><div class=t>命中 {B['hit']:.2f}% · 均码 {B['amt']:.2f} · 最长连错 {B['lng']}</div></div>
</div>
<h2>一、四个口径，只改"训练窗"这一个变量</h2>
<table><tr><th>口径</th><th>期数</th><th>命中</th><th>均码</th><th>净(注)</th><th>每期</th><th>最长连错</th><th>月赚</th><th>说明</th></tr>
{row('A 全量建参 → 全量回测', A, '用到未来，等于事后诸葛')}
{row('B 前800期建参 → 后1663期', B, '真实可执行，但是参数会老化')}
{row('C 前2200期建参 → 后263期', C, '干净前向，但样本只有 263 期')}
{row('D 前800期建参·不救援', D, '不救援做对照')}
</table>
<div class=key><b>A 和 B 之间只差一件事：建参数时有没有偷看后面的开奖。</b><br>
命中率从 {A['hit']:.2f}% 掉到 {B['hit']:.2f}%（差 {A['hit']-B['hit']:.1f} 个百分点），净额从 +10442 掉到 −1185，最长连错从 {A['lng']} 期变成 {B['lng']} 期。<br>
<b>那 1 万注，是"知道答案之后再押"赚出来的，不是策略赚出来的。</b>
</div>
<h2>二、命中率对照（白竖线 = 保本线）</h2>
{bars}
<div class=sub>柱长按命中率画，白线是各口径的保本线（均码 ÷ 47）。A 的柱子明显越过白线，B 的柱子明显在白线左边。</div>
<h2>三、为什么全量建参一定会虚高</h2>
<div class=note>这个策略的三块参数，全部是从历史开奖里"数"出来的：<br>
· <b>段选择</b>——哪个位序历史上最常开哪几段（PJ）<br>
· <b>码排序</b>——每个位序每个号码的历史开出频率（CR）<br>
· <b>救援补段</b>——生肖、港特后面最常跟哪几段（TOPS）<br>
如果这些统计把"待预测的那一期"也算进去，那它预测的就不是未来，是过去。<b>尤其救援：连错之后要补哪个段，答案本来就在统计里，等于照着结果补。</b>
</div>
<h2>四、C 这一行是正数，能不能信</h2>
<table><tr><th>项目</th><th>数值</th></tr>
<tr><td>命中率</td><td class=b>{C['hit']:.2f}%</td></tr>
<tr><td>保本线</td><td>{be:.2f}%</td></tr>
<tr><td>95% 置信区间</td><td>{lo:.2f}% ~ {hi:.2f}%</td></tr>
<tr><td>保本线是否落在区间内</td><td class=warn>是（{lo:.1f} < {be:.1f} < {hi:.1f}）</td></tr>
<tr><td>样本量</td><td>{C['n']} 期 ≈ 8.7 个月</td></tr></table>
<div class=note><b>不显著。</b>263 期太短，标准误就有 {se:.2f} 个百分点，保本线整个落在置信区间里。这一行看起来赚 +1.26/期，但没法说它是真赚——同样的策略换 263 期窗口，结果可以在 −3 到 +5 之间跳。<br>
要判断一个方案，至少得看 1000 期以上，而 1000 期以上、不偷看未来的口径，只有 B（−1185）和 D（+800）。
</div>
<h2>五、结论</h2>
<div class=key>把"偷看未来"关掉之后，救援这条线是 <b>−1185 注 / 1663 期</b>；同样区间不救援是 <b>+800 注</b>。<br>
所以救援不是"从亏变赚"，而是<b>把一个本来略赚的 13 码方案，改造成一个确定亏的方案</b>。截图里那个 +10578，扣掉偷看未来的部分就没了。</div>
</body></html>"""
open('口径对照.html','w').write(html)
print('ok', len(html), 'tr', html.count('<tr'))
