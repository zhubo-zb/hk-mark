# -*- coding: utf-8 -*-
import json
rows=json.load(open("mathopt.json"))
W,H=340,200;L=34;R=14;T=18;B=34
def X(k): return L+(k-1)/11*(W-L-R)
def Y(v): return H-B-(v/100)*(H-B-T)
s=[f'<svg viewBox="0 0 {W} {H}" width="100%" style="display:block">']
for gv in [0,25,50,75,100]:
    s.append(f'<line x1="{L}" y1="{Y(gv):.1f}" x2="{W-R}" y2="{Y(gv):.1f}" stroke="#252b36"/>')
    s.append(f'<text x="{L-4}" y="{Y(gv)+3.4:.1f}" fill="#7d8494" font-size="8" text-anchor="end">{gv}</text>')
for idx,col in [(2,"#ff6b7a"),(3,"#5b8def")]:
    pts=" ".join(f"{X(r[0]):.1f},{Y(r[idx]):.1f}" for r in rows)
    s.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="1.8" opacity=".9"/>')
    for r in rows:
        s.append(f'<circle cx="{X(r[0]):.1f}" cy="{Y(r[idx]):.1f}" r="2.2" fill="{col}"/>')
for k in [1,3,6,9,12]:
    s.append(f'<text x="{X(k):.1f}" y="{H-B+12:.1f}" fill="#7d8494" font-size="8" text-anchor="middle">{k}</text>')
s.append(f'<text x="{W/2}" y="{H-B+25:.1f}" fill="#5b6272" font-size="8" text-anchor="middle">买的肖数</text>')
s.append(f'<line x1="{L}" y1="{H-6}" x2="{L+9}" y2="{H-6}" stroke="#ff6b7a" stroke-width="2"/><text x="{L+13}" y="{H-3:.1f}" fill="#8b93a3" font-size="7.6">单期</text>')
s.append(f'<line x1="{L+45}" y1="{H-6}" x2="{L+54}" y2="{H-6}" stroke="#5b8def" stroke-width="2"/><text x="{L+58}" y="{H-3:.1f}" fill="#8b93a3" font-size="7.6">两期至少中一期</text>')
s.append("</svg>");CH="".join(s)

trs=""
for k,t1o,t1,t2o,t2,avg in rows[:]:
    d1=t1o-t1; d2=t2o-t2
    cls1="up" if abs(d1)>1 else "ok"
    cls2="up" if abs(d2)>1 else "ok"
    trs+=f'<tr><td>{k}</td><td>{avg:.0f}</td><td class="b">{t1o:.2f}%</td><td>{t1:.2f}%</td><td class="{cls1}">{d1:+.2f}</td><td class="b2">{t2o:.2f}%</td><td>{t2:.2f}%</td><td class="{cls2}">{d2:+.2f}</td></tr>'

html=f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>数学最优</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;padding:14px 12px 36px;background:#0f1116;color:#e8eaf0;line-height:1.55;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}}
.wrap{{max-width:880px;margin:0 auto}}h1{{font-size:17px;margin:0 0 3px}}
.sub{{font-size:12px;color:#7d8494;margin-bottom:12px}}
.card{{background:#171a21;border:1px solid #232833;border-radius:12px;padding:13px;margin-bottom:11px}}
.ttl{{font-size:13px;font-weight:600;margin-bottom:2px}}.desc{{font-size:11px;color:#767d8d;margin-bottom:8px}}
.note{{font-size:11px;color:#6b7280;margin-top:9px;line-height:1.8}}
.big{{font-size:12px;color:#c9d0dd;line-height:1.85}}.big b{{color:#ff6b7a}}
table{{width:100%;border-collapse:collapse;font-size:9.5px}}
th,td{{padding:4px 2px;text-align:center;border-bottom:1px solid #1e232c}}
th{{color:#7d8494;font-weight:500;font-size:8.4px}}
td.b{{color:#ff6b7a;font-variant-numeric:tabular-nums}}
td.b2{{color:#5b8def;font-variant-numeric:tabular-nums}}
td.up{{color:#ffb347}}td.ok{{color:#4d5361}}
.hl{{background:#1c222c;border-left:3px solid #ff6b7a;padding:10px 12px;border-radius:0 8px 8px 0;margin:9px 0;font-size:12px;line-height:1.8}}
</style></head><body><div class="wrap">
<h1>唯一能用的数学方法</h1>
<div class="sub">买几个肖 = 中几成 · 2448 期实测与理论逐项对上</div>

<div class="card">
<div class="ttl">一、先看一条规则</div>
<div class="hl">
49 个号分给 12 个肖：<b>当年本命肖占 5 个号，其余 11 肖各 4 个</b>。<br>
2026 马年，马 = 1、13、25、37、49；其余每肖 4 个。
</div>
<div class="big">
这不是玄学，是号码池的构造规则，写在开奖公告里。<br><br>
它带来一个白拿的好处：<b>同样买 6 肖，带上本命肖就是 25 个号（51.02%），不带只有 24 个（48.98%）</b>。差 2.04 个点，一分钱不多花。
</div>
</div>

<div class="card">
<div class="ttl">二、每年本命肖真的多出这么多号吗</div>
<table>
<tr><th style="text-align:left">年份</th><th>本命肖</th><th>出肖次数</th><th>实测</th><th>5/49</th></tr>
<tr><td style="text-align:left">2020</td><td>鼠</td><td>30 / 289</td><td class="b">10.38%</td><td>10.20%</td></tr>
<tr><td style="text-align:left">2021</td><td>牛</td><td>40 / 365</td><td class="b">10.96%</td><td>10.20%</td></tr>
<tr><td style="text-align:left">2022</td><td>虎</td><td>33 / 365</td><td class="b">9.04%</td><td>10.20%</td></tr>
<tr><td style="text-align:left">2023</td><td>兔</td><td>45 / 365</td><td class="b">12.33%</td><td>10.20%</td></tr>
<tr><td style="text-align:left">2024</td><td>龙</td><td>33 / 366</td><td class="b">9.02%</td><td>10.20%</td></tr>
<tr><td style="text-align:left">2025</td><td>蛇</td><td>32 / 365</td><td class="b">8.77%</td><td>10.20%</td></tr>
<tr><td style="text-align:left">2026</td><td>马</td><td>38 / 333</td><td class="b">11.41%</td><td>10.20%</td></tr>
</table>
<div class="note">七年平均 10.27%，理论 10.20%。上下摆是每年 300 多期的小样本波动，均值对得很死。</div>
</div>

<div class="card">
<div class="ttl">三、买 N 肖的上限</div>
{CH}
</div>

<div class="card">
<div class="ttl">四、逐项对账</div>
<table>
<tr><th>肖数</th><th>号数</th><th>单期实测</th><th>单期理论</th><th>差</th><th>两期实测</th><th>两期理论</th><th>差</th></tr>
{trs}
</table>
<div class="note">12 行，24 个数字，全部落在理论值 ±1.3 个点以内。最大偏差是 7 肖两期 +0.97——2448 期、1224 组，标准误约 1.0，等于零。<br><br>这条曲线就是天花板。<b style="color:#e8eaf0">往上没有空间</b>，因为 49 个号里你只买了这么多。</div>
</div>

<div class="card">
<div class="ttl">五、玄学能用的试完了，唯一"有用"的在这里</div>
<div class="big">
前面几轮把玄学全试过：六合、六冲、三合、六害、环形±1到±4、日干五行、日支五行、日支本肖、家野、天地、前后、阴阳、五行、本命肖年、4096 种分组穷举——<b>没有一条超过覆盖率</b>。<br><br>
但"本命肖"这一条，看起来像玄学，实际能用——因为它不是预测，是<b>号码池的分配规则</b>。5 个号就是比 4 个号多 25%，这是公告里写着的。
</div>
<div class="hl">
这是整套体系里唯一一条"确定有效"的规则。<br>
而且它不需要你看走势、不需要算，每年春节查一次生肖表就够了。
</div>
</div>

<div class="card">
<div class="ttl">六、落地怎么买</div>
<div class="big">
按目标命中率反推肖数（都带本命肖）：

单期 <b>51.02%</b> → 6 肖（25 号）<br>
单期 <b>59.18%</b> → 7 肖（29 号）<br>
单期 <b>75.51%</b> → 9 肖（37 号）<br><br>

要"两期至少中一期"：

<b>76.01%</b> → 6 肖 × 2 期<br>
<b>83.34%</b> → 7 肖 × 2 期<br>
<b>94.00%</b> → 9 肖 × 2 期<br><br>

想让两期更稳，只有两条路：加肖，或者加期。没有第三条。
</div>
</div>
</div></body></html>"""
open("数学最优方案.html","w",encoding="utf-8").write(html)
print("ok",len(html))
