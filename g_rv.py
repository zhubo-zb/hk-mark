# -*- coding: utf-8 -*-
CSS="""
*{margin:0;padding:0;box-sizing:border-box}
body{background:#0b0a10;color:#e8e4f0;font-family:-apple-system,"PingFang SC",sans-serif;font-size:14px;line-height:1.62;padding:14px 12px 34px}
.hd{font-size:22px;font-weight:800}
.sub{color:#8b849e;font-size:12.5px;margin-top:5px;line-height:1.55}
.card{background:#15131e;border-radius:14px;padding:14px 13px;margin-top:13px;border:1px solid #221f2e}
h2{font-size:15.5px;font-weight:700;margin-bottom:11px}
.note{color:#9a93b0;font-size:12px;margin-top:9px;line-height:1.6}
.lead{background:#1a1726;border:1px solid #2c2740;border-radius:13px;padding:13px;margin-top:13px;font-size:13.5px}
.lead b{color:#e0b341}
table{width:100%;border-collapse:collapse;font-size:12.5px}
td{padding:6px 2px;border-bottom:1px solid #221f2e;vertical-align:middle}
td:last-child{text-align:right;font-variant-numeric:tabular-nums}
td.c{text-align:center}
.g{color:#58d68d}.r{color:#ff6b7a}.y{color:#e0b341}.d{color:#6f6885}
.num{display:flex;flex-wrap:wrap;gap:5px;margin-top:6px}
.num b{background:#232032;border:1px solid #332c4a;border-radius:7px;padding:3px 7px;font-size:12.5px;font-variant-numeric:tabular-nums}
.num b.hi{background:#1c3a28;border-color:#2f5c40;color:#58d68d}
.ok{background:#152218;border:1px solid #2a4433;border-radius:12px;padding:12px;margin-top:12px;font-size:13px}
.warn{background:#241a1d;border:1px solid #3a2430;border-radius:12px;padding:12px;margin-top:12px;font-size:13px}
.kpi{display:flex;gap:8px;margin-top:12px}
.kp{flex:1;background:#15131e;border:1px solid #262233;border-radius:12px;padding:11px 5px;text-align:center}
.kp b{display:block;font-size:19px;font-weight:800}
.kp span{display:block;font-size:10px;color:#8b849e;margin-top:3px}
"""
B=[]
B.append("<div class='hd'>往反方向推一遍</div>")
B.append("<div class='sub'>把 0369 这条线全部反过来试 · 2247 期 · 同一口径</div>")
B.append("<div class='lead'>反着押的结果：<b>全都更差</b>。147 的 13 码 25.90%、258 的 25.01%、0369 里专挑冷号 27.99%。<br>但反推不是白做的——它逼出了一个真东西：<b>把最拖后腿的尾 0 踢掉，只押 369 的 15 码，命中率 32.75%，还剩 +0.15%。</b></div>")

B.append("<div class='kpi'>")
B.append("<div class='kp'><b class='g'>32.75%</b><span>尾369 · 15 码</span></div>")
B.append("<div class='kp'><b class='y'>29.19%</b><span>0369 · 13 码</span></div>")
B.append("<div class='kp'><b class='d'>25.01%</b><span>反押 258 · 13 码</span></div>")
B.append("</div>")

B.append("<div class='card'><h2>一、反押那两边，全线更差</h2>")
B.append("<table><tr><td class='d'>方案</td><td class='d c'>码</td><td class='d'>命中</td><td class='d'>每元</td></tr>")
rows=[("147 最热 13（反）",13,25.90,-2.36,"r"),("258 最热 13（反）",13,25.01,-3.25,"r"),
("147+258 最热 13（反）",13,24.88,-3.38,"r"),("147+258 全押 30 码（反）",30,58.74,-6.47,"r"),
("0369 最热 13（正）",13,29.19,0.93,"g")]
for k,c,v,p,cl in rows:
    B.append(f"<tr><td>{k}</td><td class='c d'>{c}</td><td class='{cl}'>{v:.2f}%</td><td class='{cl}'>{p:+.2f}%</td></tr>")
B.append("</table>")
B.append("<div class='note'>反向最狠的一条是 30 码全押：命中率 58.74% 看着高，平衡线是 30÷46 = 65.22%，缺口 <b style='color:#ff6b7a'>6.47 个点</b>。<br>反池的账不难算：<b style='color:#e8e4f0'>反池每元 = 21.74% − 原池命中率</b>。原池 29.19%，反池必然 −7.45%，实测 −6.47%，因为 30 码已经贴着边界。</div></div>")

B.append("<div class='card'><h2>二、在 0369 里反挑冷号，也差</h2>")
B.append("<table><tr><td>0369 里挑最热的 13 个</td><td class='g'>29.19%</td></tr>")
B.append("<tr><td>0369 里挑最冷的 13 个（反）</td><td class='r'>27.99%</td></tr>")
B.append("<tr><td>差</td><td>−1.20</td></tr></table>")
B.append("<div class='note'>这条很关键：如果 0369 的高是“某个尾过热、迟早要冷下来”，那反挑冷号该有效。实测反而低 1.2 点。<br>说明 0369 的红利是<b style='color:#e8e4f0'>分组本身的份额</b>，不是号层面的冷热轮换。号层面没有反转这回事。</div></div>")

B.append("<div class='card'><h2>三、真正的收获：剔掉尾 0</h2>")
B.append("<div class='note' style='margin:0 0 8px'>0369 四个尾里，尾 9 出 280 次、尾 6 出 272、尾 3 出 250，尾 0 只有 206 —— 是全 10 个尾里最低的。可它占了 4 个号。<br>把它踢出去，只押 3 6 9 的 15 个号：</div>")
B.append("<table><tr><td class='d'>方案</td><td class='d c'>码</td><td class='d'>命中</td><td class='d'>每元</td><td class='d c'>最长连错</td></tr>")
B.append("<tr><td>0369 选热 13</td><td class='c d'>13</td><td class='y'>29.19%</td><td class='g'>+0.93%</td><td class='c'>15</td></tr>")
B.append("<tr><td><b>尾 3 6 9 全押</b></td><td class='c d'>15</td><td class='g'><b>32.75%</b></td><td class='g'>+0.15%</td><td class='c'>15</td></tr>")
B.append("<tr><td>0369 全押（含尾 0）</td><td class='c d'>19</td><td class='g'>41.26%</td><td class='r'>−0.05%</td><td class='c g'>11</td></tr>")
B.append("</table>")
B.append("<div class='note'>尾 3 6 9 十五年实际占 32.76% 的出号，而它们只占 30.61% 的号 —— 这就是 32.75% 这个数字的全部来源，一分不多。<br>但这是<b style='color:#e8e4f0'>唯一一个“命中率上 30% 还保持正收益”的档位</b>。加码换命中率，通常会把每元打成负数，这一档没有。</div>")
B.append("<div class='note'>平均 3.05 期一中，3 期内中 69.6%，最长连错 15 期。逐年：37.50 / 30.68 / 32.05 / 36.44 / 30.33 / 29.86 / 36.34，最差的一年 29.86%。</div></div>")

B.append("<div class='card'><h2>四、完整谱系：命中率换钱的汇率</h2>")
B.append("<table><tr><td class='d'>码数</td><td class='d'>构成</td><td class='d'>命中</td><td class='d'>每元</td></tr>")
B.append("<tr><td class='c'>13</td><td>0369 选热</td><td class='g'>29.19%</td><td class='g'>+0.93%</td></tr>")
B.append("<tr><td class='c'>15</td><td>尾 3 6 9 全押</td><td class='g'>32.75%</td><td class='g'>+0.15%</td></tr>")
B.append("<tr><td class='c'>19</td><td>0369 全押</td><td class='g'>41.26%</td><td class='r'>−0.05%</td></tr>")
B.append("<tr><td class='c'>30</td><td>反押 147+258</td><td class='y'>58.74%</td><td class='r'>−6.47%</td></tr>")
B.append("</table>")
B.append("<div class='note'>每加一码，命中率涨、每元掉。<b style='color:#e8e4f0'>15 码是最后一个还站得住的档</b>；19 码正好卡在平衡点上，等于白玩；30 码是明摆着送。</div></div>")

B.append("<div class='card'><h2>五、份额有惯性，但样本太少</h2>")
B.append("<div class='note' style='margin:0 0 6px'>按 365 期滚动算尾 3 6 9 的占比，看上一段高的后面是否还高：</div>")
B.append("<table><tr><td>滚动占比（12 段）</td><td class='d'>33.4 / 31.8 / 31.8 / 32.9 / 34.0 / 34.8 / 35.6 / 33.4 / 26.8 / 27.7 / 32.6 / 36.2</td></tr>")
B.append("<tr><td>lag-1 自相关</td><td class='g'>+0.438</td></tr></table>")
B.append("<div class='note'>有惯性（高了还高），不是均值回归。这对“继续押 369”是好消息，但只有 11 个观测，<b style='color:#e8e4f0'>它撑不起一个独立的结论</b>，只能当辅助证据。</div></div>")

B.append("<div class='card'><h2>六、跨度那条反向，是假象</h2>")
B.append("<table><tr><td>押“离上期跨度以内”的号</td><td class='r'>22.65%（11.6 码）</td></tr>")
B.append("<tr><td>押“离上期跨度以外”的号（反）</td><td class='y'>25.82%（11.2 码）</td></tr></table>")
B.append("<div class='note'>反向看着高 3 点，但这是覆盖率造成的：<br>“以外”那个池子平均只有 18 个号，从 18 个里取 13 个，覆盖 72%，命中率天然高。跟预测力无关。<b style='color:#e8e4f0'>凡是码数会浮动的方法，都要先把覆盖率扣掉再比。</b></div></div>")

B.append("<div class='ok'><b>334 期（12-01）</b><div class='sub' style='margin-top:8px;color:#9a93b0'>尾 3 6 9 全押 · 15 码 · 32.75%</div><div class='num'>")
for n in [3,6,9,13,16,19,23,26,29,33,36,39,43,46,49]: B.append(f"<b>{n:02d}</b>")
B.append("</div><div class='sub' style='margin-top:10px;color:#9a93b0'>0369 选热 · 13 码 · 29.19%</div><div class='num'>")
for n in [3,6,9,10,16,19,20,23,26,30,39,46,49]: B.append(f"<b>{n:02d}</b>")
B.append("</div></div>")

B.append("<div class='warn'><b>别忘了汇率：</b>从 13 码的 +0.93% 到 15 码的 +0.15%，你多拿了 3.6 个点命中率，代价是把每元收益让掉了 0.78 个点。<br>15 码这一档是“打得准、几乎不亏”，不是“打得准、还能赚”。想要收益还是 13 码，想要命中率就用 15。</div>")
B.append("<div class='note' style='margin-top:14px;color:#6f6885'>口径：2247 期 walk-forward，平衡线 = 码数 ÷ 46。反池公式：反池每元 = 21.74% − 原池命中率。</div>")
html="<html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><style>"+CSS+"</style></head><body>"+"\n".join(B)+"</body></html>"
open("反向推演.html","w",encoding="utf-8").write(html)
print("ok",len(html))
