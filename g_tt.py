# -*- coding: utf-8 -*-
import json

d = json.load(open("tail_trans.json"))
M = d["trans"]["matrix"]
RES = d["trans"]["res"]
DEL = d["delta"]
PT = d["period_tail"]
PS = d["period_same_tail_by_r"]
STRATS = d["strats"]

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{background:#0b0a10;color:#e8e4f0;font-family:-apple-system,"PingFang SC",sans-serif;font-size:14px;line-height:1.62;padding:14px 12px 34px}
.hd{font-size:22px;font-weight:800;letter-spacing:-.3px}
.sub{color:#8b849e;font-size:12.5px;margin-top:5px;line-height:1.55}
.card{background:#15131e;border-radius:14px;padding:14px 11px;margin-top:13px;border:1px solid #221f2e}
h2{font-size:15.5px;font-weight:700;margin-bottom:11px}
h3{font-size:13px;font-weight:600;color:#b9b1cc;margin:12px 0 6px}
.note{color:#9a93b0;font-size:12px;margin-top:9px;line-height:1.62}
.lead{background:#1a1726;border:1px solid #2c2740;border-radius:13px;padding:13px;margin-top:13px;font-size:13.5px}
.kpi{display:flex;gap:8px;margin-top:12px}
.kp{flex:1;background:#15131e;border:1px solid #262233;border-radius:12px;padding:11px 4px;text-align:center}
.kp b{display:block;font-size:18px;font-weight:800}
.kp span{display:block;font-size:10px;color:#8b849e;margin-top:3px}
table{width:100%;border-collapse:collapse;font-size:12.3px}
th{font-size:11px;color:#6f6885;font-weight:500;text-align:left;padding:5px 2px;border-bottom:1px solid #2a2538}
td{padding:6px 2px;border-bottom:1px solid #1e1b28}
td.n{text-align:right;font-variant-numeric:tabular-nums}
td.c{text-align:center;font-variant-numeric:tabular-nums}
.g{color:#58d68d}.r{color:#ff6b7a}.y{color:#e0b341}.d{color:#6f6885}
.hm{display:grid;grid-template-columns:34px repeat(10,1fr);gap:2px;font-size:9.5px;font-variant-numeric:tabular-nums}
.hm div{height:26px;display:flex;align-items:center;justify-content:center;border-radius:3px;background:#1a1726;color:#cfc8de}
.hm .hh{color:#6f6885;background:transparent;font-size:9px}
.hm .rl{color:#8b849e;background:transparent;justify-content:flex-end;padding-right:4px;font-size:9.5px}
.bars{display:flex;align-items:flex-end;gap:5px;height:110px;margin-top:6px}
.bars .b{flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center}
.bars .b i{width:100%;background:#3a3550;border-radius:3px 3px 0 0;display:block}
.bars .b b{font-size:9px;color:#b9b1cc;margin-top:3px;font-weight:500}
.bars .b.hi i{background:#e0b341}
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
A("<div class='hd'>上期尾、期号尾，两条线</div>")
A("<div class='sub'>尾的转移矩阵 · 期号与开奖号的关联 · 2248 期</div>")
A("<div class='lead'>两个方向都测到底了：<b>尾没有任何记忆，期号也没有编码进开奖号。</b><br>"
  "但有一个数字很能说明问题——把“期号尾挑 3 个尾”这么土的规则拿去回测，<b>全样本能跑到 36.49%</b>，"
  "换到样本外只剩 <b>29.7%</b>。这两个数的差，就是所有这类方法的样子。</div>")

A("<div class='kpi'>")
A("<div class='kp'><b class='d'>61.2</b><span>转移矩阵卡方</span></div>")
A("<div class='kp'><b class='g'>103.0</b><span>显著所需</span></div>")
A("<div class='kp'><b class='y'>10.55%</b><span>重尾率</span></div>")
A("</div>")

# 热力图
A("<div class='card'><h2>一、尾的转移矩阵，10×10</h2>")
A("<div class='note' style='margin:0 0 8px'>行 = 上期特码尾，列 = 下期特码尾，格内数字 = 出现次数。颜色越亮，偏离期望越多。</div>")
A("<div class='hm'>")
A("<div class='hh'></div>" + "".join(f"<div class='hh'>{c}</div>" for c in range(10)))
for r in range(10):
    A(f"<div class='rl'>{r}→</div>")
    for c in range(10):
        z = RES[r][c]
        if z > 0:
            bg = f"rgba(255,107,122,{min(abs(z)/2.6,0.62):.2f})"
        else:
            bg = f"rgba(90,125,219,{min(abs(z)/2.6,0.62):.2f})"
        A(f"<div style='background:{bg}'>{M[r][c]}</div>")
A("</div>")
A("<table style='margin-top:12px'><tr><td>卡方统计量</td><td class='n y'>61.16</td></tr>")
A("<tr><td>自由度</td><td class='n d'>81</td></tr>")
A("<tr><td>0.05 显著所需</td><td class='n g'>103.0</td></tr>")
A("<tr><td>100 格里最大偏离</td><td class='n d'>z = +2.17（上期 9 尾 → 下期 5 尾）</td></tr></table>")
A("<div class='note'>61 对 103，连门槛的六成都不到。<b>上期是什么尾，对下期是什么尾，一点约束都没有。</b><br>"
  "最大那个偏离 z=2.17 也别当真：100 个格子里，纯随机下出现 2—3 个 |z|>2 的格子是标配。</div></div>")

# Δ 分布
A("<div class='card'><h2>二、尾差 Δ = 下期尾 − 上期尾</h2>")
A("<div class='bars'>")
mx = max(v[1] for v in DEL.values())
for k in range(10):
    v = DEL[str(k)]
    hgt = int((v[1] - 8) / (mx - 8) * 82)
    A(f"<div class='b{' hi' if k == 7 else ''}'><i style='height:{max(hgt,6)}px'></i><b>{v[1]:.1f}</b></div>")
A("</div>")
A("<table><tr><td>Δ=0（跟尾重号）</td><td class='n y'>10.55%</td><td class='n d'>理论 10.00</td></tr>")
A("<tr><td>Δ=7（最高）</td><td class='n y'>11.21%</td><td class='n d'>z = +1.92</td></tr>")
A("<tr><td>Δ=3（最低）</td><td class='n d'>9.17%</td><td class='n d'>z = −1.32</td></tr>")
A("<tr><td>Δ=±1（相邻尾）</td><td class='n d'>18.78%</td><td class='n d'>理论 20.00</td></tr></table>")
A("<div class='note'>十个差值全挤在 <b>9.17% 到 11.21%</b> 之间，跨度只有 2 个点，而单期σ就有 0.63 个点。"
  "Δ=7 那个 11.21% 是十个里最高，但十次比较之后，它站不住。</div>")
A("<div class='note'>顺带把 Δ 做成押注：<b>押 Δ=7 这一路（5 码）命中 11.21%，每元 +0.56%</b>。这是所有 Δ 里唯一为正的，"
  "但它只有 5 个号，波动大，而且是 10 个里挑出来的最好那个。</div></div>")

# 期号
A("<div class='card'><h2>三、期号尾 → 特码尾</h2>")
A("<table><tr><th>期号尾</th><th class='n'>样本</th><th class='n'>同尾次数</th><th class='n'>同尾率</th></tr>")
rows = sorted(PS.items(), key=lambda kv: -kv[1][2])
for k, v in rows:
    cl = "g" if v[2] > 11 else ("r" if v[2] < 8.5 else "d")
    A(f"<tr><td>尾 {k}</td><td class='n d'>{v[1]}</td><td class='n d'>{v[0]}</td><td class='n {cl}'>{v[2]:.2f}%</td></tr>")
A("</table>")
A("<div class='note'>期尾 8 最高 12.16%、期尾 4 最低 5.73%，看着差一倍。但每组只有 222 期，σ = 2.0 个点——"
  "12.16 是 +1.08σ，5.73 是 −2.14σ。十个组一起挑最大的，Bonferroni 之后要 2.8σ 才算数。</div>")
A("<div class='note'>整体同尾 <b>9.12%</b>（205/2247），比理论的 10% 还低——期号不但没帮上忙，还略微反向。</div>")
A("<table style='margin-top:10px'><tr><td>期号尾 → 特码尾 卡方</td><td class='n y'>64.49</td><td class='n d'>df 81，需 103.0</td></tr>")
A("<tr><td>期号 mod 12 → 特码尾</td><td class='n y'>117.15</td><td class='n d'>df 99，需 123.2</td></tr>")
A("<tr><td>期号 mod 12 → 段位</td><td class='n d'>36.97</td><td class='n d'>df 44，需 60.5</td></tr>")
A("<tr><td>期号数字和 → 特码尾</td><td class='n d'>—</td><td class='n d'>不显著</td></tr></table></div>")

# 过拟合
A("<div class='card'><h2>四、最土的那个规则，全样本 36.49%</h2>")
A("<div class='note' style='margin-top:0'>规则：每个期号尾，回头统计历史上它最常伴随的 3 个特码尾，然后押这 3 尾的全部号（约 15 码）。</div>")
A("<div class='big'><div><b class='g'>36.49%</b><span>全样本回测</span></div>"
  "<div><b class='y'>29.7%</b><span>前 1000 期定规则，后 1047 期</span></div></div>")
A("<table style='margin-top:10px'><tr><td>全样本每元</td><td class='n g'>+4.32%</td></tr>")
A("<tr><td>15 码平衡线</td><td class='n d'>32.61%</td></tr>")
A("<tr><td>样本外每元</td><td class='n r'>−2.9%</td></tr></table>")
A("<div class='warn'><b>同一个规则，从 +4.32% 掉到 −2.9%，只隔了一次切分。</b><br>"
  "36.49% 这个数字是真的，它确实被算出来了——但它算的是“规则对这段历史有多贴合”，不是“规则对未来有多准”。<br>"
  "样本外 10 个期尾的命中率分别是 34.96 / 29.37 / 27.56 / 26.77 / 34.92 / 23.81 / 28.23 / 30.89 / 31.71 / 28.46，围着 29.7 上下摆，"
  "没有一组达到 15 码该有的 32.61%。</div></div>")

# 其他
A("<div class='card'><h2>五、顺带测的几条</h2>")
A("<table><tr><td>上期 7 个号的尾集合，覆盖下期特码尾</td><td class='n d'>55.85%</td><td class='n d'>独立期望 54.87%</td></tr>")
A("<tr><td>期号 mod 49 + 1 正好开出来</td><td class='n d'>1.96%</td><td class='n d'>理论 2.04%</td></tr>")
A("<tr><td>押“上期尾、上期尾±1”（约 15 码）</td><td class='n r'>29.33%</td><td class='n r'>每元 −2.63%</td></tr>")
A("<tr><td>押“上期尾 +3 到 +7”（约 25 码）</td><td class='n r'>50.78%</td><td class='n r'>每元 −2.48%</td></tr></table>")
A("<div class='note'>上期 7 个号平均涉及 5.49 个不同的尾，按独立算本该覆盖 54.9% 的下期特码尾，实测 55.85%——多出来的 1 个点，不够一次下注的手续费。</div></div>")

A("<div class='ok' style='background:#1a1726;border-color:#2c2740'><b>这两条线为什么必然是这样</b>"
  "<div class='note' style='color:#c8c2d8;margin-top:8px'>尾只有 10 种，每期一个。如果上期尾能约束下期尾，转移矩阵就不会平，卡方该过百。它只有 61。"
  "期号更彻底：它是人为编的序号，跟摇奖机的物理过程没有任何因果路径。"
  "这两个方向能挖出信号的前提，是“摇奖机被期号影响”或“尾有惯性”——两个前提都不成立。</div></div>")

A("<div class='ok' style='background:#1a1726;border-color:#2c2740'><b>334 期（12-01）</b>"
  "<div class='sub' style='margin-top:8px;color:#9a93b0'>尾 3 6 9 全押 · 15 码 · 32.75%</div><div class='num'>")
for n in [3, 6, 9, 13, 16, 19, 23, 26, 29, 33, 36, 39, 43, 46, 49]:
    A(f"<b>{n:02d}</b>")
A("</div></div>")

A("<div class='note' style='margin-top:14px;color:#6f6885'>口径：第 201–2447 期共 2247 期 walk-forward。卡方用 Wilson-Hilferty 近似临界值。样本外切点在第 1200 期。</div>")

html = "<html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><style>" + CSS + "</style></head><body>" + "\n".join(B) + "</body></html>"
open("尾转移与期号.html", "w", encoding="utf-8").write(html)
print("ok", len(html))
