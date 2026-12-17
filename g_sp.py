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
.g{color:#58d68d}.r{color:#ff6b7a}.y{color:#e0b341}.d{color:#6f6885}
.mx{width:100%;font-size:11.5px;border-collapse:collapse;margin-top:2px}
.mx td{border:1px solid #262233;padding:5px 2px;text-align:center}
.mx td.hd2{color:#8b849e;border:0;font-size:10.5px}
.num{display:flex;flex-wrap:wrap;gap:5px;margin-top:6px}
.num b{background:#232032;border:1px solid #332c4a;border-radius:7px;padding:3px 7px;font-size:12.5px;font-variant-numeric:tabular-nums}
.bar{display:flex;align-items:center;gap:7px;margin-bottom:5px}
.bar .lb{width:128px;font-size:11px;color:#a9a2bc;flex:none;text-align:right}
.bar .tr{flex:1;height:14px;background:#1e1b29;border-radius:4px;overflow:hidden}
.bar .fi{height:100%;border-radius:4px;background:#3b3557}
.bar .fi.on{background:linear-gradient(90deg,#e0b341,#ff6b7a)}
.bar .vl{width:44px;font-size:11px;color:#8b849e;flex:none;text-align:right;font-variant-numeric:tabular-nums}
.warn{background:#241a1d;border:1px solid #3a2430;border-radius:12px;padding:12px;margin-top:12px;font-size:13px}
"""
B=[]
B.append("<div class='hd'>跨度、大小能不能救</div>")
B.append("<div class='sub'>从跨度、大小、尾差三个方向拆尾数关系 · 全部 walk-forward</div>")
B.append("<div class='lead'>先给结论：<b>跨度和大号/小号对下一期的尾，一点预测力都没有。</b><br>20 个变体跑完，最好的 28.40%，只比基准高 0.34 点，在 0.36 个标准差以内。看数字。</div>")

B.append("<div class='card'><h2>一、跨度本身是平的</h2>")
B.append("<table><tr><td>跨度卡方（理论 vs 实际）</td><td class='g'>40.67</td></tr>")
B.append("<tr><td>自由度</td><td>46</td></tr>")
B.append("<tr><td>判定</td><td class='g'>比随机还平</td></tr></table>")
B.append("<div class='note'>跨度 0 出现 1/49 的概率，跨度 d 是 2×(49−d)/2401。实测卡方 40.67 小于自由度 46 —— 说明跨度的实际分布比理论还均匀，连噪声都没超出。</div></div>")

B.append("<div class='card'><h2>二、大号小号没有记忆</h2>")
B.append("<table><tr><td>上期小 → 本期小</td><td>616</td></tr><tr><td>上期小 → 本期大</td><td>622</td></tr>")
B.append("<tr><td>上期大 → 本期小</td><td>621</td></tr><tr><td>上期大 → 本期大</td><td>588</td></tr></table>")
B.append("<div class='note'>四格 616 / 622 / 621 / 588，差最多 34 期，标准差约 25。<b style='color:#e8e4f0'>上期出大，下期不会更容易出小。</b>押大小等于抛硬币。</div></div>")

B.append("<div class='card'><h2>三、用大小或跨度去推尾，推不动</h2>")
B.append("<div class='note' style='margin:0 0 8px'>卡方检验：给定条件后，下期 10 个尾还均匀吗？临界值 16.9（df=9，95%）。</div>")
B.append("<table>")
B.append("<tr><td>上期是小号 → 下期尾</td><td class='g'>7.52</td></tr>")
B.append("<tr><td>上期是大号 → 下期尾</td><td class='g'>14.33</td></tr>")
B.append("<tr><td>上期跨度 0–5 → 下期尾</td><td class='g'>3.64</td></tr>")
B.append("<tr><td>上期跨度 6–10 → 下期尾</td><td class='g'>11.34</td></tr>")
B.append("<tr><td>上期跨度 11–17 → 下期尾</td><td class='g'>7.07</td></tr>")
B.append("<tr><td>上期跨度 18–25 → 下期尾</td><td class='g'>13.39</td></tr>")
B.append("<tr><td>上期跨度 26+ → 下期尾</td><td class='g'>10.75</td></tr>")
B.append("<tr><td>尾差 Δ 是否均匀</td><td class='g'>8.39</td></tr>")
B.append("</table>")
B.append("<div class='note'>12 个检验，<b style='color:#e8e4f0'>一个都没过 16.9</b>。最大的是 14.33，还差 2.6。条件切得越细，样本越少，卡方反而越小 —— 这是典型的“切到没有信息为止”。</div></div>")

B.append("<div class='card'><h2>四、唯一真实的偏差：尾和大小绑死了</h2>")
B.append("<div class='note' style='margin:0 0 8px'>每个尾在 1–24（小）和 25–49（大）里分别出了多少次：</div>")
rows=[("尾0",107,99),("尾1",160,101),("尾2",131,84),("尾3",160,90),("尾4",159,87),("尾5",99,145),("尾6",114,158),("尾7",94,134),("尾8",102,144),("尾9",112,168)]
B.append("<table><tr><td class='d'>尾</td><td class='d' style='text-align:center'>小号区</td><td class='d' style='text-align:center'>大号区</td><td class='d'>偏向</td></tr>")
for t,s,l in rows:
    b="小" if s>l else "大"
    B.append(f"<tr><td>{t}</td><td style='text-align:center'>{s}</td><td style='text-align:center'>{l}</td><td class='{'g' if b=='小' else 'y'}'>{b}号 {abs(s-l)}</td></tr>")
B.append("</table>")
B.append("<div class='note'>尾 1、2、3、4 压在小号区，尾 5、6、7、8、9 压在大号区，尾 0 中立。<br><b style='color:#e8e4f0'>但这不是规律，是号码排布算出来的：</b>尾 1 的号是 1 11 21 31 41，三个在小区两个在大区；尾 9 是 9 19 29 39 49，两个在小区三个在大区。押尾 1 就等于顺手押了小号。懂了这一点，就不会把它当信号用。</div></div>")

B.append("<div class='card'><h2>五、20 个变体，全部散在噪声里</h2>")
B.append("<div class='note' style='margin:0 0 8px'>同一批 2345 期，13 码固定，平衡线 28.26%。</div>")
rows2=[("W2 尾内优先同小区号",28.40,"666",1),("W3 三尾强制换一个大尾",28.27,"663",0),
("B0 基准（近120期热尾）",28.06,"658",0),("R4 尾差热三尾",28.06,"658",0),("W4 跨度箱尾+w120取并",28.06,"658",0),
("R5 大小尾偏向",27.68,"649",0),("W1 尾内按跨度箱号频",27.68,"649",0),("W9 两法一致才押",27.51,"645",0),
("W7 大小尾各保底",27.46,"644",0),("R9 尾差×大小",27.08,"635",0),("R3 上期大小热尾",27.08,"635",0),
("R2 跨度箱冷尾",26.82,"629",0),("R1 跨度箱热尾",26.52,"622",0),("R7 上期大小+区内热号",26.31,"617",0),
("R8 跨度箱+同跨度号频",26.27,"616",0),("R10 近10期尾",25.42,"596",0),("R6 跨度×大小双状态",25.20,"591",0)]
for k,v,c,on in rows2:
    B.append(f"<div class='bar'><div class='lb'>{k}</div><div class='tr'><div class='fi {'on' if on else ''}' style='width:{max(3,(v-25)/4*100):.1f}%'></div></div><div class='vl'>{v:.2f}</div></div>")
B.append("<div class='note'>最好的是 W2，28.40%，比基准高 0.34 点。z = 0.34/0.93 = <b style='color:#e8e4f0'>0.37</b>，连一个标准差都不到。<br>最差的是 R6，25.20% —— 把跨度和大小交叉成 10 个状态，直接掉到随机以下，因为每格样本太少，热尾全靠噪声撑。</div></div>")

B.append("<div class='card'><h2>六、真要更高命中率，只能加码</h2>")
B.append("<div class='note' style='margin:0 0 8px'>同一套热尾规则，只改押几个号：</div>")
B.append("<table><tr><td class='d'>码数</td><td class='d'>命中率</td><td class='d'>平衡线</td><td class='d'>每元</td></tr>")
for k,v,bal,per in [(13,28.39,28.26,"+0.13"),(15,32.09,32.61,"−0.52"),(17,36.27,36.96,"−0.69"),(19,40.23,41.30,"−1.07"),(21,44.06,45.65,"−1.59"),(25,51.76,54.35,"−2.59")]:
    cl="g" if per.startswith("+") else "r"
    B.append(f"<tr><td><b>{k}</b> 码</td><td>{v:.2f}%</td><td class='d'>{bal:.2f}%</td><td class='{cl}'>{per}%</td></tr>")
B.append("</table>")
B.append("<div class='note'>13 码是唯一过线的。往上加，命中率确实涨（17 码 36.27%），但每元一路往下。<b style='color:#e8e4f0'>命中率和赚钱在这里是反着走的</b>，不是我没找到方法。</div></div>")

B.append("<div class='card'><h2>下期（334 期）三档</h2>")
B.append("<div class='note' style='margin:0 0 4px'>近 120 期热尾 3（18）、6（14）、0（13）、7（13）</div>")
B.append("<div class='sub' style='margin-top:8px'>13 码 · 28.4%</div><div class='num'>")
for n in [3,6,10,13,16,20,23,26,30,33,36,43,46]: B.append(f"<b>{n:02d}</b>")
B.append("</div><div class='sub' style='margin-top:10px'>17 码 · 36.3%</div><div class='num'>")
for n in [3,6,10,13,16,17,20,23,26,30,33,36,37,40,43,46,47]: B.append(f"<b>{n:02d}</b>")
B.append("</div><div class='sub' style='margin-top:10px'>21 码 · 44.1%</div><div class='num'>")
for n in [3,6,7,8,10,13,16,17,20,23,26,27,30,33,36,37,40,43,46,47,48]: B.append(f"<b>{n:02d}</b>")
B.append("</div></div>")

B.append("<div class='warn'><b>一句话：</b>跨度、大小、尾差这三条路，数据上都不通。尾数版本身已经是这套号码结构里最好的 13 码构造，28.4% 就是它的天花板。<br>要更高的命中率，唯一有效的是加码到 17 码（36.27%），代价是每元从 +0.13% 变成 −0.69%。</div>")
B.append("<div class='note' style='margin-top:14px;color:#6f6885'>口径：2345 期（i≥2）与 2247 期（i≥201）两组样本，13 码，平衡线 13/46=28.26%。检验均为卡方，df=9 临界 16.9。</div>")
html="<html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><style>"+CSS+"</style></head><body>"+"\n".join(B)+"</body></html>"
open("跨度大小检验.html","w",encoding="utf-8").write(html)
print("ok",len(html))
