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
.bar{display:flex;align-items:center;gap:7px;margin-bottom:5px}
.bar .lb{width:104px;font-size:11px;color:#a9a2bc;flex:none;text-align:right}
.bar .tr{flex:1;height:14px;background:#1e1b29;border-radius:4px;overflow:hidden}
.bar .fi{height:100%;border-radius:4px;background:#3b3557}
.bar .fi.on{background:linear-gradient(90deg,#e0b341,#ff6b7a)}
.bar .vl{width:44px;font-size:11px;color:#8b849e;flex:none;text-align:right;font-variant-numeric:tabular-nums}
.warn{background:#241a1d;border:1px solid #3a2430;border-radius:12px;padding:12px;margin-top:12px;font-size:13px}
.ok{background:#152218;border:1px solid #2a4433;border-radius:12px;padding:12px;margin-top:12px;font-size:13px}
.kpi{display:flex;gap:8px;margin-top:12px}
.kp{flex:1;background:#15131e;border:1px solid #262233;border-radius:12px;padding:11px 6px;text-align:center}
.kp b{display:block;font-size:20px;font-weight:800}
.kp span{display:block;font-size:10.5px;color:#8b849e;margin-top:3px}
"""
B=[]
B.append("<div class='hd'>012 路：0369 这条路</div>")
B.append("<div class='sub'>号码的 012 路 vs 尾巴的 012 路 · 全部 walk-forward 2247 期 · 13 码</div>")
B.append("<div class='lead'>两条路结果完全相反。<b>号码按除以 3 分路，一点用没有</b>（转移卡方 0.45）。<br><b>尾巴按 0369 / 147 / 258 分路，0369 这一路六年里一直偏高</b>，13 码做到 29.19%，是我做过的所有构造里最高的。</div>")

B.append("<div class='kpi'>")
B.append("<div class='kp'><b class='g'>29.19%</b><span>0369 路 13 码</span></div>")
B.append("<div class='kp'><b class='y'>28.39%</b><span>热尾版</span></div>")
B.append("<div class='kp'><b class='d'>26.53%</b><span>纯随机 13 码</span></div>")
B.append("</div>")

B.append("<div class='card'><h2>一、号码 012 路：完全独立</h2>")
B.append("<table><tr><td class='d'>除以 3 余</td><td class='d c'>实际占比</td><td class='d c'>理论</td></tr>")
B.append("<tr><td>余 0（16 码）</td><td class='c'>32.64%</td><td class='c d'>32.65%</td></tr>")
B.append("<tr><td>余 1（17 码）</td><td class='c'>34.93%</td><td class='c d'>34.69%</td></tr>")
B.append("<tr><td>余 2（16 码）</td><td class='c'>32.43%</td><td class='c d'>32.65%</td></tr></table>")
B.append("<div class='note'>三个数跟理论几乎一模一样。<br>转移独立性卡方 <b style='color:#e8e4f0'>0.45</b>（df=4，临界 9.49）—— 这是我这整套检验里最独立的一张表，上期走哪一路，对下期一格信息都没有。</div>")
B.append("<div class='note'>另外测了“某路连 k 期没出就该出了”：未出 3 期 32.97%、未出 5 期 30.82%、未出 10 期 45.57%。最后一档看着漂亮，但只有 79 个样本，z 刚过 2，撑不住。</div></div>")

B.append("<div class='card'><h2>二、尾巴 012 路：0369 真的偏高</h2>")
B.append("<table><tr><td class='d'>分组</td><td class='d c'>占号</td><td class='d c'>实际出号</td><td class='d'>偏差</td></tr>")
B.append("<tr><td>0369（尾 0 3 6 9）</td><td class='c d'>38.78%</td><td class='c'><b>41.18%</b></td><td class='g'>+2.40</td></tr>")
B.append("<tr><td>147（尾 1 4 7）</td><td class='c d'>30.61%</td><td class='c'>30.02%</td><td class='r'>−0.59</td></tr>")
B.append("<tr><td>258（尾 2 5 8）</td><td class='c d'>30.61%</td><td class='c'>28.80%</td><td class='r'>−1.81</td></tr></table>")
B.append("<div class='note'>0369 占 19 个号，本该出 38.78%，实际出了 41.18%，多 2.4 个点。2448 期下标准差约 0.98，z = <b style='color:#e8e4f0'>+2.45</b>。<br>分年看，7 年里 <b style='color:#e8e4f0'>6 年高于 38.78%</b>，只有 2021 年（37.81%）低于。</div>")
rows=[("2020",41.18,289),("2021",37.81,365),("2022",40.82,365),("2023",44.11,365),("2024",41.26,366),("2025",39.73,365),("2026",43.54,333)]
for y,v,n in rows:
    B.append(f"<div class='bar'><div class='lb'>{y}（{n} 期）</div><div class='tr'><div class='fi {'on' if v>38.78 else ''}' style='width:{v/50*100:.1f}%'></div></div><div class='vl'>{v:.1f}%</div></div>")
B.append("<div class='note'>为什么 0369 会高？拆开看：尾 9 出 280 次、尾 6 出 272 次、尾 3 出 250 次，三个都在 0369 里；而同样属于 0369 的尾 0 只有 206 次，是最低的。三个热尾正好凑在同一个分组里，这是巧合还是结构，下面这张表给答案。</div></div>")

B.append("<div class='card'><h2>三、210 种四尾组合，全跑一遍</h2>")
B.append("<div class='note' style='margin:0 0 8px'>从 10 个尾里选 4 个，一共 210 种。每种都按累计频次在里面挑 13 个最热的号，跑同 2247 期：</div>")
B.append("<table><tr><td class='d'>排名</td><td class='d'>组合</td><td class='d c'>码</td><td class='d'>命中</td></tr>")
top5=[(1,"0+3+6+9",19,29.19),(2,"3+5+6+9",20,29.11),(3,"0+5+6+9",19,29.02),(4,"0+1+6+9",19,29.02),(5,"3+6+8+9",20,28.93)]
for r,t,k,v in top5:
    B.append(f"<tr><td class='d'>{r}</td><td class='{'g' if r==1 else ''}'>{t}</td><td class='c d'>{k}</td><td class='{'g' if r==1 else ''}'>{v:.2f}%</td></tr>")
B.append("</table>")
B.append("<div class='note'>210 组均值 <b>26.78%</b>、标准差 1.15%。0369 排第 1，z = <b style='color:#e8e4f0'>+2.25</b>。<br>换句话说，0369 不是“众多组合里随便挑一个都行”，它是这条曲线上最尖的那根。</div></div>")

B.append("<div class='card'><h2>四、三重收紧：这次掉得不多</h2>")
B.append("<table>")
B.append("<tr><td>1 每期重选 13 码</td><td class='g'>29.19%</td></tr>")
B.append("<tr><td>2 每 100 期才换一次池（1948 期）</td><td class='g'>29.67%</td></tr>")
B.append("<tr><td>3 前 45% 选出的池冻结，测后 1347 期</td><td class='y'>28.43%</td></tr>")
B.append("<tr><td>4 只在 0369 的 19 个号里随机挑 13 个</td><td class='d'>28.19% ± 0.67</td></tr>")
B.append("<tr><td>5 全 49 码随机挑 13 个</td><td class='d'>26.56% ± 1.00</td></tr>")
B.append("</table>")
B.append("<div class='note'>第 2 行比第 1 行还高，说明不是每期重挑挑出来的。<br>第 4 行是关键：<b>就算在 0369 里瞎选 13 个，也有 28.19%</b>，比全码随机高 1.6 点。这是分组的红利。<br>再叠上“选热号”，多出 1.0 点，到 29.19%。两部分加起来 2.6 点。</div></div>")

B.append("<div class='card'><h2>五、但别高兴太早：挑组合这件事本身不可预测</h2>")
B.append("<table>")
B.append("<tr><td>用前半段挑出的最优组合（3+5+8+9）</td><td>31.74%</td></tr>")
B.append("<tr><td>拿它去测后半段</td><td class='r'>25.15%</td></tr>")
B.append("<tr><td>同期 0369 在后半段</td><td class='g'>28.85%</td></tr></table>")
B.append("<div class='note'>前半段最亮的组合，到后半段比随机还低</b>。这就是过拟合的样子。<br>逐年滚动更直白：每年用历史挑最优组合，下一年平均只有 <b style='color:#ff6b7a'>26.86%</b>，等于 210 组的均值。而固定用 0369，平均 <b style='color:#58d68d'>29.28%</b>。</div>")
B.append("<div class='note'>所以 0369 能信，不是因为它排名第一，而是因为它是<b style='color:#e8e4f0'>先验分组</b>——尾 3 的倍数，一个整块，不是我从前 210 个里挑出来的那个尖。挑出来的尖会塌，先验的块不会。</div></div>")

B.append("<div class='card'><h2>六、和热尾版正面比</h2>")
B.append("<table><tr><td class='d'></td><td class='d c'>0369 路</td><td class='d c'>热尾版</td></tr>")
B.append("<tr><td>命中率</td><td class='c g'>29.19%</td><td class='c'>28.39%</td></tr>")
B.append("<tr><td>每元</td><td class='c g'>+0.93%</td><td class='c'>+0.13%</td></tr>")
B.append("<tr><td>平均多少期一中</td><td class='c'>3.42</td><td class='c'>3.52</td></tr>")
B.append("<tr><td>平均连错</td><td class='c g'>3.39</td><td class='c'>3.56</td></tr>")
B.append("<tr><td>最长连错</td><td class='c g'>15 期</td><td class='c r'>21 期</td></tr>")
B.append("<tr><td>3 期内中</td><td class='c'>64.5%</td><td class='c'>64.2%</td></tr></table>")
B.append("<div class='note'>全面占优，尤其是最长连错从 21 期缩到 15 期。这对排本金的意义比命中率更大。</div>")
B.append("<div class='note'>逐年：32.95 / 28.49 / 29.04 / 30.14 / 27.87 / 26.58 / 32.43（2020→2026）。最差的一年 26.58%，比热尾版最差的一年好。</div></div>")

B.append("<div class='ok'><b>334 期（12-01）0369 路 13 码：</b><div class='num'>")
for n in [3,6,9,10,16,19,20,23,26,30,39,46,49]: B.append(f"<b>{n:02d}</b>")
B.append("</div>")
B.append("<div class='note' style='color:#9a93b0'>尾 0 3 6 9 的 19 个号里，按累计频次取前 13。当前连错 3 期（331–333），最近 100 期 31%。</div></div>")

B.append("<div class='warn'><b>风险点说清楚：</b>0369 的 +2.4 点偏差，z 是 2.45，看着过关，但如果按三组做 Bonferroni 校正（×3），p 就掉到 0.043，刚好卡在边缘。<br>它比热尾版稳，但别当成确定的规律 —— 这是 2448 期里能测出来的最强信号，不是印钞机。</div>")
B.append("<div class='note' style='margin-top:14px;color:#6f6885'>口径：2247 期 walk-forward，13 码固定，平衡线 28.26%。组合穷举为 201–2447 期同口径（并列取舍差异使 0369 显示 29.37%，精确实现为 29.19%）。</div>")
html="<html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><style>"+CSS+"</style></head><body>"+"\n".join(B)+"</body></html>"
open("0369路检验.html","w",encoding="utf-8").write(html)
print("ok",len(html))
