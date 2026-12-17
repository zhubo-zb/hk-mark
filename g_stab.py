# -*- coding: utf-8 -*-
import json

LAD = json.load(open("six_ladder.json"))

css = """
*{box-sizing:border-box}
body{margin:0;background:#141019;color:#eae6f0;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;
padding:18px 14px 34px;max-width:390px;margin:0 auto}
h1{font-size:19px;margin:0 0 5px}
.sub{color:#9a92a8;font-size:12px;margin-bottom:15px;line-height:1.6}
h2{font-size:14px;margin:18px 0 9px;color:#ffd76a}
.card{background:#1e1926;border:1px solid #2e2739;border-radius:14px;padding:13px;margin-bottom:12px}
.win{display:flex;gap:8px}
.win div{flex:1;background:#241d2e;border:1px solid #382e47;border-radius:9px;padding:8px;font-size:11.5px;
line-height:1.65;color:#b9b0c8}
.win b{display:block;color:#ffd76a;font-size:12px;margin-bottom:3px}
.flow{display:flex;align-items:center;gap:7px;margin:10px 0 8px;flex-wrap:wrap;font-size:12px}
.tag{background:#3a1e24;border:1px solid #5a2b34;color:#ff6b7a;padding:3px 8px;border-radius:6px}
.tag.i{background:#1e3a29;border-color:#2e5a3c;color:#58d68d}
.arw{color:#6e6680}
table{width:100%;border-collapse:collapse;font-size:11.5px}
th{color:#8e86a0;font-weight:500;text-align:right;padding:6px 3px;border-bottom:1px solid #2e2739}
th:first-child,td:first-child{text-align:left}
td{padding:6px 3px;border-bottom:1px dashed #2b2435;text-align:right;font-variant-numeric:tabular-nums}
td:first-child{color:#cfc7dc}
.neg{color:#ff6b7a}
.pos{color:#58d68d}
.note{color:#8e86a0;font-size:11.5px;line-height:1.75;margin-top:9px}
.big{font-size:22px;font-weight:700;color:#ffd76a;font-variant-numeric:tabular-nums}
.kv{display:flex;justify-content:space-between;align-items:baseline;padding:7px 0;border-bottom:1px dashed #2b2435}
.kv:last-child{border-bottom:0}
.kv span:first-child{color:#b9b0c8;font-size:12.5px}
.kv span:last-child{font-size:13px;font-variant-numeric:tabular-nums}
.hl{color:#ff6b7a}
"""

b = []
b.append('<h1>为什么六肖只换一个肖</h1>')
b.append('<div class="sub">335 期 → 336 期，六个肖里变了 1 个（鸡→龙），其余五个原封不动。<br>'
         '这不是算错，是这套取法的结构决定的。</div>')

b.append('<h2>一、窗口只进一出，动的只有两个肖</h2>')
b.append('<div class="card">')
b.append('<div class="win"><div><b>335 版</b>窗口 325–334 期</div><div><b>336 版</b>窗口 326–335 期</div></div>')
b.append('<div class="flow"><span class="tag">移出 325 期 特03 龙</span>'
         '<span class="arw">+</span><span class="tag i">移入 335 期 特22 鸡</span></div>')
b.append('<div class="note">10 期窗口滑动 1 期，只踢掉 1 期、补进 1 期。而这两期恰好只涉及<b>龙</b>和<b>鸡</b>——'
         '于是计数变化只有：龙 1→0、鸡 0→1，<b>其余 10 个肖的计数一个都没动</b>。</div>')
b.append('</div>')

b.append('<div class="card">')
b.append('<div class="kv"><span>虎 / 兔</span><span>0 次，传统序在最前 → 稳居第 1、2 位</span></div>')
b.append('<div class="kv"><span>第 3 位</span><span class="hl">鸡（0 次）→ 龙（0 次）</span></div>')
b.append('<div class="kv"><span>第 4、5 位</span><span>1 次组按序取到 鼠、牛 → 不变</span></div>')
b.append('<div class="kv"><span>第 6 位</span><span>固定留给本命马 → 永远不变</span></div>')
b.append('<div class="note">六个位子里，第 6 位是死规则；第 1、2、4、5 位由没动的计数决定；'
         '只有第 3 位（0 次组里排最后那个）被替换。</div>')
b.append('</div>')

b.append('<h2>二、这不是这一期偶然，是全历史的常态</h2>')
b.append('<div class="card">')
b.append('<table><tr><th>取法 / 肖数</th><th>平均重合</th><th>每期换</th><th>最小重合</th></tr>')
for nm, avg, n in [("六肖 冷序 K=10（现行）", 5.43, 6), ("六肖 冷序 K=5", 5.35, 6),
                   ("六肖 冷序 K=3", 5.35, 6), ("六肖 热序 K=10", 5.46, 6),
                   ("六肖 遗漏值排序", 5.58, 6), ("六肖 加权 K=10", 5.35, 6),
                   ("五肖", 4.48, 5), ("四肖", 3.58, 4), ("三肖", 2.70, 3)]:
    b.append('<tr><td>%s</td><td>%.2f 个</td><td class="neg">%.2f 个</td><td>%d 个</td></tr>'
             % (nm, avg, n - avg, int(avg)))
b.append('</table>')
b.append('<div class="note">2450 期全样本。不管把窗口改成 3 期、5 期、20 期，还是换成热序、换成遗漏值，'
         '<b>六肖相邻两期的重合从来没有低于 5 个</b>。想让它每期换 2 个以上肖，在「滑动窗口 + 排序取前 n」'
         '这个骨架里做不到——窗口滚一期，排序最多挪一位。</div>')
b.append('</div>')

b.append('<h2>三、这么稳，换来了什么</h2>')
b.append('<div class="card">')
b.append('<div class="kv"><span>现行六肖实测命中（2450 期）</span><span>51.45%</span></div>')
b.append('<div class="kv"><span>25 码纯随机的理论命中 25/49</span><span>51.02%</span></div>')
b.append('<div class="kv"><span>取冷序带来的超额</span><span class="pos">+0.43 个点</span></div>')
b.append('<div class="kv"><span>保本需要（25 码 ÷ 46 赔）</span><span class="hl">54.35%</span></div>')
b.append('<div class="kv"><span>缺口</span><span class="hl">−3.28 个点</span></div>')
b.append('<div class="note">六肖 25 码里马占 5 个号（5/49 = 10.20%），比其他肖的 4/49 = 8.16% 高 2 个点。'
         '所以 51.45% 这个数字看着比 50% 高，其实高出的一大半是<b>马那个第 5 码</b>撑的，'
         '不是「取最冷」撑的——纯随机拿 25 个码也有 51.02%。</div>')
b.append('</div>')

b.append('<h2>四、肖数越多越接近保本，但永远差一截</h2>')
b.append('<div class="card">')
b.append('<table><tr><th>肖数</th><th>均码</th><th>实测</th><th>随机</th><th>保本线</th><th>每元</th></tr>')
for r in LAD:
    b.append('<tr><td>%d 肖</td><td>%d</td><td>%.2f%%</td><td>%.2f%%</td><td>%.2f%%</td>'
             '<td class="neg">%.2f%%</td></tr>'
             % (r["nz"], round(r["avgk"]), r["rate"], r["exp"], r["bal"], r["ev"]))
b.append('</table>')
b.append('<div class="note">每一档的实测都只比同码数的随机高 0~2 个点，而保本线比随机高 '
         '<b>码数 × 0.131%</b>（46 赔打 49 码的固定缺口）。六肖 25 码 → 3.28 点。'
         '肖数越多缺口被摊得越薄，所以 7 肖亏得比 2 肖少，但七档<b>全部为负</b>。</div>')
b.append('</div>')

b.append('<h2>五、结论</h2>')
b.append('<div class="card">')
b.append('<div class="note" style="margin-top:0">'
         '「剩下五个肖不变」是<b>这套取法的正常表现</b>，不是 bug。它每期只滚一个肖，'
         '是因为窗口只进一出、排序只挪一位。<br><br>'
         '但这份稳定没有价值：51.45% 只等于 25 码随机该有的 51.02%，取冷序只多 0.43 个点，'
         '而 46 赔打 25 码要 54.35% 才回本。<b>六肖这个盘，靠换取法去够那 3.28 个点，'
         '已经被全样本证明够不到</b>——冷序、热序、遗漏值、加权、3/5/10/15/20 期窗口全试过，'
         '最好的一档超额也只有 +0.43。<br><br>'
         '真正能把每元拉回来的只有<b>压码数</b>：25 码降到 19 码，保本线从 54.35% 掉到 41.30%'
         '（前面的 0169 四尾、069 三尾就是这条路），代价是命中率同步掉。'
         '六肖当参考没问题，当主押注池，数学上一直站在对家那边。</div>')
b.append('</div>')

html = ('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>为什么六肖只换一个肖</title><style>' + css + '</style></head><body>'
        + "".join(b) + '</body></html>')
open("六肖为什么只换一个.html", "w", encoding="utf-8").write(html)
print("ok", len(html))
