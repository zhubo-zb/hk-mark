# -*- coding: utf-8 -*-
rows=[("冷肖·50期",51.96,51.96),("冷肖·5期",51.29,0),("冷肖·20期",51.16,0),("离上期最远",50.93,0),
("冷肖·10期",50.85,0),("平码冷·10期",50.62,0),("遗漏最久",50.40,0),("特码×7",50.36,0),
("平码热·5期",50.27,0),("平码热·20期",50.18,0),("本命肖",50.18,0),("同波色",50.18,0),
("六害",50.04,0),("日支同气",50.04,0),("上期平码肖",49.78,0),("特码×2",49.73,0),
("六冲",49.69,0),("对肖跨6",49.69,0),("热肖·20期",49.64,0),("平码冷·20期",49.64,0),
("三合",49.64,0),("遗漏最近",49.60,0),("特码×3",49.60,0),("日支生",49.60,0),
("异波色",49.51,0),("同日支肖",49.47,0),("平码热·10期",49.29,0),("六合",49.24,0),
("连出上期肖",49.20,0),("平码最大+最小",49.20,0),("平码和",49.11,0),("日干同气",49.07,0),
("热肖·10期",48.98,0),("平码冷·5期",48.93,0),("特尾对应肖",48.93,0),("日干生",48.89,0),
("热肖·5期",48.80,0),("平码最大−最小",48.80,0),("上期空平码肖",48.67,0),("特码+1",48.31,0),
("斜肖±1",48.04,0),("热肖·50期",47.91,0),("离上期最近",47.82,0)]
trs=""
for nm,v,_ in rows:
    c="#ff6b7a" if v>=51.5 else ("#6b7280" if v>=50 else "#8a93a6")
    w=(v-47)/6*100
    trs+=f'<tr><td class="l">{nm}</td><td class="v" style="color:{c}">{v:.2f}%</td><td class="bar"><span style="width:{w:.0f}%;background:{c}"></span></td></tr>'

html=f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>走势六肖</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;padding:14px 12px 36px;background:#0f1116;color:#e8eaf0;line-height:1.55;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}}
.wrap{{max-width:880px;margin:0 auto}}h1{{font-size:17px;margin:0 0 3px}}
.sub{{font-size:12px;color:#7d8494;margin-bottom:12px}}
.card{{background:#171a21;border:1px solid #232833;border-radius:12px;padding:13px;margin-bottom:11px}}
.ttl{{font-size:13px;font-weight:600;margin-bottom:2px}}.desc{{font-size:11px;color:#767d8d;margin-bottom:8px}}
.note{{font-size:11px;color:#6b7280;margin-top:9px;line-height:1.8}}
.big{{font-size:12px;color:#c9d0dd;line-height:1.85}}.big b{{color:#ff6b7a}}
.hero{{background:linear-gradient(135deg,#1e2a3a,#171a21);border:1px solid #2a3a52;border-radius:14px;padding:15px;margin-bottom:12px;text-align:center}}
.hero .n{{font-size:30px;font-weight:800;color:#58d68d;font-variant-numeric:tabular-nums;letter-spacing:-1px}}
.hero .t{{font-size:11px;color:#8fa3bf;margin-top:2px}}
.three{{display:flex;gap:6px;margin:8px 0 2px}}
.three div{{flex:1;background:#12151b;border-radius:8px;padding:9px 4px;text-align:center}}
.three b{{display:block;font-size:14px;font-variant-numeric:tabular-nums}}
.three span{{font-size:9px;color:#6f7686}}
table{{width:100%;border-collapse:collapse;font-size:10px}}
th,td{{padding:4px 3px;border-bottom:1px solid #1c2029;text-align:center}}
th{{color:#7d8494;font-weight:500;font-size:9px}}
td.l{{text-align:left;color:#c9d0dd}}td.v{{font-weight:700;font-variant-numeric:tabular-nums;text-align:right;width:52px}}
td.bar{{width:44%;padding-left:5px}}
td.bar span{{display:block;height:5px;border-radius:3px;opacity:.75}}
.hl{{background:#1c222c;border-left:3px solid #58d68d;padding:10px 12px;border-radius:0 8px 8px 0;margin:9px 0;font-size:12px;line-height:1.85}}
.warn{{background:#241a1c;border-left:3px solid #ff6b7a;padding:10px 12px;border-radius:0 8px 8px 0;margin:9px 0;font-size:12px;line-height:1.85}}
.ladder{{font-size:11px}}
.ladder div{{display:flex;justify-content:space-between;padding:6px 0;border-bottom:1px solid #1c2029}}
.ladder b{{color:#ff6b7a;font-variant-numeric:tabular-nums}}
</style></head><body><div class="wrap">
<h1>走势 + 六肖</h1>
<div class="sub">41 条走势规则全测 · 2248 期 · 结论和数字一起给你</div>

<div class="hero">
<div class="n">82.21%</div>
<div class="t">6 肖（冷肖选法）× 2 期 + 第 2 期补 1 肖<br>这是"结合走势"能到 80% 以上的唯一组合</div>
</div>

<div class="card">
<div class="ttl">一、先把走势的份量称清楚</div>
<div class="desc">同样买 6 肖（25 号），选法不同，命中率差多少？</div>
<div class="three">
<div><b style="color:#58d68d">53.38%</b><span>买最冷的 6 肖</span></div>
<div><b style="color:#8a93a6">51.51%</b><span>固定 6 肖</span></div>
<div><b style="color:#ff6b7a">49.64%</b><span>买最热的 6 肖</span></div>
</div>
<div class="big" style="margin-top:8px">
冷 &gt; 固定 &gt; 热，<b>总共差 3.74 个点</b>。方向是一致的：<b>追热一定更差</b>。<br><br>
但冷肖只比固定高 <b>1.87 个点</b>，z = +1.77。7 年里 5 年赢、1 年平、1 年输（2020 输 11 个点）。<br>
<b>这是个弱信号，不是强信号。</b>它不值 30 个点，只值 2 个点。
</div>
</div>

<div class="card">
<div class="ttl">二、41 条走势规则，逐条实测</div>
<div class="desc">每期按该规则给 12 肖打分，取前 6 肖，看 2248 期命中</div>
<table>
<tr><th style="text-align:left">走势规则（取前 6 肖）</th><th>命中率</th><th></th></tr>
{trs}
</table>
<div class="note">红＝超过固定基准 51.51% · 灰＝持平 · 深灰＝低于基准<br><br>
41 条里只有 1 条（冷肖50）超过基准 0.45 个点以上，最好的 51.96%。<br>
<b>热肖类全部排在底部</b>——追热的 4 个参数（5/10/20/50 期）全部低于固定组合，最差 47.91%。
</div>
</div>

<div class="card">
<div class="ttl">三、不要整组换，只换 1–2 个最热的肖</div>
<div class="desc">保留固定 6 肖的主体，把里面最热的 1–2 个换成最冷的</div>
<div class="ladder">
<div><span>换 0 个（纯固定）</span><b>51.51%</b></div>
<div><span>换 1 个最热 → 最冷</span><b>52.62%</b></div>
<div><span>换 2 个最热 → 最冷</span><b>52.67%</b></div>
<div><span>换 3 个</span><b>52.31%</b></div>
<div><span>换 5 个（等于全换）</span><b>49.15%</b></div>
</div>
<div class="hl">
换 1–2 个能拿 +1.1 个点，而且比整组换冷更稳——因为主体没动。<br>
换 5 个反而掉到 49.15%，全换就把固定组合的优势丢了。
</div>
</div>

<div class="card">
<div class="ttl">四、6 肖过 80% 的完整阶梯</div>
<div class="desc">冷肖选 6 肖 × 2 期，第 1 期没中才在第 2 期补</div>
<div class="ladder">
<div><span>6 肖 × 2 期，不补</span><b>77.76%</b></div>
<div><span>+ 补 1 肖</span><b>82.21%</b></div>
<div><span>+ 补 2 肖</span><b>86.03%</b></div>
<div><span>+ 补 3 肖</span><b>90.84%</b></div>
</div>
<div class="note">补 0 是 77.76%，差 2.2 个点到 80。补 1 个肖就过了，而且只在第 1 期失手时才补，平均只多花 0.24 个肖。</div>
</div>

<div class="card">
<div class="ttl">五、如果不坚持 6 肖</div>
<div class="desc">同样带冷肖选法，10 肖（41 号）单期就过 80%</div>
<div class="three">
<div><b style="color:#58d68d">85.59%</b><span>10 肖冷肖<br>单期</span></div>
<div><b style="color:#8a93a6">83.94%</b><span>10 肖固定<br>单期</span></div>
<div><b style="color:#58d68d">98.22%</b><span>10 肖冷肖<br>2 期</span></div>
</div>
<div class="big" style="margin-top:8px">
10 肖单期 85.59%，两期 98.22%。<br>
<b>这是全套里唯一单期就稳过 80% 的方案</b>，代价是 41 个号。
</div>
</div>

<div class="card">
<div class="ttl">六、把话说全</div>
<div class="warn">
走势在 6 肖上只值 <b>1.87 个点</b>（z=1.77，分年 5 胜 1 平 1 负），不是强信号。<br>
真正让它过 80% 的，仍然是"2 期 + 补 1 肖"这个结构，不是走势本身。
</div>
<div class="big">
所以"结合走势"能给你的，是这三样：<br><br>
<b>1.</b> 别追热 —— 追热的 4 个参数全输，最差 47.91%。这一条最实在。<br>
<b>2.</b> 固定组里换掉 1–2 个最热的肖 —— +1.1 个点，最稳。<br>
<b>3.</b> 冷肖选 6 肖 × 2 期 + 补 1 肖 —— <b>82.21%</b>，这是你要的那个数。<br><br>
走势给不了 30 个点。号码给不了。只有"多买几个号"和"多叠几期"给得了。
</div>
</div>
</div></body></html>"""
open("走势六肖.html","w",encoding="utf-8").write(html)
print("ok",len(html))
