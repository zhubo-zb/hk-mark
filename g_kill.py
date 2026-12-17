# -*- coding: utf-8 -*-
import json

R = json.load(open("kill_tail.json"))
L = sorted(R.values(), key=lambda x: -x["ex"])

# 稳健法：前后两半超额都为正
stable = [r for r in L if (r["a"] - r["base"]) > 0 and (r["b"] - r["base"]) > 0]
vote = {}
for r in stable:
    vote[r["cur"]] = vote.get(r["cur"], 0) + 1
vtxt = " · ".join("%d尾×%d" % (k, v) for k, v in sorted(vote.items(), key=lambda x: -x[1]))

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
table{width:100%;border-collapse:collapse;font-size:11.8px}
th{font-size:10px;color:#6f6885;font-weight:500;padding:5px 1px;border-bottom:1px solid #2a2538}
td{padding:5px 1px;border-bottom:1px solid #1e1b28}
td.n{text-align:right;font-variant-numeric:tabular-nums}
.g{color:#58d68d}.r{color:#ff6b7a}.y{color:#e0b341}.d{color:#6f6885}
.ok{background:#152218;border:1px solid #2a4433;border-radius:12px;padding:12px;margin-top:12px;font-size:13px}
.warn{background:#241a1d;border:1px solid #3a2430;border-radius:12px;padding:12px;margin-top:12px;font-size:13px}
.eq{background:#12101a;border:1px solid #2a2540;border-radius:11px;padding:14px 10px;margin:11px 0;text-align:center;font-size:13.5px;line-height:1.9}
.eq b{font-size:17px}
.num{display:flex;flex-wrap:wrap;gap:4px;margin-top:6px}
.num b{background:#232032;border:1px solid #332c4a;border-radius:7px;padding:3px 5px;font-size:12px}
.vb{display:flex;align-items:center;gap:6px;margin:4px 0;font-size:11.5px}
.vb .lb{width:78px;color:#a79ec0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.vb .tr{flex:1;height:12px;background:#1c1928;border-radius:3px;overflow:hidden}
.vb .fl{display:block;height:100%;border-radius:3px}
.vb .vl{width:40px;text-align:right;font-variant-numeric:tabular-nums}
"""

B = []
P = B.append
P("<div class='hd'>网上 59 个杀尾法，实测排名</div>")
P("<div class='sub'>从东莞福彩、广东福彩、乐彩论坛、3D 杀尾清单抄来并移植到 49 码特码尾 · 2247 期回测</div>")
P("<div class='lead'>先说最硬的一句：<b>59 个方法，59 个亏。</b><br>"
  "排名第一的那个，不是任何公式——是把“杀 2 尾”一直杀下去。<br>"
  "但就算冠军，46 倍赔率下每元还是 <b>−4.65%</b>。</div>")

P("<div class='kpi'>")
P("<div class='kp'><b class='y'>91.50</b><span>最高正确率<br>固定杀 0 尾</span></div>")
P("<div class='kp'><b class='r'>95.65</b><span>46 倍保本线<br>需要做到</span></div>")
P("<div class='kp'><b class='r'>+1.41</b><span>最高超额<br>保本要 +5.85</span></div>")
P("</div>")

# 一、公式
P("<div class='card'><h2>一、正确率这个指标是假的</h2>")
P("<div class='note' style='margin-top:0'>杀一尾的正确率随便都是 90% 上下，因为 49 码里那个尾本来就只有 4~5 个号。"
  "砍掉 5 个号，剩 44 个，蒙对的概率天然就是 44/49 = 89.8%。<br>"
  "所以真正要看的不是“对了多少次”，而是<b>比瞎猜多对了多少</b>——我叫它超额。</div>")
P("<div class='eq'>超额 = 实际正确率 − 剩余码数 ÷ 49<br>"
  "每元 = <b>−6.12%</b> + 超额 × 46 ÷ 码数</div>")
P("<div class='note'>第二行是从第一行推出来的。它说明一件事：<b>在 46 倍赔率下，砍多少码根本不影响盈亏，"
  "只有超额有影响。</b><br>"
  "每元要归零，超额必须 ≥ 6.12% × 44 ÷ 46 = <b>5.85 个点</b>。<br>"
  "而全网最好的一招，只给到 <b>1.41 个点</b>。差 4.44 个点，这就是全部答案。</div></div>")

# 二、排名
P("<div class='card'><h2>二、59 法排名（按超额）</h2>")
P("<div class='note' style='margin:0 0 7px'>超额 = 比蒙强多少。绿色正、红色负。最后一列是按 46 倍算的每元。</div>")
P("<table><tr><th>方法</th><th class='n'>码</th><th class='n'>正确率</th><th class='n'>超额</th><th class='n'>前/后</th><th class='n'>每元%</th></tr>")
for r in L[:13]:
    ex = r["ex"]
    P("<tr><td>" + r["name"] + "</td><td class='n d'>" + ("%.1f" % r["size"]) + "</td>"
      "<td class='n'>" + ("%.2f" % (r["rate"] * 100)) + "</td>"
      "<td class='n " + ("g" if ex > 0 else "r") + "'>" + ("%+.2f" % (ex * 100)) + "</td>"
      "<td class='n d'>" + ("%+.1f/%+.1f" % ((r["a"] - r["base"]) * 100, (r["b"] - r["base"]) * 100)) + "</td>"
      "<td class='n r'>" + ("%+.2f" % (r["ev46"] * 100)) + "</td></tr>")
P("<tr><td class='d'>⋯ 中间 41 个 ⋯</td><td colspan='5' class='d' style='text-align:center'>全部为负</td></tr>")
for r in L[-4:]:
    ex = r["ex"]
    P("<tr><td>" + r["name"] + "</td><td class='n d'>" + ("%.1f" % r["size"]) + "</td>"
      "<td class='n'>" + ("%.2f" % (r["rate"] * 100)) + "</td>"
      "<td class='n r'>" + ("%+.2f" % (ex * 100)) + "</td>"
      "<td class='n d'>" + ("%+.1f/%+.1f" % ((r["a"] - r["base"]) * 100, (r["b"] - r["base"]) * 100)) + "</td>"
      "<td class='n r'>" + ("%+.2f" % (r["ev46"] * 100)) + "</td></tr>")
P("</table>")
P("<div class='note'>“特码+7” 垫底 −1.23。有意思的是“特码+3” 却有 +0.80，"
  "“特码+1” +0.71，“特码+5” −0.09。同一个家族里，改个数字就从正变负——<b>这本身就说明它们在瞎猜。</b></div></div>")

# 三、冠军
P("<div class='card'><h2>三、冠军不是公式</h2>")
P("<div class='note' style='margin-top:0'>排第一的是“固定杀 2 尾”：每期都杀 2 尾，"
  "正确率 91.20%，超额 <b class='g'>+1.41</b>，前半 +1.65、后半 +1.16，两段都正。</div>")
P("<div class='note'>原因很土：<b>尾 2 七年来出现得最少。</b>2448 期里尾 2 只出现 215 次，"
  "平均应为 245 次，少了 30 次。折算下来它只占 8.78%，比理论的 10.2% 低 1.4 个点。<br>"
  "但这里必须泼一盆水：<b>这是从 59 个方法里挑出来的，属于事后选优。</b>"
  "尾 2 的 z 值只有 −1.56，压根没到显著。换个样本，它可能就是最后一个。<br>"
  "同样，“固定杀 7 尾” +0.90 也是这个道理，尾 7 只出现 228 次。</div>")
P("<div class='warn'><b>所以真正的结论是：没有一个公式能预测下期尾。</b><br>"
  "59 个方法的超额全挤在 −1.23 到 +1.41 这个窄带里，"
  "而真正的随机波动本来就有这么大。<b>这个带宽，就是噪音的宽度。</b></div></div>")

# 四、反直觉
P("<div class='card'><h2>四、一个反直觉的坑：正确率最高的，亏得最狠</h2>")
P("<div class='note' style='margin-top:0'>“固定杀 0 尾”正确率 91.50%，全场第一。但它每元 <b class='r'>−6.47%</b>，倒数第二差。</div>")
P("<table style='margin-top:8px'><tr><th>杀法</th><th class='n'>剩余码</th><th class='n'>正确率</th><th class='n'>每元</th></tr>")
P("<tr><td>杀 0 尾</td><td class='n d'>45</td><td class='n y'>91.50%</td><td class='n r'>−6.47%</td></tr>")
P("<tr><td>杀其它任一尾</td><td class='n d'>44</td><td class='n' style='color:#8b7ef0'>91.2%</td><td class='n g'>−4.65%</td></tr>")
P("</table>")
P("<div class='note'>因为尾 0 只有 10/20/30/40 四个号（49 码除不尽 10，没有 0 号也没有 50 号）。"
  "杀它只砍 4 码，剩 45 码。<b>砍得越少，46 倍赔率的抽水就越重。</b><br>"
  "而尾 0 的实际出现率 8.42%，还略高于理论 8.16%——它比你想象的更爱来。"
  "<b>正确率第一，收益倒数第二，这就是结构红利和真实信息的区别。</b></div></div>")

# 五、投票
P("<div class='card'><h2>五、公式们投票要杀 6，而 6 是最该押的</h2>")
P("<div class='note' style='margin:0 0 6px'>我把两半都为正的 15 个方法挑出来，看它们对 334 期各指向哪一尾：</div>")
P("<div class='note' style='color:#c8c0dc;font-size:13px'>" + vtxt + "</div>")
P("<div class='note'>票数最多的是尾 6。可你上轮刚看到的结论是：<b>尾 6 全样本出现率 11.11%，是十尾里最该押的那个。</b><br>"
  "十五个方法，吵了半天，最后集体指向了最不该杀的一尾。"
  "<b>它们不是在预测，是在做算术。</b><br>"
  "这也是我不敢把它们推给你的原因——杀 6 尾等于把刚赚到的那 4.2 个点亲手扔掉。</div></div>")

# 六、怎么用
P("<div class='card'><h2>六、那这东西到底怎么用</h2>")
P("<div class='note' style='margin-top:0'>三句话，从能用到不能用：</div>")
P("<div class='ok'><b>① 唯一真正有用的杀法：杀 0 尾，把 069 削成 69</b><br>"
  "<span style='color:#9a93b0;font-size:12.5px'>069 的 14 码每元 +2.36%，砍掉 0 尾剩 10 码，跳到 +4.20%。"
  "杀 0 的正确率 91.50% 是全场最高，而且它不是靠公式，是靠“尾 0 只有 4 个号”这个硬结构。<br>"
  "这里说的不是“押剩 45 码”——那是第四节里亏 6.47% 的那件事。是<b>从已经选好的 14 码里把 0 尾那 4 个划掉</b>，只押剩下的 10 个。</span>"
  "<div class='num'>")
for v in (6, 9, 16, 19, 26, 29, 36, 39, 46, 49):
    P("<b>" + ("%02d" % v) + "</b>")
P("</div></div>")
P("<div class='ok'><b>② 要单玩杀一尾，先看赔率够不够 48.3</b><br>"
  "<span style='color:#9a93b0;font-size:12.5px'>59 个方法的保本赔率全在 48.24~49.68 之间，最好的是杀 2 尾的 48.24。"
  "盘口给 46 倍，怎么杀都亏 4.6~7.4%；给 48.5 倍，杀 2 尾能小赚 0.5%。<b>赔率决定生死，方法只是小数点。</b></span></div>")
P("<div class='warn'><b>③ 别杀 6，别杀 9</b><br>"
  "尾 6 出现率 11.11%、尾 9 是 11.44%，两个都比理论高出一截。"
  "杀这两个的正确率只有 88~89%，是全场最亏的区间。<br>"
  "334 期要杀就杀 2 尾——但说实话，我更倾向你别杀，直接把 6+9 那 10 码押满。</div>")

P("<div class='note' style='margin-top:14px;color:#6f6885'>口径：2248 期，回测 2247 期（第 61 起），每期用 t 期数据算 t+1 期。"
  "正确率 = 被杀的尾没有开出特码。每元按 46 倍。方法来源：东莞福彩七种杀号法、广东福彩和值尾/特码+3、"
  "乐彩论坛杀一尾帖、彩经网 3D 杀尾清单，移植到 49 码特码尾。</div>")

html = ("<html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<style>" + CSS + "</style></head><body>" + "\n".join(B) + "</body></html>")
open("杀一尾方法实测.html", "w", encoding="utf-8").write(html)
print("ok")
