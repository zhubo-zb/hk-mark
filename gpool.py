# -*- coding: utf-8 -*-
CSS="""
*{box-sizing:border-box}
body{margin:0;padding:14px 11px 40px;background:#0f1116;color:#e8eaf0;line-height:1.5;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}
.wrap{max-width:760px;margin:0 auto}h1{font-size:17px;margin:0 0 3px}
.sub{font-size:12px;color:#7d8494;margin-bottom:12px}
.hero{background:linear-gradient(135deg,#2a1519,#161a20);border:1px solid #3d2028;border-radius:14px;padding:15px;margin-bottom:11px;text-align:center}
.hero .n{font-size:26px;font-weight:800;color:#ff6b7a;letter-spacing:-.5px;line-height:1.25}
.hero .t{font-size:11.5px;color:#8fa3bf;margin-top:6px;line-height:1.7}
.hero .k{display:flex;gap:5px;margin-top:10px}
.hero .k div{flex:1;background:#12161b;border-radius:8px;padding:7px 2px}
.hero .k b{display:block;font-size:13px;font-variant-numeric:tabular-nums}
.hero .k span{font-size:8px;color:#6f7686}
.card{background:#171a21;border:1px solid #232833;border-radius:12px;padding:12px;margin-bottom:10px}
.ttl{font-size:13px;font-weight:600;margin-bottom:4px}
.desc{font-size:10.5px;color:#767d8d;margin-bottom:8px}
table{width:100%;border-collapse:collapse;font-size:10.5px}
th,td{padding:6px 2px;border-bottom:1px solid #1c2029;text-align:center}
th{color:#7d8494;font-weight:500;font-size:9px}
td.l{text-align:left;color:#c9d0dd}td.v{font-weight:700;font-variant-numeric:tabular-nums;text-align:right}
.note{font-size:10.5px;color:#6b7280;margin-top:9px;line-height:1.85}
.key{background:#12161b;border-radius:8px;padding:10px;font-size:12px;line-height:1.95;color:#c9d0dd}
.warn{background:#241a15;border-color:#3a2a1e}.warn .ttl{color:#f0b27a}
.good{background:#14261c;border-color:#24402f}.good .ttl{color:#58d68d}
.bad{background:#241518;border-color:#3d2028}.bad .ttl{color:#ff6b7a}
.eq{text-align:center;font-size:13px;font-weight:700;padding:10px 6px;color:#e0b341;letter-spacing:.3px}
.bar{height:22px;border-radius:5px;display:flex;overflow:hidden;margin:8px 0 4px;font-size:9px;font-weight:700}
.bar div{display:flex;align-items:center;justify-content:center;color:#0b0d11}
"""

BODY="""
<div class="wrap">
<h1>号模型能不能帮选肖</h1>
<div class="sub">复刻 38 码池实测 2436 期 · 六肖对照 20 组随机池 · 1:48 口径</div>

<div class="hero">
<div class="n">帮不上，信息量为零</div>
<div class="t">38 码池摊到 12 肖，2436 期里<br>一个肖都没被完整排除</div>
<div class="k">
<div><b>2436/2436</b><span>覆盖 12 肖</span></div>
<div><b>0</b><span>被排空的肖</span></div>
<div><b>0</b><span>能收缩的肖数</span></div>
<div><b>78.61%</b><span>池命中</span></div>
</div>
</div>

<div class="card bad">
<div class="ttl">一、先说为什么必然如此</div>
<div class="key">
要让一个肖被<b>完整排除</b>，它 4 个号（本命肖 5 个）必须全部落进那 11 个排除码里。<br><br>
11 码最多排空 <b>2 个肖</b>（4+4=8，剩 3 码凑不出第三个 4 码肖）。<br><br>
也就是说：<b>38 码池最好也只能给你「10 肖」。</b>
</div>
<div class="eq">38 码 ＝ 10 肖（40 码）− 2 码</div>
<div class="note">同一个号码集合，叫它「38 码」还是叫它「10 肖」，命中率是<b>同一个数</b>。<br>
换成肖的视角不产生任何新信息，只是换个说法。</div>
</div>

<div class="card warn">
<div class="ttl">二、实测：2436 期，覆盖肖数从来没变过</div>
<table>
<tr><th style="text-align:left">统计项</th><th>结果</th></tr>
<tr><td class="l">覆盖肖数 = 12</td><td class="v">2436 期（100%）</td></tr>
<tr><td class="l">覆盖肖数 = 11 或 10</td><td class="v">0 期</td></tr>
<tr><td class="l">有肖被完整排除</td><td class="v" style="color:#ff6b7a">0 期</td></tr>
<tr><td class="l">38 码池命中</td><td class="v">1915 / 2436 = 78.61%</td></tr>
<tr><td class="l">池内肖集命中</td><td class="v">2436 / 2436 = 100%</td></tr>
</table>
<div class="note">池内肖集命中 100% —— 因为池覆盖全部 12 肖，等于「押全部肖」。<br>
<b>百分百命中，但一点信息都没有。</b></div>
</div>

<div class="card">
<div class="ttl">三、硬试一次：拿池的排除比例去挑六肖</div>
<div class="desc">每肖算「被排除码数 ÷ 该肖总码数」，按这个比例排序选 6 肖，与冷肖基准对照</div>
<table>
<tr><th style="text-align:left">做法</th><th>六肖命中</th><th>对基准</th></tr>
<tr><td class="l">冷肖基准（不碰池）</td><td class="v">52.79%</td><td>—</td></tr>
<tr><td class="l">押「被排除比例最低」的 6 肖</td><td class="v">50.57%</td><td style="color:#ff6b7a">−2.22</td></tr>
<tr><td class="l">押「被排除比例最高」的 6 肖</td><td class="v">49.63%</td><td style="color:#ff6b7a">−3.16</td></tr>
<tr><td class="l">冷肖 6 肖，换掉被排除最多的 2 肖</td><td class="v">50.90%</td><td style="color:#ff6b7a">−1.89</td></tr>
<tr><td class="l">冷肖 6 肖，换掉被排除最少的 2 肖</td><td class="v">52.13%</td><td style="color:#ff6b7a">−0.66</td></tr>
</table>
<div class="note">四个方向全都没超过「什么都不做」。</div>
</div>

<div class="card bad">
<div class="ttl">四、关键对照：换成随机池，结果几乎一模一样</div>
<table>
<tr><th style="text-align:left">做法</th><th>真池</th><th>20 组随机池均值</th></tr>
<tr><td class="l">最低比例 6 肖</td><td>50.57%</td><td>50.95%</td></tr>
<tr><td class="l">最高比例 6 肖</td><td>49.63%</td><td>49.42%</td></tr>
</table>
<div class="note">随机乱排 11 码，和真池的效果差不到 0.4 个点，方向还反着。<br><br>
<b>这就是判死的一刀：真池的肖信息 ≈ 噪声。</b>号码模型的这点 alpha 全落在「哪些号」上，落到「哪些肖」上就摊平了。</div>
</div>

<div class="card">
<div class="ttl">五、顺带算个账：38 码池本身在 1:48 下也不赚</div>
<table>
<tr><th style="text-align:left">项目</th><th>数值</th></tr>
<tr><td class="l">38 码打平线（38÷48）</td><td class="v">79.17%</td></tr>
<tr><td class="l">复刻池实测</td><td class="v">78.61%</td></tr>
<tr><td class="l">余量</td><td class="v" style="color:#ff6b7a">−0.56</td></tr>
</table>
<div class="note">按每注成本 38、赔 48 算，复刻版是负期望。<br>
你原版 38 码池若真在 82%，余量是 +2.83 —— 那是号码层面的本事，<b>但它出不了肖，因为它只有 11 个排除位</b>。</div>
</div>

<div class="card good">
<div class="ttl">六、那什么才真的有用</div>
<div class="key">
选 6 肖 ＝ 排除 6 肖 ＝ 得排掉 <b>24～29 码</b>。<br><br>
38 码池只排 11 码，<b>差了整整一倍多</b>。这不是调参能补的，是任务本身不同：<br><br>
· 号模型问「这 11 个号不会开」<br>
· 肖模型问「这 6 个肖不会开」，等价于「这 24 码不会开」<br><br>
<b>所以：别指望拿号池去收敛肖。两条线各走各的。</b>
</div>
<div class="note">唯一能沾边的用法我也实测了：选完 6 肖，只押其中<b>进了 38 码池</b>的号 —— 均码从 25.00 压到 <b>20.17</b>（省 4.83 码），命中从 52.79% 掉到 <b>42.98%</b>（掉 9.81 点）。<br><br>单注余量反而略好（+0.71 → +0.96，因为省了 4.83 码成本），但命中崩到 43%，两期方案按这个走连败会迅速拉长。<b>不推荐，尤其你要的是压连败。</b></div>
</div>
</div></body></html>
"""
html=('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
      '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
      '<title>号模型 vs 选肖</title><style>'+CSS+'</style></head><body>'+BODY)
open("号模型能不能帮选肖.html","w",encoding="utf-8").write(html)
print("ok",len(html)//1024,"KB","dbl",html.count("%%"))
