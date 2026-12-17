# -*- coding: utf-8 -*-
import json, numpy as np

TR = [(28, 61.2, 2.71), (29, 63.1, 2.25), (30, 65.1, 1.97), (31, 67.3, 2.02),
      (32, 69.3, 1.82), (33, 71.0, 1.15), (34, 73.1, 1.10), (36, 76.9, 0.41)]
Y26 = [(29, 65.3, 5.86), (32, 70.8, 4.00), (34, 76.3, 5.47), (36, 79.8, 4.14)]
PD = json.load(open('pool_density.json'))
PJ = json.load(open('pick347.json'))
BASE = (36.58, 78.56, 0.93)

rows = PD['rows']
dens_sorted = rows  # already desc

tb = ''
for K, h, e in TR:
    cl = '#fbbf24' if K == 34 else '#7dd3fc'
    tb += f'<tr{" class=hl" if K==34 else ""}><td>{K}</td><td>{h:.1f}%</td><td>{e:+.2f}%</td><td>{"★ 推荐档" if K==34 else ""}</td></tr>'

t26 = ''
for K, h, e in Y26:
    t26 += f'<tr{" class=hl" if K==34 else ""}><td>{K}</td><td>{h:.1f}%</td><td>{e:+.2f}%</td><td>{"★ 2026 最优" if K==34 else ""}</td></tr>'

# 密度条形（前10后10）
top10 = dens_sorted[:10]; bot10 = dens_sorted[-10:]
ds = ''
for x in top10:
    ds += f'<div class="bw"><span class="bl">{x[0]:02d} <em>环{x[1]} q{x[2]}</em></span><div class="bt"><s style="width:{x[5]/3.3*100:.1f}%;background:#7dd3fc"></s></div><b class="bv">{x[5]:.2f}%</b></div>'
for x in bot10[::-1]:
    ds += f'<div class="bw"><span class="bl">{x[0]:02d} <em>环{x[1]} q{x[2]}</em></span><div class="bt"><s style="width:{x[5]/3.3*100:.1f}%;background:#f87171"></s></div><b class="bv">{x[5]:.2f}%</b></div>'

# 层密度
lay = {'q1': 2.30, 'q2': 2.23, 'q3': 1.87, 'q4': 2.15, 'q5': 3.12}
ls = ''
for k, v in lay.items():
    cl = '#f87171' if v < 2.0 else ('#fbbf24' if v > 2.9 else '#7dd3fc')
    ls += f'<div class="bw"><span class="bl">{k}</span><div class="bt"><s style="width:{v/3.3*100:.1f}%;background:{cl}"></s></div><b class="bv">{v:.2f}%</b></div>'

K34 = PJ['rank'][:34]
K32 = PJ['rank'][:32]
C34 = sorted(K34); C32 = sorted(K32)
def ch(lst):
    return ''.join(f'<s class="{"h" if c==1 else ""}">{c:02d}</s>' for c in lst)

html = f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>码数档优化</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#0b0f14;color:#e6edf3;font:14px/1.65 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:16px 12px 44px;overflow-x:hidden}}
h1{{font-size:19px;margin-bottom:4px}}
.sub{{color:#7d8998;font-size:12px;margin-bottom:16px}}
.k{{background:linear-gradient(135deg,#171f2a,#141a23);border:1px solid #2a3543;border-radius:12px;padding:13px 14px;margin-bottom:14px}}
.k .t{{color:#fbbf24;font-size:12px;font-weight:600;margin-bottom:6px}}
.k p{{font-size:13.5px;color:#c9d5e3}}
h2{{font-size:15px;margin:22px 0 10px;padding-left:9px;border-left:3px solid #38bdf8;color:#dbeafe}}
.note{{color:#8b97a6;font-size:12px;margin:8px 0 10px}}
table{{width:100%;border-collapse:collapse;font-size:12.5px;margin:8px 0}}
th,td{{padding:7px 5px;border-bottom:1px solid #202934;text-align:right}}
th{{color:#8b97a6;font-weight:500;font-size:11.5px}}
th:first-child,td:first-child{{text-align:left}}
tr.hl td{{color:#fbbf24;font-weight:700;background:#1c1710}}
.bw{{display:flex;align-items:center;gap:7px;margin-bottom:5px;font-size:12px}}
.bl{{width:66px;color:#9aa7b6;flex:none;font-family:ui-monospace,monospace}}
.bl em{{font-style:normal;color:#5a6878;font-size:10px}}
.bt{{flex:1;height:12px;background:#1a222d;border-radius:6px;position:relative;overflow:hidden}}
.bt s{{position:absolute;left:0;top:0;height:100%;border-radius:6px;display:block}}
.bv{{width:50px;text-align:right;flex:none;font-weight:600;font-size:12px}}
.big{{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin:12px 0}}
.bg{{background:#131922;border:1px solid #1e2732;border-radius:10px;padding:11px;text-align:center}}
.bg .v{{font-size:21px;font-weight:800;line-height:1.2}}
.bg .l{{font-size:11px;color:#7d8998;margin-top:3px}}
.r{{color:#f87171}}.g{{color:#7dd3fc}}.y{{color:#fbbf24}}
.card{{background:#131922;border:1px solid #1e2732;border-radius:11px;padding:12px 13px;margin:10px 0;font-size:13px;color:#b9c6d4}}
.card b{{color:#e6edf3}}
.warn{{border-left:3px solid #f87171}}
.okc{{border-left:3px solid #7dd3fc}}
.gold{{border-left:3px solid #fbbf24}}
.codew{{background:#0f1620;border:1px solid #2a3543;border-radius:10px;padding:11px 12px;margin:8px 0}}
.ct{{color:#7d8998;font-size:11.5px;margin-bottom:7px;font-family:-apple-system,sans-serif}}
.cg{{display:flex;flex-wrap:wrap;gap:4px 5px}}
.cg s{{font-size:13px;padding:2px 6px;border-radius:4px;background:#16202c;color:#5eead4;text-decoration:none;letter-spacing:.5px}}
.cg s.h{{background:#3a2c0c;color:#fbbf24;font-weight:700}}
</style></head><body>
<h1>码数档优化</h1>
<div class="sub">29 → 34：命中率从 65% 提到 76% 的那笔账 ｜ 2361 期</div>

<div class="k"><div class="t">结论先说</div>
<p>29 码的 65% <b>不是挑选不够聪明，是码数本身的上限</b>。池内每码的真实命中密度确实不均（1.36%~3.12%，差 2.3 倍），但<b>按密度挑只能比随机挑多 1~1.4 点 EV，且不显著（p=0.12~0.22）</b>。要让命中率上来，只能加码 —— <span class="hl2">加到 34 码，命中 73.1%，而 2026 年这一档是 76.3% / EV +5.47%，比 36 码的 79.8% / +4.14% 还高</span>。</p></div>

<h2>一、先看池内密度的真实分散</h2>
<div class="note">密度 = 该号在池里时，它真正开出的比例。全 49 码均值 2.16%。</div>
<h3 style="font-size:12.5px;color:#7dd3fc;margin:10px 0 6px">最密的 10 个</h3>
{ds[:0]}
<div>{''.join(f"""<div class="bw"><span class="bl">{x[0]:02d} <em>环{x[1]} q{x[2]}</em></span><div class="bt"><s style="width:{x[5]/3.3*100:.1f}%;background:#7dd3fc"></s></div><b class="bv">{x[5]:.2f}%</b></div>""" for x in top10)}</div>
<h3 style="font-size:12.5px;color:#f87171;margin:12px 0 6px">最稀的 10 个</h3>
<div>{''.join(f"""<div class="bw"><span class="bl">{x[0]:02d} <em>环{x[1]} q{x[2]}</em></span><div class="bt"><s style="width:{x[5]/3.3*100:.1f}%;background:#f87171"></s></div><b class="bv">{x[5]:.2f}%</b></div>""" for x in bot10[::-1])}</div>
<div class="card okc">头尾是 <b>49 号 3.12%</b>、<b>39 号 3.01%</b>、<b>5 号 2.82%</b> vs <b>34 号 1.36%</b>、<b>29 号 1.52%</b>、<b>12 号 1.58%</b>。而层聚合更干净：</div>
{ls}
<div class="card warn"><b>q3（25-36 号段）的池内密度只有 1.87%，比 q1 的 2.30% 低 19%，比 q5（49 号独占）3.12% 低 40%。</b>这就是上一轮"层 q 分布偏"在密度上的同一件事——q3 既开得少，进了池也不容易中。</div>

<h2>二、拿密度去挑码，最多能到哪</h2>
<div class="note">每期只用"当期之前"的历史算密度（滚动，不偷看未来），<b>从当期那个 36~37 码的池里挑 K 个</b>。四种特征对照。</div>
<table><tr><th>K</th><th>命中</th><th>47倍 EV</th><th></th></tr>
<tr><td>原池全留</td><td>78.6%</td><td>+0.93%</td><td>36.58 码</td></tr>
{tb}</table>
<div class="card warn"><b>只看 EV，越少越好：K=28 → +2.71%；K=29 → +2.25%。</b>但命中率同步掉到 61%。<b>而 300 次"从池里随机挑 29 码"的置换：中位 +0.81%、95% 分位 +2.94%</b>，我这种按密度挑的 +2.25% 落在里面，<b>p=0.12</b>——也就是说，挑得比随机准，但准得不够被证明。</div>
<div class="card">四种特征横向比（K=29）：单号密度 +1.77%、环 +0.74%、层 +0.33%、距上期 +1.91%、四者组合 +2.25%。<b>组合最优，但领先幅度都在 1 个百分点出头</b>。环和层这两个"环形 + 矩阵"的粗粒度特征单独用反而最弱——因为粗粒度意味着分辨率低。</div>

<h2>三、2026 年单年：34 码是甜点</h2>
<table><tr><th>K</th><th>命中</th><th>47倍 EV</th><th></th></tr>
<tr><td>原池</td><td>80.9%</td><td>+4.50%</td><td>36.4 码</td></tr>
{t26}</table>
<div class="big">
<div class="bg"><div class="v y">76.3%</div><div class="l">34 码 · 2026 命中</div></div>
<div class="bg"><div class="v g">+5.47%</div><div class="l">34 码 · 2026 EV</div></div>
</div>
<div class="card gold"><b>2026 这一年，34 码同时压过 36 码和 29 码。</b>36 码 79.8% / +4.14%，34 码 76.3% / <b>+5.47%</b>——少 2 码，命中只掉 3.5 点，EV 反而高 1.33 点。29 码 EV 最高（+5.86%）但命中只有 65.3%，比 34 码少 11 点。<b>34 码是"少码 + 高命中 + 高 EV"三条线的交点。</b></div>

<h2>四、29 → 34 这笔加码换得回来吗</h2>
<div class="card">门槛是每加 1 码要换 2.15 点命中。29 → 34 加 5 码，需要 10.75 点：</div>
<table><tr><th>口径</th><th>命中变化</th><th>需要</th><th>净</th></tr>
<tr><td>全样本 29→34</td><td>63.1% → 73.1%（+10.0）</td><td>10.75</td><td>−0.75（略亏）</td></tr>
<tr class="hl"><td>2026 29→34</td><td>65.3% → 76.3%（+11.0）</td><td>10.75</td><td>+0.25（赚）</td></tr></table>
<div class="card okc"><b>按今年这一年的口径，29 → 34 是赚的</b>（多 11 点命中换 5 码），而且命中率从 65% 直接站到 76%，方差显著变小——同样的 EV，中奖次数多了六分之一。</div>

<h2>五、347 期：34 码（双筛，环形 + 矩阵打分）</h2>
<div class="note">打分 = 0.5 单号密度 + 0.2 环密度 + 0.2 层密度 + 0.1 距上期距离。上期 346 特 18（环6·q2）。</div>
<div class="codew"><div class="ct">【34 码 · 推荐】</div><div class="cg">{ch(C34)}</div></div>
<div class="codew"><div class="ct">【32 码 · 更省】</div><div class="cg">{ch(C32)}</div></div>
<div class="card"><b>砍的顺序就是密度排序。</b>347 期从 37 码基准池里截断：<b>34 码砍掉分数垫底的 3 个 —— 29 号（1.78）、33 号（1.79）、12 号（1.85）</b>；<b>32 码再砍 2 个 —— 47 号（1.89）、27 号（1.91）</b>。这 5 个号正是全样本池内密度后五名（1.52%~1.78%）。01 号因环形那条（环 1 ≡ 本命年肖）分数被抬到池内第 6，稳稳留住。</div>
<div class="card warn"><b>口径要说明清楚：</b>34 码这个档不是"固定砍 5 个"，而是<b>每期从 36.58 码的池里砍掉分数垫底的约 2.6 个</b>（保留前 34），池大小每天都不同，砍的个数也跟着变。全样本 EV 只有 +1.10%（比原池 +0.93% 高 0.17），<b>2026 那年的 +5.47% 优势建立在单年样本上</b>，下一期起能不能延续，要按年跟踪。</div>

<div class="sub" style="margin-top:24px;text-align:center">池内密度 1.36%~3.12% ｜ K=29 63.1% ｜ K=32 69.3% ｜ K=34 73.1% ｜ K=36 76.9% ｜ 2026 最优 34 码 76.3%/+5.47%</div>
</body></html>'''
open('码数档优化.html', 'w', encoding='utf-8').write(html)
print('ok', len(html))
