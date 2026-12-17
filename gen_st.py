# -*- coding: utf-8 -*-
dist={7:12,8:136,9:239,10:221,11:140,12:108,13:30,14:22,15:11,16:3,17:2}
W,H=340,180;L,R,Tp,B=34,10,16,44
ks=sorted(dist)
mx=max(dist.values())
def Y(v): return H-B-(v/mx)*(H-B-Tp)
gw=(W-L-R)/len(ks)
s=[f'<svg viewBox="0 0 {W} {H}" width="100%" style="display:block">']
s.append(f'<line x1="{L}" y1="{Y(10.08):.1f}" x2="{W-R}" y2="{Y(10.08):.1f}" stroke="#7a3038" stroke-width="1" stroke-dasharray="3 3"/>')
s.append(f'<text x="{W-R}" y="{Y(10.08)-4:.1f}" fill="#c96a76" font-size="7.4" text-anchor="end">平均 10.1 期</text>')
for i,k in enumerate(ks):
    x=L+gw*i
    v=dist[k]
    s.append(f'<rect x="{x+2:.1f}" y="{Y(v):.1f}" width="{gw-4:.1f}" height="{H-B-Y(v):.1f}" fill="{"#ff6b7a" if k>=15 else "#5b8def"}" rx="2" opacity=".88"/>')
    s.append(f'<text x="{x+gw/2:.1f}" y="{Y(v)-3:.1f}" fill="#c8cdd8" font-size="7" text-anchor="middle">{v}</text>')
    s.append(f'<text x="{x+gw/2:.1f}" y="{H-B+11:.1f}" fill="#7d8494" font-size="7.6" text-anchor="middle">{k}</text>')
s.append(f'<text x="{(L+W-R)/2:.1f}" y="{H-18}" fill="#5b6272" font-size="7.6" text-anchor="middle">最长连续命中（期）</text>')
s.append(f'<text x="{(L+W-R)/2:.1f}" y="{H-5}" fill="#4d5361" font-size="7.2" text-anchor="middle">924 组六肖 · 全部 2448 期 · 纯随机</text>')
s.append("</svg>");CH="".join(s)

html=f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>为什么</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;padding:14px 12px 36px;background:#0f1116;color:#e8eaf0;line-height:1.55;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}}
.wrap{{max-width:880px;margin:0 auto}}h1{{font-size:17px;margin:0 0 3px}}
.sub{{font-size:12px;color:#7d8494;margin-bottom:12px}}
.card{{background:#171a21;border:1px solid #232833;border-radius:12px;padding:13px;margin-bottom:11px}}
.ttl{{font-size:13px;font-weight:600;margin-bottom:2px}}.desc{{font-size:11px;color:#767d8d;margin-bottom:8px}}
.note{{font-size:11px;color:#6b7280;margin-top:9px;line-height:1.8}}
.kpi{{display:flex;gap:8px;margin-bottom:10px}}
.kpi div{{flex:1;background:#12151b;border-radius:8px;padding:9px 4px;text-align:center}}
.kpi b{{display:block;font-size:14px;font-variant-numeric:tabular-nums}}
.kpi span{{font-size:9px;color:#6f7686}}
.big{{font-size:12px;color:#c9d0dd;line-height:1.85}}.big b{{color:#ff6b7a}}
ol{{margin:6px 0 0;padding-left:17px;font-size:11.5px;color:#c9d0dd;line-height:1.8}}
ol b{{color:#ff9aa5}}
table{{width:100%;border-collapse:collapse;font-size:10.5px;margin-top:6px}}
th,td{{padding:5px 4px;text-align:center;border-bottom:1px solid #1e232c}}
th{{color:#7d8494;font-weight:500;font-size:9px}}
td.l{{text-align:left;color:#b9c0cf}}
.src{{font-size:10px;color:#5b6272;margin-top:10px;line-height:1.7}}
</style></head><body><div class="wrap">
<h1>为什么有人六肖能做到很少错</h1>
<div class="sub">2448 期实测 ＋ 纯概率推算</div>

<div class="kpi">
<div><b style="color:#ff6b7a">10.1</b><span>随机六肖平均连中期数</span></div>
<div><b style="color:#ff6b7a">17</b><span>随机六肖最长连中</span></div>
<div><b>1/776</b><span>20 期错 3 期以内的概率</span></div>
</div>

<div class="card">
<div class="ttl">一、先把 924 组六肖全跑一遍</div>
<div class="desc">不改任何参数，纯看随机能到多准</div>
{CH}
<div class="big" style="margin-bottom:6px">
924 组六肖，每组都在 2448 期里跑一遍，看最长能连中几期。<br>
<b>平均 10.1 期，最差的一组也有 7 期，最好的一组连中 17 期。</b>
</div>
<div class="note" style="margin-top:0">连中 12 期以上的一共有 <b style="color:#e8eaf0">176 组</b>。<br><br>意思是：你把 924 种六肖组合全发一遍，一定有一百多组能拿出"连中 12 期"的战绩。它们不需要任何方法，只是因为 924 个人里总有几个站在长连胜那一段。</div>
</div>

<div class="card">
<div class="ttl">二、一个人连发 20 期会怎样</div>
<table>
<tr><th class="l">结果</th><th>概率</th><th>1 万人里</th></tr>
<tr><td class="l">20 期全中</td><td>0.000095%（1/104.8 万）</td><td>0.01 人</td></tr>
<tr><td class="l">至少中 18 期</td><td>0.0201%</td><td>2.0 人</td></tr>
<tr><td class="l">至少中 17 期（错 3 期以内）</td><td>0.1288%（1/776）</td><td><b style="color:#ff6b7a">12.9 人</b></td></tr>
<tr><td class="l">至少中 15 期（错 5 期以内）</td><td>2.07%</td><td>207 人</td></tr>
</table>
<div class="note">六肖是 50% 覆盖，纯抛硬币。<br><br>1 万个人同时开号、各发 20 期，按概率会有 <b style="color:#e8eaf0">13 个人做到"20 期只错 3 期以内"</b>。这 13 个人就是你在群截图里看到的那 13 个。<br><br>他们不是找到了方法，是排到了队。</div>
</div>

<div class="card">
<div class="ttl">三、网上那些"很少错"是怎么做到的</div>
<ol>
<li><b>删错留对</b>。发十期中三期，把七期删掉，主页上剩下三期，写"近期三连中"。网页日期可改、截图可 PS、群消息可撤回。</li>
<li><b>广撒网分流</b>。10 个群发 10 种不同的六肖，开奖后只保留中的那个群，把其他群解散或改名。<b>同一时刻，10 个群里必有一个"百分百命中"。</b></li>
<li><b>偷换肖数</b>。嘴上说六肖，实际给八个十个，或者写"主六肖 + 防四肖"。中了算六肖的，不中算防的。</li>
<li><b>偷换"中"的定义</b>。"六肖中特"和"六肖含特码"是两回事；还有人把"平码里出现就算"也算进战绩。</li>
<li><b>事后补发</b>。开奖之后发一条"刚才忙没来得及发"的预测，时间戳倒填。</li>
</ol>
<div class="note">这五条不需要任何数学能力，只需要一个能删帖的账号。而真正有方法的人，反而不需要靠卖资料赚钱——自己下注的回报率高得多。<br><br>这句话是新华网和天津体彩的彩票科普里反复出现的那句：<b style="color:#e8eaf0">"如果真的能预测，他为什么不自己买，非要满世界找人卖给你？"</b></div>
</div>

<div class="card">
<div class="ttl">四、真有人准，怎么验证他</div>
<div class="big">
只有一个办法：<b>要他在开奖前、把接下来 20 期的六肖一次写死，公开留档。</b><br><br>
不是回顾截图，不是"近期战绩"，是往前看的 20 期，一次给完，不能改。<br><br>
按上面的表，纯随机有 0.1288% 的机会做到错 3 期以内。所以就算某个人 20 期只错 2 期，也只能说"他运气不错"，还不足以下结论。<br><br>
要真正排除运气，得看 100 期以上，而且要连续跟踪、逐期对账。真做到的人，赔率足够让他自己发财，不需要卖 388 的月卡。
</div>
</div>

<div class="src">资料：邯郸日报《没有精准，只有概率——拆解生肖预测的常见话术》《多维测评揭开网络神算的真相》、新华网《刷单做任务就能拿"中奖号码"？别天真了》、天津体彩《"不中包赔"的陷阱》</div>
</div></body></html>"""
open("为什么有人六肖很少错.html","w",encoding="utf-8").write(html)
print("ok",len(html))
