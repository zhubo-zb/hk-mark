# -*- coding: utf-8 -*-
import json

sc = json.load(open("scan.json"))
bt = json.load(open("scan_bt.json"))
BUCKET = [17, 16, 18, 15, 18, 25, 24, 14, 20, 19]
INS = [o["ins"][2] for o in bt]
OOS = [o["oos"][2] for o in bt]
MI, MO = sum(INS) / len(INS), sum(OOS) / len(OOS)

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{background:#0b0a10;color:#e8e4f0;font-family:-apple-system,"PingFang SC",sans-serif;font-size:14px;line-height:1.62;padding:14px 12px 34px}
.hd{font-size:22px;font-weight:800;letter-spacing:-.3px}
.sub{color:#8b849e;font-size:12.5px;margin-top:5px;line-height:1.55}
.card{background:#15131e;border-radius:14px;padding:14px 11px;margin-top:13px;border:1px solid #221f2e}
h2{font-size:15.5px;font-weight:700;margin-bottom:11px}
.note{color:#9a93b0;font-size:12px;margin-top:9px;line-height:1.62}
.lead{background:#1a1726;border:1px solid #2c2740;border-radius:13px;padding:13px;margin-top:13px;font-size:13.5px}
.kpi{display:flex;gap:8px;margin-top:12px}
.kp{flex:1;background:#15131e;border:1px solid #262233;border-radius:12px;padding:11px 4px;text-align:center}
.kp b{display:block;font-size:19px;font-weight:800}
.kp span{display:block;font-size:9.5px;color:#8b849e;margin-top:3px}
table{width:100%;border-collapse:collapse;font-size:12.2px}
th{font-size:10.5px;color:#6f6885;font-weight:500;text-align:left;padding:5px 2px;border-bottom:1px solid #2a2538}
td{padding:5.5px 2px;border-bottom:1px solid #1e1b28}
td.n{text-align:right;font-variant-numeric:tabular-nums}
td.c{text-align:center}
.g{color:#58d68d}.r{color:#ff6b7a}.y{color:#e0b341}.d{color:#6f6885}
.bars{display:flex;align-items:flex-end;gap:4px;height:120px;margin-top:14px;position:relative}
.bars .b{flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;height:100%}
.bars .b i{width:100%;background:#3a3550;border-radius:3px 3px 0 0;display:block}
.bars .b b{font-size:9px;color:#b9b1cc;margin-top:3px;font-weight:500}
.bars .b span{font-size:8px;color:#5c5670}
.refline{position:absolute;left:0;right:0;border-top:1px dashed #e0b341;opacity:.55}
.num{display:flex;flex-wrap:wrap;gap:5px;margin-top:6px}
.num b{background:#232032;border:1px solid #332c4a;border-radius:7px;padding:3px 7px;font-size:12.5px}
.ok{background:#152218;border:1px solid #2a4433;border-radius:12px;padding:12px;margin-top:12px;font-size:13px}
.warn{background:#241a1d;border:1px solid #3a2430;border-radius:12px;padding:12px;margin-top:12px;font-size:13px}
.big{display:flex;gap:10px;margin-top:10px}
.big div{flex:1;background:#1a1726;border-radius:11px;padding:11px;text-align:center}
.big b{display:block;font-size:21px;font-weight:800}
.big span{font-size:10.5px;color:#8b849e;display:block;margin-top:2px}
"""
B = []
A = B.append
A("<div class='hd'>31 个特征 × 6 个目标 = 186 组</div>")
A("<div class='sub'>把能想到的输入全部配对跑一遍，看有没有任何一条真的连着</div>")
A("<div class='lead'>186 组里<b>通过显著性校正的是 0 个</b>。<br>"
  "p 值小于 0.05 的有 8 个——纯随机该有 9.3 个。这个数字比随机还少一个，是“完全没有信号”的标准指纹。</div>")

A("<div class='kpi'>")
A("<div class='kp'><b class='d'>186</b><span>配对总数</span></div>")
A("<div class='kp'><b class='r'>0</b><span>通过校正</span></div>")
A("<div class='kp'><b class='y'>8</b><span>该有 9.3</span></div>")
A("</div>")

# 一 p 值分布
A("<div class='card'><h2>一、186 个 p 值，平得像撒了一把</h2>")
A("<div class='bars'>")
mx = max(BUCKET)
for k in range(10):
    hgt = int(BUCKET[k] / mx * 84)
    A(f"<div class='b'><i style='height:{max(hgt,5)}px'></i><b>{BUCKET[k]}</b><span>.{k}</span></div>")
A(f"<div class='refline' style='bottom:{int(18.6/mx*84)+22}px'></div>")
A("</div>")
A("<div class='note'>横轴是 p 值的十分位，纵轴是落在该区间的检验个数。<b>如果这些特征里藏着任何信号，左边几格就该鼓起来。</b>"
  "实际是 17 / 16 / 18 / 15 / 18 / 25 / 24 / 14 / 20 / 19，绕着每格 18.6 上下摆。</div>")
A("<div class='note'>虚线是均匀分布应有的高度。整张图没有一处显著凸起，连“稍微有点东西”的样子都没有。</div>")
A("<table style='margin-top:10px'><tr><td>Bonferroni 阈值（186 次校正）</td><td class='n y'>0.000269</td></tr>")
A("<tr><td>最小 p 值</td><td class='n d'>0.00421</td></tr>")
A("<tr><td>比阈值差多少倍</td><td class='n r'>15.6 倍</td></tr></table></div>")

# 二 top10
A("<div class='card'><h2>二、最像样的那 10 个，也就这样</h2>")
A("<table><tr><th>特征 → 目标</th><th class='n'>p</th><th class='n'>效应量</th></tr>")
for r in sc[:10]:
    nm = f"{r['f']} → {r['y']}"
    A(f"<tr><td>{nm}</td><td class='n d'>{r['p']:.2e}</td><td class='n d'>{r['cram']:.3f}</td></tr>")
A("</table>")
A("<div class='note'><b>效应量（Cramér's V）最大也只有 0.089。</b>这个量级的意思是：即使它完全为真，也只能把某一类的命中率抬高 1 到 2 个百分点。<br>"
  "而 13 码要过线得抬 1.73 个点才有正收益——刚好卡在“如果是真的也许够”的边界上。所以下面必须实测，不能靠 p 值下结论。</div></div>")

# 三 回测
A("<div class='card'><h2>三、把它们做成能下注的规则</h2>")
A("<div class='note' style='margin-top:0'>从上面挑出 11 个特征，各配两个目标（押尾约 5 码、押段约 10 码）。"
  "用前 1200 期学规则，后 1047 期验证。码少，平衡线低，这是它们最有机会的形态。</div>")
A("<table><tr><th>规则</th><th class='n'>全样本</th><th class='n'>每元</th><th class='n'>样本外</th><th class='n'>每元</th></tr>")
for o in bt:
    nm = o["f"] + (" → 尾" if o["target"] == "tail" else " → 段")
    ic = "g" if o["ins"][2] > 0 else "r"
    oc = "g" if o["oos"][2] > 0.3 else ("r" if o["oos"][2] < -0.3 else "d")
    A(f"<tr><td>{nm}</td><td class='n d'>{o['ins'][0]:.2f}%</td><td class='n {ic}'>{o['ins'][2]:+.2f}%</td>"
      f"<td class='n d'>{o['oos'][0]:.2f}%</td><td class='n {oc}'>{o['oos'][2]:+.2f}%</td></tr>")
A("</table>")
A("<div class='big'><div><b class='g'>+1.88%</b><span>22 个规则，全样本平均每元</span></div>"
  f"<div><b class='r'>{MO:+.2f}%</b><span>同一批规则，样本外平均</span></div></div>")
A("<div class='warn'>全样本 22 条<b>全为正</b>，没有一条亏钱。切一次样本，<b>15 条直接翻负</b>，剩下 7 条也都在 1 个点以内，平均 <b>−0.29%</b>。<br>"
  "最典型的是“上期特码尾 → 尾”：全样本 13.08%、+2.21%，样本外 9.05%、−1.82%。<br>"
  "亏得最狠的那条，恰好是统计上被挑出来的那条——因为它拟合的是噪声的形状，不是规律。</div></div>")

# 四 本质
A("<div class='card'><h2>四、这 186 组和你之前那条 0369，是两回事</h2>")
A("<div class='note' style='margin-top:0'>这两轮问的都是“<b>用 X 推 Y</b>”——用上期推下期、用期号推开奖、用尾推尾。这类问题的前提是<b>序列有记忆</b>。"
  "186 组里没有一组成立，说明这个前提不成立。</div>")
A("<div class='note'>而 0369 那条从来不是推出来的。它不需要任何输入：<b>尾 0/3/6/9 这 19 个号，历史上就是多出了 2.4 个百分点</b>。"
  "没有“因为上期怎样所以这期怎样”，只有一个静态的份额不均。</div>")
A("<div class='warn'><b>这两者的区别决定了一切。</b><br>"
  "预测型方法要靠“时间上的因果或惯性”，这里没有。<br>"
  "份额型方法只要“分布长期不均”，这里有一条，而且它七年没衰减。<br>"
  "所以往后不该再找“什么特征能预测下一期”，该找的是“还有哪一块的份额长期不均”——而且是找那种不依赖输入的。</div></div>")

A("<div class='ok'><b>334 期（12-01）</b>"
  "<div class='sub' style='margin-top:8px;color:#9a93b0'>尾 3 6 9 全押 · 15 码 · 32.75%</div><div class='num'>")
for n in [3, 6, 9, 13, 16, 19, 23, 26, 29, 33, 36, 39, 43, 46, 49]:
    A(f"<b>{n:02d}</b>")
A("</div><div class='sub' style='margin-top:10px;color:#9a93b0'>0369 选热 · 13 码 · 29.19% · 每元 +0.93%</div><div class='num'>")
for n in [3, 6, 9, 10, 16, 19, 20, 23, 26, 30, 39, 46, 49]:
    A(f"<b>{n:02d}</b>")
A("</div></div>")

A("<div class='note' style='margin-top:14px;color:#6f6885'>口径：31 个特征 × 6 个目标 = 186 组卡方独立性检验，样本为第 201–2447 期共 2247 期。"
  "连续特征按固定业务阈值或分位离散化。回测用前 1200 期建规则、后 1047 期验证。</div>")

html = "<html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><style>" + CSS + "</style></head><body>" + "\n".join(B) + "</body></html>"
open("特征扫描.html", "w", encoding="utf-8").write(html)
print("ok", len(html))
