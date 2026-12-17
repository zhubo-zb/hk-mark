# -*- coding: utf-8 -*-
import json

F = json.load(open("freq69.json"))

ORDER = ["6/9 每期都在", "6/9 出场 95%", "6/9 出场 90%", "6/9 出场 80%",
         "6/9 出场 67%", "6/9 出场 50%", "每期换一组（120组轮回）", "随机3尾（400次平均）"]

TAILS = {
    0: [10, 20, 30, 40], 1: [1, 11, 21, 31, 41], 2: [2, 12, 22, 32, 42],
    3: [3, 13, 23, 33, 43], 4: [4, 14, 24, 34, 44], 5: [5, 15, 25, 35, 45],
    6: [6, 16, 26, 36, 46], 7: [7, 17, 27, 37, 47], 8: [8, 18, 28, 38, 48],
    9: [9, 19, 29, 39, 49],
}


def nums(ss):
    s = set()
    for k in ss:
        s |= set(TAILS[k])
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
.num b.q{background:#1e2a3a;border-color:#2c4460;color:#8fb8e0}
"""

B = []
P = B.append

P("<div class='hd'>每期都换尾，要付多少</div>")
P("<div class='sub'>不定死 6 和 9 · 让它们按节奏缺席，空位让给别的尾 · 2247 期</div>")
P("<div class='lead'>你不要每期都押 6 和 9。行，我把“6 和 9 各自缺席一部分期数、空出的位置让给上期开出的那一尾”做成了可控开关，一档一档往下松。<br>"
  "<b>结果：松到“每 5 期里 6 缺席 1 期、9 缺席 1 期”，收益反而最高（+3.38%），而且 94.6% 的期数组合都不一样。</b></div>")

P("<div class='kpi'>")
P("<div class='kp'><b class='g'>+3.38%</b><span>最优折中<br>11.8 码</span></div>")
P("<div class='kp'><b class='y'>94.6%</b><span>期数与上期<br>组合不同</span></div>")
P("<div class='kp'><b class='r'>−5.55%</b><span>彻底每期换组<br>等于随机</span></div>")
P("</div>")

# 一
P("<div class='card'><h2>一、一档一档松，看掉多少</h2>")
P("<div class='note' style='margin:0 0 7px'>规则：每 d 期里，6 缺席 1 期、9 缺席 1 期（错开），空出的位置押“上期特码尾”。"
  "6、9 都在时是 3 尾，缺一个时是 2 尾，所以码数会自动变少。</div>")
P("<table><tr><th>方案</th><th class='n'>码</th><th class='n'>命中率</th><th class='n'>每元</th><th class='n'>换尾率</th></tr>")
for k in ORDER:
    v = F[k]
    if k.startswith("每期换") or k.startswith("随机"):
        continue
    col = "g" if v["all"] > 0 else "r"
    P("<tr><td>" + k + "</td><td class='n d'>" + ("%.2f" % v["size"]) + "</td>"
      "<td class='n'>" + ("%.2f" % (v["rate"] * 100)) + "</td>"
      "<td class='n " + col + "'>" + ("%+.2f" % (v["all"] * 100)) + "</td>"
      "<td class='n d'>" + ("%.1f" % (v["sw"] * 100)) + "</td></tr>")
P("</table>")
P("<div class='note'>注意每元的走势：<b>它不是单调往下掉，是在 +1.1 到 +3.4 之间乱晃。</b><br>"
  "6 和 9 每期都在，+2.95%；松到 80%，+3.38%；松到 50%，+2.36%。<br>"
  "晃的那两点幅度，就是噪声的宽度。<br>更根本的是：缺席让码数变小，而<b>码数越少，同样一份份额优势被放大得越狠</b>——命中率掉了，但除数掉得更快。</div></div>")

# 二
P("<div class='card'><h2>二、但“彻底换”就是随机</h2>")
P("<table><tr><th>做法</th><th class='n'>码</th><th class='n'>命中率</th><th class='n'>每元</th></tr>")
for k in ("每期换一组（120组轮回）", "随机3尾（400次平均）"):
    v = F[k]
    P("<tr><td>" + k.replace("（400次平均）", "（400 次平均）") + "</td><td class='n d'>" + ("%.2f" % v["size"]) + "</td>"
      "<td class='n'>" + ("%.2f" % (v["rate"] * 100)) + "</td>"
      "<td class='n r'>" + ("%+.2f" % (v["all"] * 100)) + "</td></tr>")
P("</table>")
P("<div class='warn'><b>这两个数字挨得太近了：−5.55% 和 −6.03%。</b><br>"
  "120 组三尾全轮换，听着是“每期都不同”的极致，跑出来的命中率 30.17%，"
  "和纯粹随机抽三尾的 30.03% 只差 0.14 个点。<br>"
  "<b>换句话说，只要把 6 和 9 拿掉、每期自由挑三尾，你就是在随机押注。</b>"
  "随机的期望值就是 −6.12%，这是 46 倍赔率固定的抽水，跟运气无关。</div></div>")

# 三
P("<div class='card'><h2>三、为什么偏偏是 80% 那档最好</h2>")
P("<div class='note' style='margin-top:0'>看前后两半就明白了：</div>")
P("<table><tr><th>方案</th><th class='n'>前半</th><th class='n'>后半</th><th class='n'>落差</th></tr>")
for k in ("6/9 每期都在", "6/9 出场 90%", "6/9 出场 80%", "6/9 出场 67%", "6/9 出场 50%"):
    v = F[k]
    gap = v["b"] - v["a"]
    P("<tr><td>" + k + "</td><td class='n g'>" + ("%+.2f" % (v["a"] * 100)) + "</td>"
      "<td class='n " + ("g" if v["b"] > 0 else "r") + "'>" + ("%+.2f" % (v["b"] * 100)) + "</td>"
      "<td class='n r'>" + ("%.2f" % (gap * 100)) + "</td></tr>")
P("</table>")
P("<div class='note'>全部方案的<b>前半段都在 +4 到 +12.6 之间</b>，好看得不像话。"
  "问题全在后半段（2024 年中之后）：<br>"
  "80% 那档后半只掉到 −1.48，是唯一还挂得住的；50% 那档后半 −6.97，直接崩。"
  "<b>所以“80% 最好”不是因为它多聪明，是因为它崩得最慢。</b></div>")
P("<div class='warn'><b>这条曲线在往后走的时候是往下斜的。</b><br>"
  "6 尾和 9 尾的份额优势，2021~2024 年很扎实，2024 年之后明显变薄。"
  "你看到的 +3.38%，是六年多的平均数，不是最近的表现。<b>最近两年它已经是负的。</b></div></div>")

# 四
P("<div class='card'><h2>四、334 期怎么押</h2>")
P("<div class='note' style='margin-top:0'>按 80% 那档的节奏排下来（每 5 期，6 缺 1 期、9 缺 1 期，错开）。"
  "“上期尾”= 上一期特码的个位，334 期是 43，所以上期尾 = 3。</div>")

sched = [(334, [3, 6, 9], "6、9 都在，上期尾 3 补位"),
         (335, [6], "6 在，9 缺席，空位让给上期尾"),
         (336, [9], "9 在，6 缺席，空位让给上期尾"),
         (337, [6, 9], "6、9 都在"),
         (338, [6, 9], "6、9 都在")]
for per_no, base, desc in sched:
    if per_no == 334:
        ss = set(base)
        ns = nums(ss)
        P("<div style='margin-top:10px'><div style='font-size:12.5px;color:#c8c0dc'>"
          "<b class='y'>" + str(per_no) + " 期</b> · " + desc + " · " + str(len(ns)) + " 码</div>")
        P("<div class='num'>")
        for v in ns:
            k = "k" if (v % 10 == 6 or v % 10 == 9) else ("q" if v % 10 == 3 else "")
            P("<b class='" + k + "'>" + ("%02d" % v) + "</b>")
        P("</div></div>")
    else:
        P("<div style='margin-top:9px;font-size:12px;color:#8b849e'>"
          "<b style='color:#a79ec0'>" + str(per_no) + " 期</b> · " + desc + " · 押 " + " + ".join(str(x) + "尾" for x in base) + " + 上期尾</div>")
P("<div class='note'>金色是 6、9 的号，蓝色是这期补位的 3 尾。335 那一期只有 6 加一个上期尾，"
  "大约 10 码；336 换成 9 加一个上期尾。<b>这就是“每期不一样”真正长什么样。</b></div></div>")

# 五
P("<div class='card'><h2>五、你要的和我能给的</h2>")
P("<div class='note' style='margin-top:0'>说三句实话：</div>")
P("<div class='ok'><b>① “每期都不同”本身不花钱，花的是“不带 6 和 9”的钱。</b><br>"
  "<span style='color:#9a93b0;font-size:12.5px'>让 6、9 缺席 20% 的期数，每元还是 +3.38；"
  "彻底不带它们，直接掉到 −5.55。<b>差别不在换不换，在带不带。</b></span></div>")
P("<div class='ok'><b>② 80% 是折中里最不坏的一档，不是最优的一档。</b><br>"
  "<span style='color:#9a93b0;font-size:12.5px'>它的后半段 −1.48，说到底还是在亏。"
  "如果你要的是“长期真能剩钱”，死的 69（+4.20）仍是唯一说过话的答案；"
  "如果你要的是“每期有变化、又不至于崩”，那就是 80% 这档。</span></div>")
P("<div class='warn'><b>③ 我不会把 80% 这档说成“能赚钱”。</b><br>"
  "它是靠前半段 +9.47 撑着的，后半 −1.48。往后跑，最可能就是贴着零轴小幅亏损——"
  "比随机好，但好不到能覆盖抽水。<b>真正决定你赚不赚的还是赔率：46 倍太狠，48 倍以上才有戏。</b></div>")

P("<div class='note' style='margin-top:14px;color:#6f6885'>口径：2248 期，回测 2247 期（第 201 起）。"
  "换尾率 = 当期尾组合与上一期不同的比例。每元按实际码数、46 倍计算。"
  "“6/9 出场 80%”= 每 5 期 6 缺席 1 期、9 缺席 1 期，缺席位押上期特码尾。</div>")

html = ("<html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<style>" + CSS + "</style></head><body>" + "\n".join(B) + "</body></html>")
open("每期换尾的代价.html", "w", encoding="utf-8").write(html)
print("ok")
