# -*- coding: utf-8 -*-
CSS="""
*{box-sizing:border-box}
body{margin:0;padding:14px 11px 40px;background:#0f1116;color:#e8eaf0;line-height:1.5;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}
.wrap{max-width:760px;margin:0 auto}h1{font-size:17px;margin:0 0 3px}
.sub{font-size:12px;color:#7d8494;margin-bottom:12px}
.hero{background:linear-gradient(135deg,#241a15,#161a20);border:1px solid #3a2a1e;border-radius:14px;padding:15px;margin-bottom:11px;text-align:center}
.hero .n{font-size:20px;font-weight:800;color:#f0b27a;line-height:1.35}
.hero .t{font-size:11.5px;color:#a89484;margin-top:7px;line-height:1.75}
.hero .k{display:flex;gap:5px;margin-top:10px}
.hero .k div{flex:1;background:#12161b;border-radius:8px;padding:7px 2px}
.hero .k b{display:block;font-size:12.5px;font-variant-numeric:tabular-nums}
.hero .k span{font-size:8px;color:#6f7686}
.card{background:#171a21;border:1px solid #232833;border-radius:12px;padding:12px;margin-bottom:10px}
.ttl{font-size:13px;font-weight:600;margin-bottom:4px}
.desc{font-size:10.5px;color:#767d8d;margin-bottom:8px}
table{width:100%;border-collapse:collapse;font-size:10px}
th,td{padding:5px 2px;border-bottom:1px solid #1c2029;text-align:center}
th{color:#7d8494;font-weight:500;font-size:8.5px}
td.l{text-align:left;color:#c9d0dd}td.v{font-weight:700;font-variant-numeric:tabular-nums;text-align:right}
.note{font-size:10.5px;color:#6b7280;margin-top:9px;line-height:1.85}
.key{background:#12161b;border-radius:8px;padding:10px;font-size:12px;line-height:1.95;color:#c9d0dd}
.warn{background:#241a15;border-color:#3a2a1e}.warn .ttl{color:#f0b27a}
.good{background:#14261c;border-color:#24402f}.good .ttl{color:#58d68d}
.bad{background:#241518;border-color:#3d2028}.bad .ttl{color:#ff6b7a}
.pos{color:#58d68d}.neg{color:#ff6b7a}.mu{color:#8a93a6}
"""

BODY="""
<div class="wrap">
<h1>杀肖公式能不能提高命中</h1>
<div class="sub">22 个杀手全测 2428 期 · 训练/测试分段检验 · 1:48 口径</div>

<div class="hero">
<div class="n">命中提不动，只能把码摊薄</div>
<div class="t">22 个公式最好的杀错 6.96%，但扛不过样本外检验<br>拿去优化六肖，命中 53.29% → 53.13%，没变</div>
<div class="k">
<div><b>6.96%</b><span>最佳单杀错</span></div>
<div><b>22 次</b><span>多重比较</span></div>
<div><b>+0.27</b><span>余量提升</span></div>
<div><b>±1.99</b><span>噪声范围</span></div>
</div>
</div>

<div class="card warn">
<div class="ttl">一、22 个杀肖公式的杀错率（基线 8.33%）</div>
<table>
<tr><th style="text-align:left">公式</th><th>杀错</th><th>z</th></tr>
<tr><td class="l">杀上期-1（上期肖的前一位）</td><td class="v pos">6.96%</td><td class="pos">−2.45</td></tr>
<tr><td class="l">杀近5期最热</td><td class="v pos">7.17%</td><td class="pos">−2.08</td></tr>
<tr><td class="l">杀上上上期</td><td class="v">7.41%</td><td>−1.64</td></tr>
<tr><td class="l">杀近10期最热</td><td class="v">7.70%</td><td>−1.13</td></tr>
<tr><td class="l">杀上期-2</td><td class="v">7.74%</td><td>−1.05</td></tr>
<tr><td class="l">杀上期（连肖）</td><td class="v">7.87%</td><td>−0.83</td></tr>
<tr><td class="l">杀上期六冲</td><td class="v">8.48%</td><td>+0.27</td></tr>
<tr><td class="l">杀近10期最冷</td><td class="v">8.94%</td><td>+1.08</td></tr>
<tr><td class="l">杀上期三合1</td><td class="v neg">9.18%</td><td class="neg">+1.52</td></tr>
<tr><td class="l">杀期数%12</td><td class="v neg">9.43%</td><td class="neg">+1.96</td></tr>
<tr style="background:#241518"><td class="l" style="color:#ff6b7a">杀本命肖</td><td class="v neg">10.79%</td><td class="neg">+4.38</td></tr>
</table>
<div class="note">看着有东西：杀上期-1 的 6.96%，z=−2.45，p≈0.007。<br><br>
<b>但这是从 22 个公式里挑出来的最好那个。</b>22 次比较做 Bonferroni 校正，p 变成 0.16，<b>不显著</b>。<br><br>
最后一行更值得看：<b>杀本命肖 10.79%，z=+4.38</b> —— 杀本命是明确的反向信号，本命该押不该杀。</div>
</div>

<div class="card bad">
<div class="ttl">二、样本外一验，就散了</div>
<div class="desc">2020-2023 训练 → 2024-2026 测试</div>
<table>
<tr><th style="text-align:left">公式</th><th>训练杀错</th><th>测试杀错</th><th>测试z</th></tr>
<tr><td class="l">杀近5期最热</td><td>9.02%</td><td class="v pos">4.79%</td><td class="pos">−4.18</td></tr>
<tr><td class="l">杀近10期最热</td><td>9.09%</td><td class="v pos">5.92%</td><td class="pos">−2.85</td></tr>
<tr><td class="l">杀上上上期</td><td>8.21%</td><td>6.39%</td><td>−2.29</td></tr>
<tr><td class="l">杀上期</td><td>8.36%</td><td>7.24%</td><td>−1.29</td></tr>
<tr style="background:#241518"><td class="l" style="color:#ff6b7a">杀上期-1（全样本最好）</td><td>6.60%</td><td class="v neg">7.42%</td><td>−1.07</td></tr>
</table>
<div class="note"><b>这就是判死的地方。</b><br><br>
全样本第一名「杀上期-1」：训练 6.60%，测试反而升到 7.42% —— 衰减。<br><br>
「杀近5期最热」：训练 9.02%（比基线还差），测试 4.79%（好得离谱）—— <b>完全反向</b>。<br><br>
一个公式在训练期差、测试期神，说明那是<b>时间段的运气</b>，不是公式的本事。拿这种东西去下注，等于用上一段的历史去赌下一段。</div>
</div>

<div class="card">
<div class="ttl">三、真要杀：杀几个，剩几个押</div>
<div class="desc">把低错率的公式叠加，杀掉的肖不再押，剩余全押</div>
<table>
<tr><th style="text-align:left">组合</th><th>命中</th><th>均码</th><th>余量</th></tr>
<tr><td class="l">杀 1 个（剩 11 肖）</td><td>93.04%</td><td>44.92</td><td class="neg">−0.55</td></tr>
<tr><td class="l">杀 2 个（剩 10 肖）</td><td>86.16%</td><td>41.06</td><td class="pos">+0.63</td></tr>
<tr><td class="l">杀 3 个（剩 9 肖）</td><td>81.10%</td><td>38.63</td><td class="pos">+0.62</td></tr>
<tr><td class="l">杀 4 个（剩 8 肖）</td><td>77.72%</td><td>36.84</td><td class="pos">+0.97</td></tr>
<tr style="background:#14261c"><td class="l" style="color:#58d68d">杀 5 个（剩 7 肖）</td><td class="v">71.33%</td><td>33.44</td><td class="pos">+1.66</td></tr>
<tr><td class="l">杀 6 个（剩 6 肖）</td><td>69.36%</td><td>32.63</td><td class="pos">+1.38</td></tr>
</table>
<div class="note">余量最高是杀 5 个剩 7 肖，+1.66。看着比六肖的 +1.07 好。<br><br>
<b>但斜率错了。</b>杀 1 个余量 −0.55，杀 5 个 +1.66 —— 这不是越杀越准，是<b>码数从 44.9 降到 33.4，成本降得比命中快</b>。同样的曲线在纯随机杀肖上也会出现。<br><br>
命中 71.33% 的 1.96 倍标准误是 ±1.81，跟 +1.07 差 0.59，<b>在噪声里</b>。</div>
</div>

<div class="card bad">
<div class="ttl">四、直接接到六肖上：命中一点没动</div>
<table>
<tr><th style="text-align:left">做法</th><th>命中</th><th>均码</th><th>余量</th></tr>
<tr><td class="l">基准 cold6（不杀）</td><td>53.29%</td><td>25.00</td><td>+1.212</td></tr>
<tr><td class="l">杀上期-1 后取冷 6</td><td>53.34%</td><td>24.92</td><td>+1.411</td></tr>
<tr><td class="l">杀 2 个后取冷 6</td><td>53.13%</td><td>24.79</td><td class="pos">+1.481</td></tr>
<tr><td class="l">杀 3 个后取冷 6</td><td>52.51%</td><td>24.74</td><td>+0.980</td></tr>
</table>
<div class="note">你问的「能不能提高命中」——<b>答案是 53.29% → 53.13%，没提高。</b><br><br>
原因很简单：<b>杀的肖本来就不在冷 6 里。</b>冷 6 是近 10 期最冷的，而好公式杀的是最热的，两拨根本不是同一批肖。<br><br>
唯一变化是均码从 25.00 降到 24.79（杀的肖恰好是本命时省 5 码），余量 +0.27。<b>这是省钱，不是变准。</b></div>
</div>

<div class="card good">
<div class="ttl">五、结论</div>
<div class="key">
<b>不能提高命中。三个原因，一个比一个硬：</b><br><br>
1. 22 个公式里最好的 z=−2.45，多重比较校正后 p=0.16，本身就不显著。<br><br>
2. 样本外检验直接反向：全样本第一名的公式，训练 6.60% → 测试 7.42%。<br><br>
3. 接到六肖上，杀的肖和冷 6 根本不重叠，命中 53.29% → 53.13%。
</div>
<div class="note"><b>唯一有真实价值的一条</b>：杀本命肖的杀错率 10.79%（z=+4.38），是全表最差。反过来说，<b>本命肖该押，不该杀</b>。<br>
这跟上一轮「留马」是同一个结论，两套独立算法互相印证了。<br><br>
真要杀肖，就别在「杀几个」上做文章，那是拿码数换命中率的平移，不是提升。</div>
</div>
</div></body></html>
"""
html=('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
      '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
      '<title>杀肖公式</title><style>'+CSS+'</style></head><body>'+BODY)
open("杀肖公式能不能提高命中.html","w",encoding="utf-8").write(html)
print("ok",len(html)//1024,"KB","dbl",html.count("%%"))
