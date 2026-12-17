# -*- coding: utf-8 -*-
import json

L = json.load(open("ladder.json"))

# 每档取全样本最优（含 6 和 9）
STEPS = []
for n in range(2, 8):
    rows = L[str(n)]["top"]
    best = max(rows, key=lambda r: r["all"])
    STEPS.append(best)

TAILS = {
    0: [10, 20, 30, 40], 1: [1, 11, 21, 31, 41], 2: [2, 12, 22, 32, 42],
    3: [3, 13, 23, 33, 43], 4: [4, 14, 24, 34, 44], 5: [5, 15, 25, 35, 45],
    6: [6, 16, 26, 36, 46], 7: [7, 17, 27, 37, 47], 8: [8, 18, 28, 38, 48],
    9: [9, 19, 29, 39, 49],
}


def nums(combo):
    s = set()
    for c in combo:
        s |= set(TAILS[int(c)])
    return sorted(s)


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
.kp{flex:1;background:#15131e;border:1px solid #262233;border-radius:12px;padding:11px 3px;text-align:center}
.kp b{display:block;font-size:17px;font-weight:800}
.kp span{display:block;font-size:9px;color:#8b849e;margin-top:3px;line-height:1.3}
table{width:100%;border-collapse:collapse;font-size:12px}
th{font-size:10px;color:#6f6885;font-weight:500;padding:5px 1px;border-bottom:1px solid #2a2538}
td{padding:5.5px 1px;border-bottom:1px solid #1e1b28}
td.n{text-align:right;font-variant-numeric:tabular-nums}
.g{color:#58d68d}.r{color:#ff6b7a}.y{color:#e0b341}.d{color:#6f6885}.p{color:#8b7ef0}
.ok{background:#152218;border:1px solid #2a4433;border-radius:12px;padding:12px;margin-top:12px;font-size:13px}
.warn{background:#241a1d;border:1px solid #3a2430;border-radius:12px;padding:12px;margin-top:12px;font-size:13px}
.num{display:flex;flex-wrap:wrap;gap:4px;margin-top:6px}
.num b{background:#232032;border:1px solid #332c4a;border-radius:7px;padding:3px 5px;font-size:12px}
.num b.k{background:#3a2f14;border-color:#6b5520;color:#f0cf74}
.tag{display:inline-block;font-size:10px;padding:1px 6px;border-radius:5px;margin-left:5px;vertical-align:1px}
"""

B = []
P = B.append

P("<div class='hd'>押几尾才合适</div>")
P("<div class='sub'>6+9 打底，一尾一尾往上加 · 每档取最优组合 · 2247 期回测</div>")
P("<div class='lead'>你要的不只押 69，别的尾也要。行，我从 2 尾一路加到 7 尾，每档都穷举了最优组合。<br>"
  "<b>结论：押到第 4 尾就该停（0169，19 码，命中 41.97%，还赚 +1.60）。第 5 尾开始不赚钱。</b></div>")

P("<div class='kpi'>")
P("<div class='kp'><b class='y'>41.97%</b><span>押 4 尾命中率<br>19 码</span></div>")
P("<div class='kp'><b class='g'>+1.60%</b><span>押 4 尾每元<br>还站着</span></div>")
P("<div class='kp'><b class='r'>−0.37%</b><span>押 5 尾每元<br>开始赔</span></div>")
P("</div>")

# 一 阶梯表
P("<div class='card'><h2>一、2 尾到 7 尾，每档最优</h2>")
P("<div class='note' style='margin:0 0 7px'>每一档都在“必须同时含 6 和 9”的前提下穷举（2 尾 1 组、3 尾 8 组、4 尾 28 组、5 尾 56 组、6 尾 70 组、7 尾 56 组）。</div>")
P("<table><tr><th>押几尾</th><th>组合</th><th class='n'>码</th><th class='n'>命中率</th><th class='n'>每元</th><th class='n'>前/后</th></tr>")
for s in STEPS:
    n = len(s["combo"])
    cls = "g" if s["all"] > 0 else "r"
    P("<tr><td>" + str(n) + " 尾</td><td class='y'>" + s["combo"] + "</td>"
      "<td class='n d'>" + str(s["size"]) + "</td>"
      "<td class='n'>" + ("%.2f" % (s["rate"] * 100)) + "</td>"
      "<td class='n " + cls + "'>" + ("%+.2f" % (s["all"] * 100)) + "</td>"
      "<td class='n d'>" + ("%+.1f/%+.1f" % (s["a"] * 100, s["b"] * 100)) + "</td></tr>")
P("</table>")
P("<div class='warn'><b>前四档站着，第五档开始跪。</b>押 5 尾（01689，24 码）命中率已经 51.98%，但每元 −0.37；"
  "押 6 尾 −1.95，押 7 尾 −3.30。<b>命中率涨得越顺，钱漏得越快。</b></div></div>")

# 二 曲线
P("<div class='card'><h2>二、命中率往上，每元往下</h2>")
P("<div class='note' style='margin:0 0 4px'>金色柱 = 命中率（左轴向上），紫色线 = 每元（右轴）。</div>")

xs = [40 + i * 52 for i in range(len(STEPS))]
W, H = 360, 220
PL, PR, PT, PB = 34, 34, 18, 34


def ybar(v):
    return 190 - (v - 15) / 60 * 150


def yline(v):
    return 105 - v / 5.2 * 80


svg = ["<svg viewBox='0 0 360 220' style='width:100%;height:auto;margin-top:6px'>"]
svg.append("<line x1='24' y1='190' x2='344' y2='190' stroke='#2a2538'/>")
for gy in (190, 145, 100, 55, 10):
    svg.append("<line x1='24' y1='%d' x2='344' y2='%d' stroke='#1e1b28' stroke-dasharray='2 3'/>" % (gy, gy))
# 零线
yz = yline(0)
svg.append("<line x1='24' y1='%.1f' x2='344' y2='%.1f' stroke='#6b5a20' stroke-dasharray='4 3'/>" % (yz, yz))
for i, s in enumerate(STEPS):
    x = xs[i]
    h = 190 - ybar(s["rate"] * 100)
    col = "#e0b341" if s["all"] > 0 else "#8a6a28"
    svg.append("<rect x='%.1f' y='%.1f' width='22' height='%.1f' rx='3' fill='%s' opacity='%.2f'/>" %
               (x - 11, ybar(s["rate"] * 100), h, col, 0.85 if s["all"] > 0 else 0.45))
    svg.append("<text x='%.1f' y='%.1f' font-size='8.5' fill='#8b849e' text-anchor='middle'>%d尾</text>" % (x, 204, len(s["combo"])))
pts = " ".join("%.1f,%.1f" % (xs[i], yline(STEPS[i]["all"] * 100)) for i in range(len(STEPS)))
svg.append("<polyline points='%s' fill='none' stroke='#8b7ef0' stroke-width='2'/>" % pts)
for i, s in enumerate(STEPS):
    yy = yline(s["all"] * 100)
    svg.append("<circle cx='%.1f' cy='%.1f' r='3' fill='#8b7ef0' stroke='#0b0a10' stroke-width='1'/>" % (xs[i], yy))
    svg.append("<text x='%.1f' y='%.1f' font-size='8' fill='#b0a8ff' text-anchor='middle'>%+.1f</text>" % (xs[i], yy - 6, s["all"] * 100))
    svg.append("<text x='%.1f' y='%.1f' font-size='8' fill='#c9a94a' text-anchor='middle'>%.0f</text>" % (xs[i], ybar(s["rate"] * 100) - 4, s["rate"] * 100))
svg.append("<text x='8' y='112' font-size='8' fill='#c9a94a' transform='rotate(-90 8 112)' text-anchor='middle'>命中率</text>")
svg.append("<text x='352' y='112' font-size='8' fill='#b0a8ff' transform='rotate(90 352 112)' text-anchor='middle'>每元</text>")
svg.append("</svg>")
P("".join(svg))

P("<div class='note'>金柱一路长高、紫线一路下穿零轴，两条线在 4 尾和 5 尾之间交叉。"
  "<b>交叉点就是“中得多”和“赚得到”的分手处。</b></div></div>")

# 三 边际
P("<div class='card'><h2>三、每加一尾，要付多少</h2>")
P("<table><tr><th>这一步</th><th class='n'>命中率涨</th><th class='n'>每元跌</th><th class='n'>划算度</th></tr>")
steps = [("加第 3 尾（0）", 1), ("加第 4 尾（1）", 2), ("加第 5 尾（8）", 3), ("加第 6 尾（4）", 4), ("加第 7 尾（5）", 5)]
for lab, i in steps:
    d = STEPS[i]["rate"] - STEPS[i - 1]["rate"]
    e = STEPS[i]["all"] - STEPS[i - 1]["all"]
    ratio = d / abs(e) if e else 0
    star = "★" if ratio > 10 else ("☆" if ratio > 6 else "·")
    col = "g" if ratio > 10 else ("y" if ratio > 6 else "d")
    P("<tr><td>" + lab + "</td><td class='n g'>+" + ("%.1f" % (d * 100)) + "</td>"
      "<td class='n r'>" + ("%.2f" % (e * 100)) + "</td>"
      "<td class='n " + col + "'>" + ("%.1f" % ratio) + " " + star + "</td></tr>")
P("</table>")
P("<div class='note'><b>“划算度” = 命中率涨几个点 ÷ 每元跌几个点，越大越值。</b><br>"
  "加第 4 尾（尾 1）最划算：命中率一口气涨 10.8 点，只花 0.76 点。<br>"
  "加第 5 尾（尾 8）最坑：同样涨 10 点，要付 1.97 点，一下就翻过零轴。</div>")
P("<div class='ok'><b>所以答案很具体：想多押可以，押到 0169 为止。</b><br>"
  "它就是 6+9 再加尾 0 和尾 1——四个尾，19 码，命中率 41.97%，每元还留 +1.60。<br>"
  "<b>再加就是白送。</b></div></div>")

# 四 3尾两选
P("<div class='card'><h2>四、3 尾档有个岔路：169 还是 069</h2>")
P("<table><tr><th>组合</th><th class='n'>码</th><th class='n'>命中率</th><th class='n'>全</th><th class='n'>前半</th><th class='n'>后半</th></tr>")
P("<tr><td class='y'>169</td><td class='n d'>15</td><td class='n'>33.47</td><td class='n g'>+2.63</td><td class='n g'>+6.21</td><td class='n r'>−0.24</td></tr>")
P("<tr><td class='y'>069</td><td class='n d'>14</td><td class='n'>31.15</td><td class='n g'>+2.36</td><td class='n g'>+1.96</td><td class='n g'>+2.68</td></tr>")
P("</table>")
P("<div class='note'>169 全样本更高（+2.63），<b>但它是靠前半段一口气挣了 6.21 撑起来的，后半段已经 −0.24。</b><br>"
  "069 全样本低 0.27，可两半几乎一样（+1.96 / +2.68）——<b>这才叫稳。</b><br>"
  "所以 3 尾档我推 069，不推账面更好看的 169。</div></div>")

# 五 号码
P("<div class='card'><h2>五、334 期，四档任你挑</h2>")
for s in STEPS[:4]:
    combo = s["combo"]
    ns = nums(combo)
    tag = ""
    if combo == "69":
        tag = "<span class='tag' style='background:#3a2f14;color:#f0cf74'>收益最高</span>"
    elif combo == "0169":
        tag = "<span class='tag' style='background:#1e3a29;color:#7fd39a'>甜点</span>"
    elif combo == "01689":
        tag = "<span class='tag' style='background:#3a1e24;color:#e08a96'>打平</span>"
    P("<div style='margin-top:11px'><div style='font-size:12.5px;color:#c8c0dc'>"
      "<b style='color:#e0b341;font-size:13px'>" + combo + "</b> · " + str(s["size"]) + " 码 · 命中 "
      + ("%.2f" % (s["rate"] * 100)) + "% · 每元 " + ("%+.2f" % (s["all"] * 100)) + "%" + tag + "</div>")
    P("<div class='num'>")
    for v in ns:
        k = " k" if (v % 10 == 6 or v % 10 == 9) else ""
        P("<b class='" + k.strip() + "'>" + ("%02d" % v) + "</b>")
    P("</div></div>")
P("<div class='note'>金色的是 6 尾和 9 尾的号，四档里都有，不动的就这 10 个。"
  "上面两档（69、069）是赚钱的，下面两档（0169、01689）是拿钱换中奖频率。</div>")
P("<div class='warn'><b>我的建议：押 0169。</b><br>"
  "10 码的中率 22.65% 三个月不中一次很正常，熬不住。<br>"
  "19 码 41.97%，差不多两期半中一次，每元还剩 +1.60——<b>这是唯一一档“既中得多、又还站着”的。</b></div></div>")

P("<div class='note' style='margin-top:14px;color:#6f6885'>口径：2248 期，回测 2247 期（第 201 起），切点第 1200 期（前 999 / 后 1248）。"
  "每元 = 命中率×46÷码数 − 1。每档均在“必须含尾 6 和尾 9”前提下穷举全部组合，取全样本每元最高者。</div>")

html = ("<html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<style>" + CSS + "</style></head><body>" + "\n".join(B) + "</body></html>")
open("押几尾最合适.html", "w", encoding="utf-8").write(html)
print("ok")
