# -*- coding: utf-8 -*-
import json
r=json.load(open("inv_res.json"))
GREEN="#58d68d"; RED="#ff6b7a"; GOLD="#e0b341"
def roi(k,c): return r[k]["rate"]-c/46*100
CSS="""
*{margin:0;padding:0;box-sizing:border-box}
body{background:#0b0a10;color:#e8e4f0;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;-webkit-font-smoothing:antialiased;line-height:1.55;padding:14px 12px 40px}
.wrap{max-width:390px;margin:0 auto}
h1{font-size:20px;margin-bottom:6px}
.sub{font-size:11.5px;color:#8b85a0;margin-bottom:14px;line-height:1.7}
.card{background:#15131e;border:1px solid #241f33;border-radius:14px;padding:14px;margin-bottom:12px}
.card h2{font-size:13.5px;color:#c9c2dd;font-weight:600;margin-bottom:10px}
.lead{background:linear-gradient(135deg,#1a1430,#171326);border:1px solid #33285a;border-radius:14px;padding:14px;margin-bottom:12px}
.lead p{font-size:12.5px;color:#cfc9df;line-height:1.85}
.lead b{color:#f0d27a}
.g{color:#58d68d}.r{color:#ff6b7a}.y{color:#e0b341}
table{width:100%;border-collapse:collapse;font-size:11.5px;font-variant-numeric:tabular-nums}
th{color:#7d7690;font-weight:500;font-size:10px;text-align:right;padding:6px 2px;border-bottom:1px solid #241f33}
th:first-child,td:first-child{text-align:left}
td{padding:6px 2px;text-align:right;border-bottom:1px solid #1a1726;color:#cfc9df}
td:first-child{color:#e8e4f0}
.note{font-size:11px;color:#7d7690;margin-top:9px;line-height:1.75}
.fx{background:#12101c;border:1px dashed #332a4d;border-radius:10px;padding:10px;font-size:12px;color:#c9c2dd;font-family:ui-monospace,Menlo,monospace;margin:6px 0;line-height:1.8}
.hl{color:#ff9d6e;font-weight:700}
.mini{display:flex;gap:8px;margin-top:10px}
.mini>div{flex:1;background:#1b1830;border:1px solid #2a2440;border-radius:10px;padding:10px 6px;text-align:center}
.mini .v{font-size:19px;font-weight:700;font-variant-numeric:tabular-nums}
.mini .l{font-size:9.5px;color:#8b85a0;margin-top:2px}
"""
def tr(name,k,c,cls=""):
    v=r[k]; rr=v["rate"]-c/46*100
    return '<tr><td>%s</td><td>%d</td><td>%.2f%%</td><td class="%s">%+.2f</td></tr>' % (name,c,v["rate"],"g" if rr>=0 else "r",rr)

A='<tr><th>池</th><th>码</th><th>命中</th><th>每元</th></tr>'
rows1=A+tr("Codex 选 → 买这 13 码","LOT13",13)+tr("反过来：买其余 36 码","INV36_LOT",36)
rows1+=tr("Delta 选 → 买这 13 码","DLT13",13)+tr("反过来：买其余 36 码","INV36_DLT",36)
rows1+=tr("Mandel 等距 13 码","MND13",13)+tr("反过来：买其余 36 码","INV36_MND",36)
rows2=A+tr("三肖 13 码","SX13",13)+tr("Codex 13 码","LOT13",13)+tr("Delta 13 码","DLT13",13)+tr("反 Codex 池里再挑 13 码","INV13_HOT",13)
rows3=A+tr("近 10 期最热 13 码","HOT10",13)+tr("近 30 期最热 13 码","HOT30",13)+tr("遗漏最久 13 码","COLD13",13)+tr("三肖 13 码","SX13",13)
HTML='<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>反过来做</title><style>'+CSS+'</style></head><body><div class="wrap">'
HTML+='<h1>反过来做，会怎样</h1><div class="sub">澳彩 2248 期 · 把三个公式的选号整块排除，买剩下的 36 码<br>再与同样 13 码成本的"反向挑选"作对照</div>'
HTML+='<div class="lead"><p>命中率从 27% 直接跳到 <b>73%</b>，但押注从 13 码变成 36 码，每元从 −0.6% 掉到 <span class="hl">−5.0%</span>。<br>反向没有创造任何信息，它只是把<b>命中率和错误率对调</b>——中得更多，也付得更多，而且付得更狠。</p></div>'
HTML+='<div class="mini"><div><div class="v y">27%</div><div class="l">正向命中</div></div><div><div class="v g">73%</div><div class="l">反向命中</div></div><div><div class="v r">−5.0%</div><div class="l">反向每元</div></div></div>'
HTML+='<div class="card" style="margin-top:12px"><h2>正着买 vs 反着买</h2><table>'+rows1+'</table>'
HTML+='<div class="note">补集的命中率严格等于 100% 减去原池命中率（72.51 = 100 − 27.49），一期不差。多覆盖 23 个码，平衡线从 28.26% 抬到 78.26%，而命中只有 73% —— 缺口反而从 0.6 点扩大到 5 点。</div></div>'
HTML+='<div class="card"><h2>反过来还是只买 13 码呢</h2><table>'+rows2+'</table>'
HTML+='<div class="note">从 Codex 排除掉的那 36 码里再挑 13 个（按近 10 期最热挑），命中 27.94%，几乎回到起点。这说明决定命中率的不是"正着还是反着"，是<b style="color:#e8e4f0">你手里有几个码</b>。</div></div>'
HTML+='<div class="card"><h2>顺着"反向"思路：追热还是追冷</h2><table>'+rows3+'</table>'
HTML+='<div class="note">近 10 期最热的 13 码只有 25.44%，是全部实验里最差的一档——热手谬误在澳彩上被反向验证得很干净。真正"反着热"的做法是买最冷的 13 码，27.27%，也只跟公式打平。</div></div>'
HTML+='<div class="card"><h2>反向能不能回本的临界点</h2>'
HTML+='<div class="fx">反池每元 = 21.74% − 原池命中率<div style="color:#7d7690;font-size:10.5px;margin-top:2px">（36 码的平衡线 78.26%，补集命中 = 100 − 原命中）</div></div>'
HTML+='<div class="note" style="margin-top:0">要让反向赚钱，原池的命中率必须<b style="color:#e8e4f0">低于 21.74%</b>，也就是比随机差 4.8 个点以上。三个公式里最差的 Delta 也有 25.40%，离这条线还差 3.7 点。真出现 18% 命中率的池，反着买确实能赚 3.7%，但 2248 期里没有这样的池。</div>'
HTML+='<div class="note">换句话说：反向的收益上限 = 原公式的低效程度。公式只比随机差 1 点，反过来最多也只能捞回 1 点，捞不回 1:46 里那 6.12% 的抽水。</div></div>'
HTML+='<div class="card"><h2>一句话</h2><div class="note" style="font-size:11.5px;color:#b8b1cc">正着买错 72%，反着买错 27%，但反着买每期要多押 23 个码，钱是正的 2.77 倍。错的次数少了，亏的额度大了，账还是同一个账。</div></div>'
HTML+='</div></body></html>'
open("反过来做.html","w",encoding="utf-8").write(HTML)
print("ok",len(HTML))
