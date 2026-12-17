# -*- coding: utf-8 -*-
CSS="""
*{box-sizing:border-box}
body{margin:0;padding:14px 11px 40px;background:#0f1116;color:#e8eaf0;line-height:1.5;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}
.wrap{max-width:760px;margin:0 auto}h1{font-size:17px;margin:0 0 3px}
.sub{font-size:12px;color:#7d8494;margin-bottom:12px}
.hero{background:linear-gradient(135deg,#1b2130,#161a20);border:1px solid #2a3346;border-radius:14px;padding:15px;margin-bottom:11px;text-align:center}
.hero .n{font-size:20px;font-weight:800;color:#8fb8f0;line-height:1.35}
.hero .t{font-size:11.5px;color:#93a0b5;margin-top:7px;line-height:1.75}
.hero .k{display:flex;gap:5px;margin-top:10px}
.hero .k div{flex:1;background:#12161b;border-radius:8px;padding:7px 2px}
.hero .k b{display:block;font-size:12.5px;font-variant-numeric:tabular-nums}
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
.pick{background:#12161b;border-radius:8px;padding:10px;margin-top:7px}
.pick .r{color:#6f7686;font-size:9.5px;margin-bottom:3px}
.pick .s{font-weight:700;letter-spacing:1.5px;color:#58d68d;font-size:13px}
.pos{color:#58d68d}.neg{color:#ff6b7a}.mu{color:#8a93a6}
"""

BODY="""
<div class="wrap">
<h1>马这期该不该排除</h1>
<div class="sub">全量 2438 期实测 · 本命肖 含 / 不含 对照 · 1:48 口径</div>

<div class="hero">
<div class="n">排不排，期望一样</div>
<div class="t">含马：52.87%，25.00 码，余量 +0.79<br>排马：51.75%，24.46 码，余量 +0.79<br>一模一样</div>
<div class="k">
<div><b>+1.12</b><span>含马多赚的命中</span></div>
<div><b>−0.54</b><span>含马多花的码</span></div>
<div><b>3.65%</b><span>连开2期后再开</span></div>
<div><b>+0.79</b><span>两种余量</span></div>
</div>
</div>

<div class="card">
<div class="ttl">一、含 vs 不含，分三种情况</div>
<div class="desc">按「本命肖近 10 期开了几次」分组，看两种做法各自的命中</div>
<table>
<tr><th style="text-align:left">本命近10期</th><th>期数</th><th>含本命</th><th>不含</th><th>差</th></tr>
<tr><td class="l">0 次</td><td>754</td><td>53.98%</td><td>53.98%</td><td class="mu">0.00</td></tr>
<tr><td class="l">1 次</td><td>969</td><td>52.73%</td><td>49.74%</td><td class="pos">+2.99</td></tr>
<tr style="background:#14261c"><td class="l" style="color:#58d68d">≥2 次（这期就是）</td><td>715</td><td class="v">52.87%</td><td>51.75%</td><td class="pos">+1.12</td></tr>
</table>
<div class="note">0 次那组两者完全一样 —— 因为本命本来就在冷 6 里，含不含都押。<br><br>
1 次、≥2 次这两组，含本命都更好，但好出来的部分主要是<b>多那 1 个码</b>，不是马本身有本事。</div>
</div>

<div class="card warn">
<div class="ttl">二、拆开看：马是热肖，它确实偏少开</div>
<div class="key">
本命近 10 期 ≥2 次的 715 期里，本命自己开出 <b>66 期 = 9.23%</b>，期望是 10.20%。<br><br>
<b>低 0.97 点。</b>方向对——马近 10 期开了 2 次（331、332），属热，该少开一点。
</div>
<div class="note">但这 0.97 点太小，抵不过多押 1 个码的覆盖率。所以「含马」整组命中还是更高。</div>
</div>

<div class="card warn">
<div class="ttl">三、连开之后的事，其实已经过去了</div>
<table>
<tr><th style="text-align:left">情况</th><th>样本</th><th>再开率</th><th>正常该多少</th></tr>
<tr><td class="l">某肖连开 2 期后，第 3 期</td><td>192</td><td>3.65%</td><td>8.33%</td></tr>
<tr><td class="l">某肖连开 3 期后</td><td>7</td><td>0.00%</td><td>8.33%</td></tr>
<tr><td class="l">本命连开 2 期后</td><td>23</td><td>4.35%</td><td>10.20%</td></tr>
</table>
<div class="note">连开 2 期后第 3 期只有 3.65%（z≈−2.35，p≈0.009），不到正常的一半。<br><br>
<b>但你要用的不是这一条。</b>马是 331、332 连开（11-27、11-28），第 3 期是 <b>333 期，已经开了鼠</b>，连开链早断了。<br><br>
现在 334 期是「马断掉后的下一期」，不是「连开的第 3 期」——这条规则已经用完了。</div>
</div>

<div class="card">
<div class="ttl">四、马这 5 码自己算账</div>
<table>
<tr><th style="text-align:left">口径</th><th>开出率</th><th>打平线</th><th>余量</th></tr>
<tr><td class="l">2026 马年（286 期）</td><td>12.59%</td><td>10.42%</td><td class="pos">+2.17</td></tr>
<tr><td class="l">七年全样本（2448 期）</td><td>10.78%</td><td>10.42%</td><td class="pos">+0.36</td></tr>
</table>
<div class="note">马这 5 码单独买是正期望，今年尤其厚。它不是个该扔的肖。</div>
</div>

<div class="card good">
<div class="ttl">五、结论</div>
<div class="key">
<b>留马。</b>不是因为它必开，是因为<b>排掉它省不下钱</b>——省 0.54 码，少 1.12 点命中，余量一分不差。<br><br>
既然余量一样，就选命中率高的那个：<br>
你现在的目标是压连败，52.87% 比 51.75% 好走。
</div>
<div class="pick"><div class="r">334 期 · 六肖 · 25 码（保留马）</div><div class="s">虎 兔 羊 鸡 牛 马</div></div>
<div class="note">真要省码才排马：虎 兔 羊 鸡 牛 龙（24 码）。<br>
说实话这个动作没必要，省不到什么。</div>
</div>
</div></body></html>
"""
html=('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
      '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
      '<title>马该不该排除</title><style>'+CSS+'</style></head><body>'+BODY)
open("马该不该排除.html","w",encoding="utf-8").write(html)
print("ok",len(html)//1024,"KB","dbl",html.count("%%"))
