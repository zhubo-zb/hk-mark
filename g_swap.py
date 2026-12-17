# -*- coding: utf-8 -*-
import json

css = """
*{box-sizing:border-box}
body{margin:0;background:#141019;color:#eae6f0;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;
padding:18px 14px 34px;max-width:390px;margin:0 auto}
h1{font-size:19px;margin:0 0 5px}
.sub{color:#9a92a8;font-size:12px;margin-bottom:15px;line-height:1.6}
h2{font-size:14px;margin:18px 0 9px;color:#ffd76a}
.card{background:#1e1926;border:1px solid #2e2739;border-radius:14px;padding:13px;margin-bottom:12px}
.kv{display:flex;justify-content:space-between;align-items:baseline;padding:7px 0;border-bottom:1px dashed #2b2435}
.kv:last-child{border-bottom:0}
.kv span:first-child{color:#b9b0c8;font-size:12.5px}
.kv span:last-child{font-size:13px;font-variant-numeric:tabular-nums}
.note{color:#8e86a0;font-size:11.5px;line-height:1.75;margin-top:9px}
table{width:100%;border-collapse:collapse;font-size:11.5px}
th{color:#8e86a0;font-weight:500;text-align:right;padding:6px 3px;border-bottom:1px solid #2e2739}
th:first-child,td:first-child{text-align:left}
td{padding:6px 3px;border-bottom:1px dashed #2b2435;text-align:right;font-variant-numeric:tabular-nums}
td:first-child{color:#cfc7dc}
.neg{color:#ff6b7a}
.pos{color:#58d68d}
.big{font-size:25px;font-weight:700;color:#ff6b7a;font-variant-numeric:tabular-nums}
.drop{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}
.s{background:#2a2233;border:1px solid #3a3049;border-radius:9px;color:#ffd76a;font-size:15px;
font-weight:700;padding:4px 10px}
.s.x{background:#3a1e24;border-color:#5a2b34;color:#ff6b7a;text-decoration:line-through}
.s.i{background:#1e3a29;border-color:#2e5a3c;color:#58d68d}
.bar{height:7px;border-radius:4px;background:#2a2233;overflow:hidden;margin-top:5px}
.bar i{display:block;height:100%;background:#8b7ef0}
.tag{display:inline-block;background:#241d2e;border:1px solid #382e47;border-radius:6px;
padding:2px 7px;font-size:11px;color:#b9b0c8;margin-right:5px}
"""

b = []
b.append('<h1>换掉两个、换成两个 · 实测</h1>')
b.append('<div class="sub">按你说的做：近 10 期窗口里最热的 2 个肖踢掉，补 2 个进来。<br>'
         '2420 期全历史回测，附带随机对照。</div>')

b.append('<h2>一、先看你这个逻辑的前提</h2>')
b.append('<div class="card">')
b.append('<div class="kv"><span>近 3 期出过的肖，第 4 期再出</span><span>22.36%</span></div>')
b.append('<div class="kv"><span>这些肖的码数占比（随机该有的）</span><span>23.00%</span></div>')
b.append('<div class="kv"><span>超额</span><span class="neg">−0.65 个点</span></div>')
b.append('<div class="note">541 次中、1879 次不中。<b>「近 3 期出过就该换掉」这个前提实测是负的</b>——'
         '这些肖下一期照出的概率，不但没低，还比随机高 0.65 个点。澳彩没有记忆，'
         '刚出过的肖不欠也不该。</div>')
b.append('</div>')

b.append('<h2>二、想「剔两个」，可它经常凑不够</h2>')
b.append('<div class="card">')
b.append('<div class="kv"><span>近 3 期的肖，落在六肖池里 0 个</span><span class="neg">60.33%</span></div>')
b.append('<div class="kv"><span>落进 1 个</span><span>36.57%</span></div>')
b.append('<div class="kv"><span>落进 2 个</span><span>3.02%</span></div>')
b.append('<div class="kv"><span>落进 3 个</span><span>0.08%</span></div>')
b.append('<div class="kv"><span>平均每期落进</span><span class="neg">0.43 个</span></div>')
b.append('<div class="note">六肖才占 12 个肖的一半，近 3 期只有 3 个肖，交集自然稀薄。'
         '60% 的期数一个都对不上，剩下 36% 只对得上 1 个——<b>「剔两个」要靠别的规则硬补第二个</b>。'
         '补法不同，结果完全不同。</div>')
b.append('</div>')

b.append('<h2>三、四种补法实测</h2>')
b.append('<div class="card">')
b.append('<table><tr><th>补法</th><th>命中率</th><th>每元</th></tr>')
for nm, r, ev in [("近3期优先，最热的补", "50.17%", "-6.87%"),
                  ("近3期优先，池尾补", "51.98%", "-3.49%"),
                  ("不看近3期，纯剔最热2", "50.54%", "-7.01%"),
                  ("不看近3期，纯剔最冷2", "51.36%", "-5.49%"),
                  ("基准（不换）", "51.45%", "-5.34%")]:
    b.append('<tr><td>%s</td><td>%s</td><td class="neg">%s</td></tr>' % (nm, r, ev))
b.append('</table>')
b.append('<div class="note">看着「池尾补」51.98% 最好，但你得先知道随机能做到多少。</div>')
b.append('</div>')

b.append('<h2>四、随机对照：换两个本来就能到 51%</h2>')
b.append('<div class="card">')
b.append('<div class="kv"><span>每期随机换 2 个肖（跑 300 次）中位</span><span>51.32%</span></div>')
b.append('<div class="kv"><span>5% 分位 / 95% 分位</span><span>50.29% / 52.40%</span></div>')
b.append('<div class="kv"><span>300 次里最好 / 最差</span><span>53.26% / 49.46%</span></div>')
b.append('<div class="bar"><i style="width:52%"></i></div>')
b.append('<div class="note">四个方案逐个对照随机分布：</div>')
b.append('<table style="margin-top:8px"><tr><th>方案</th><th>命中</th><th>随机里更好的次数</th><th>p</th></tr>')
for nm, r, n, p in [("近3期+最热补", "50.17%", "289/300", "0.963"),
                    ("近3期+池尾补", "51.98%", "46/300", "0.153"),
                    ("纯剔最热2", "50.54%", "269/300", "0.897"),
                    ("纯剔最冷2", "51.36%", "148/300", "0.493")]:
    b.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (nm, r, n, p))
b.append('</table>')
b.append('<div class="note"><b>四个全部落在随机区间里</b>。最好的那个 p=0.153，'
         '意思是你随便乱换 300 次，有 46 次能比它好——这就是噪声，不是方法。</div>')
b.append('</div>')

b.append('<h2>五、结论：换肖不掉命中，也不会涨</h2>')
b.append('<div class="card">')
b.append('<div class="note" style="margin-top:0">'
         '六肖 25 码，随机命中就是 25/49 = 51.02%，保本要 25/46 = 54.35%。'
         '<b>你把池子里的肖换来换去，换的是「哪 25 个号」，不是「命中多少个」</b>——'
         '只要还是 25 码，期望就钉在 51% 上下。<br><br>'
         '这有个好处：<b>你想让每期不一样，可以敞开换，不会掉分</b>。'
         '想图的是活性，不是命中，这个方案是通的。<br>'
         '想图命中，换肖这条路走不到 54.35%。</div>')
b.append('</div>')

b.append('<h2>六、336 期按这个规则算</h2>')
b.append('<div class="card">')
b.append('<div class="note" style="margin-top:0">近 3 期（333 鼠 / 334 羊 / 335 鸡）落在六肖池里的只有<b>鼠</b>一个，'
         '另一个按「池里最冷」补掉龙，再从池外补回两个：</div>')
b.append('<div class="drop">')
for z, cls in [("虎", "s"), ("兔", "s"), ("龙", "s x"), ("鼠", "s x"), ("牛", "s"), ("马", "s")]:
    b.append('<span class="%s">%s</span>' % (cls, z))
b.append('</div><div class="note" style="margin:4px 0 2px">踢掉 龙、鼠，补进：</div>')
b.append('<div class="drop"><span class="s i">蛇</span><span class="s i">羊</span></div>')
b.append('<div class="note" style="margin-top:10px">336 期六肖：<b>虎 兔 牛 马 蛇 羊</b>（25 码）<br>'
         '05 17 29 41 / 04 16 28 40 / 06 18 30 42 / 01 13 25 37 49 / 02 14 26 38 / 12 24 36 48</div>')
b.append('</div>')

html = ('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>换两个肖实测</title><style>' + css + '</style></head><body>'
        + "".join(b) + '</body></html>')
open("换两个肖实测.html", "w", encoding="utf-8").write(html)
print("ok", len(html))
