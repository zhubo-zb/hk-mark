# -*- coding: utf-8 -*-
ex=[
 ("换肖组合","六肖 924 种全穷举","单期 51.84% 封顶","与随机无差"),
 ("换肖组合","两期各用不同肖（组合对）","78.76%，样本外 74.02%","过拟合"),
 ("换肖组合","每年用历史选最优押下一年","合并 74.88%","低于定死 77.70"),
 ("换肖组合","最近 2 年滚动挑最优","74.58%","更差"),
 ("动态选肖","12 种（热8窗/冷号/3热3冷/右邻等）","≤76.39%","无增益"),
 ("动态选肖","生肖跨度换肖","7 肖 75.74%","低于固定 77.70"),
 ("动态选肖","上期特肖环形窗口 ±1~±4","= 覆盖率","分布均匀"),
 ("动态选肖","日支本肖 / 六合 / 三合 / 冲 / 害","= 覆盖率，本肖 7.72%","低于 8.33"),
 ("网上方法","补肖法（上期未出肖挑6）","73.86%","−3.84"),
 ("网上方法","追热法（上期出过的肖挑6）","71.32%","−6.38"),
 ("网上方法","平码补肖","74.43%","−3.27"),
 ("网上方法","跟随 / 避开上期特肖","75.98%","−1.72"),
 ("五行","日干五行→特肖 卡方","p=0.473","无信号"),
 ("五行","日支五行→特肖 卡方","p=0.885","无信号"),
 ("五行","62 种五行关系子集","5 肖 66% / 7 肖 83.74%","低于同肖数固定"),
 ("五行","日干/日支 同气肖","18.79 / 21.90 vs 20.00 / 22.22","均低于理论"),
 ("统计检验","尾数→下期特肖","χ²=90.9 df=99 p=0.707","无"),
 ("统计检验","特肖单双 / 大小","p=0.186 / 0.894","无"),
 ("统计检验","上期特肖→本期（12×12）","χ²=86.1 df=121 p=0.993","无"),
 ("统计检验","连肖率","7.85% vs 8.33%","略低"),
 ("统计检验","环形位移 χ²","p=0.284","无"),
]
keep=[
 ("本命肖号码池","1/13/25/37/49 恒归当年本命肖","单期 51.02% vs 48.98%","规则自带，非规律"),
 ("底组+本命肖不剔","6 肖骨架，本命肖照加不删","80.39%（6.29 肖）","样本外 82.52%"),
 ("条件补肖 k=3","第1期空才补，补3个","90.93%（6.98 肖）","七年最低 86.34%"),
 ("环形补肖","空时补上期特肖左右各3，跳过锚自己","91.42%（6.98 肖）","与上者差 0.49，等价"),
]
rows=""
cat=""
for c,a,b,d in ex:
    if c!=cat:
        rows+=f'<tr class="grp"><td colspan="3">{c}</td></tr>'
        cat=c
    rows+=f'<tr><td class="a">{a}</td><td class="b">{b}</td><td class="d">{d}</td></tr>'
krows=""
for a,b,c,d in keep:
    krows+=f'<tr><td class="a"><b>{a}</b><span class="s">{b}</span></td><td class="c2">{c}</td><td class="d">{d}</td></tr>'

html=f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>总账</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;padding:14px 12px 36px;background:#0f1116;color:#e8eaf0;line-height:1.55;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}}
.wrap{{max-width:880px;margin:0 auto}}h1{{font-size:17px;margin:0 0 3px}}
.sub{{font-size:12px;color:#7d8494;margin-bottom:12px}}
.card{{background:#171a21;border:1px solid #232833;border-radius:12px;padding:13px;margin-bottom:11px}}
.card.no{{border-color:#2e2a30}}
.ttl{{font-size:13px;font-weight:600;margin-bottom:8px}}
.note{{font-size:11px;color:#6b7280;margin-top:9px;line-height:1.75}}
.kpi{{display:flex;gap:8px;margin-bottom:10px}}
.kpi div{{flex:1;background:#12151b;border-radius:8px;padding:9px 5px;text-align:center}}
.kpi b{{display:block;font-size:16px;font-variant-numeric:tabular-nums}}
.kpi span{{font-size:9.5px;color:#6f7686}}
table{{width:100%;border-collapse:collapse;font-size:10.5px}}
th,td{{padding:5px 4px;border-bottom:1px solid #1e232c;vertical-align:top}}
th{{color:#7d8494;font-weight:500;font-size:10px;text-align:left}}
tr.grp td{{color:#ffb347;font-size:10px;font-weight:600;padding:9px 4px 4px;border-bottom:none;letter-spacing:.5px}}
td.a{{color:#b9c0cf;line-height:1.5}}
td.a b{{color:#e8eaf0;font-weight:600;display:block;font-size:11px}}
td.a .s{{color:#6b7280;font-size:9.5px;display:block;margin-top:1px}}
td.b{{color:#8b93a3;font-size:10px;line-height:1.5;width:44%}}
td.d{{color:#6b7280;font-size:9.5px;text-align:right;white-space:nowrap}}
td.c2{{color:#ff6b7a;font-weight:700;font-variant-numeric:tabular-nums;font-size:11px;white-space:nowrap;width:30%}}
.big{{font-size:12px;color:#c9d0dd;line-height:1.85}}
.big b{{color:#ff6b7a}}
</style></head><body><div class="wrap">
<h1>总账</h1>
<div class="sub">六年 2448 期 · 全部试过的路</div>

<div class="kpi">
<div><b style="color:#6b7280">21</b><span>排除的路线</span></div>
<div><b style="color:#ff6b7a">4</b><span>留下的东西</span></div>
<div><b style="color:#58d68d">0.00</b><span>玄学增量</span></div>
</div>

<div class="card">
<div class="ttl">可以排除</div>
<table>
<tr><th>方法</th><th>结果</th><th style="text-align:right">差</th></tr>
{rows}
</table>
</div>

<div class="card">
<div class="ttl">留下的</div>
<table>
<tr><th>东西</th><th>成绩</th><th style="text-align:right">验证</th></tr>
{krows}
</table>
<div class="note">四条里只有第一条是"结构"（号码池规则自带），后三条全是"买多少、什么时候补"。没有一条是"猜哪个肖"。</div>
</div>

<div class="card no">
<div class="ttl">但"低"不等于"反着用"</div>
<div class="big">
日支本肖 7.72% 比 8.33% 低 0.61 个点——这不是叫你把日支肖划掉。<br><br>
2448 期、单肖、理论 8.33%，标准误是 0.56 个点。0.61 就是 <b>1.1 个标准差</b>，一百次抛硬币也能掷出这种偏差。<br><br>
连肖 7.68%（低 0.65）、跨 4 是 18.14%（高 1.47）、六合+害 23.33%（低 1.67）——全部在 2σ 以内。二十多个方向一起看，出来两三个 1-2σ 是必然的，那不是发现，是翻牌翻多了。<br><br>
真正能拿来用的偏离，至少要 3σ 以上、并且样本外还站得住。这六年里一个都没有。
</div>
</div>

<div class="card">
<div class="ttl">所以整件事的结论</div>
<div class="big">
<b>选哪几个肖，猜不出来。</b>所有"关系""跨度""五行""干支""冷热"的方向，实测都等于或者略低于随机覆盖率。<br><br>
<b>能控制的只有买多少。</b>号码覆盖率 6 肖 49–51%、7 肖 59%、8 肖 67%、10 肖 84%，按两期一叠算出来的就是现在这套 90.93%。<br><br>
90.93% 不是预测出来的，是 7 肖 + 空时补 3 个算出来的。换任何一个补肖顺序，结果在 89.7% 到 91.4% 之间晃，差的那一点半也全是噪声。
</div>
</div>

<div class="card">
<div class="ttl">下期</div>
<div class="note" style="margin-top:2px">
334 期 · 11-30 周一 · 戊申日<br>
<b style="color:#e8eaf0">7 肖：鼠 牛 虎 兔 龙 猪 马</b><br><br>
空了就 335 期补 3 个（看上期特肖左右各取 3，跳过已在组内的）。
</div>
</div>
</div></body></html>"""
open("总账.html","w",encoding="utf-8").write(html)
print("ok",len(html), "排除",len(ex),"保留",len(keep))
