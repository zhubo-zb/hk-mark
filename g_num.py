# -*- coding: utf-8 -*-
import json
d=json.load(open('num_final.json'))
ORDER=d['order']; codes=d['codes']; ens=d['ens']; scores=d['scores']; zs=d['zsum49']
IM=json.load(open('num_next.json'))['imp']

CSS = """
:root{--bg:#0b0a10;--card:#15131e;--bd:#241f30;--gold:#e0b341;--pur:#8b7ef0;--grn:#58d68d;--red:#ff6b7a;--ink:#e7e3f2;--dim:#8f87a8}
*{margin:0;padding:0;box-sizing:border-box}
body{background:var(--bg);color:var(--ink);font:14px/1.6 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:16px 14px 40px}
h1{font-size:19px;letter-spacing:.5px}
.sub{color:var(--dim);font-size:11.5px;margin-top:4px}
.card{background:var(--card);border:1px solid var(--bd);border-radius:14px;padding:14px;margin-top:14px}
.ttl{font-size:12px;color:var(--dim);letter-spacing:1px;margin-bottom:10px}
.big{display:flex;align-items:baseline;gap:10px}
.big b{font-size:44px;color:var(--gold);line-height:1;font-weight:700;letter-spacing:2px}
.big span{font-size:12px;color:var(--dim)}
.nums{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px}
.nums i{display:inline-block;background:#241d2e;border:1px solid #33293f;border-radius:8px;padding:5px 9px;font-size:15px;font-weight:700;font-style:normal;color:#ffe6a8;white-space:nowrap}
.row{display:flex;align-items:center;gap:8px;margin:7px 0;font-size:12.5px}
.row .z{width:26px;color:var(--gold);font-weight:700}
.row .bar{flex:1;height:14px;background:#100e18;border-radius:7px;overflow:hidden}
.row .bar i{display:block;height:100%;border-radius:7px;background:linear-gradient(90deg,#5a4ea8,#8b7ef0)}
.row .p{width:52px;text-align:right;color:var(--dim);font-variant-numeric:tabular-nums}
.hi .bar i{background:linear-gradient(90deg,#a8811f,#e0b341)}
.hi .z{color:#ffd76a}
table{width:100%;border-collapse:collapse;font-size:11.5px}
th,td{padding:6px 4px;text-align:center;border-bottom:1px solid #201c2b}
th{color:var(--dim);font-weight:500;font-size:10.5px}
td.l{text-align:left}
.pos{color:var(--grn)} .neg{color:var(--red)}
.note{color:var(--dim);font-size:11.5px;margin-top:8px;line-height:1.75}
.kv{display:flex;justify-content:space-between;gap:12px;font-size:12.5px;padding:5px 0;border-bottom:1px dashed #201c2b}
.kv span{flex:0 1 auto}
.kv b{color:#ffd76a;font-variant-numeric:tabular-nums;text-align:right;white-space:nowrap}
.tag{display:inline-block;font-size:10px;padding:1px 6px;border-radius:5px;background:#1e3a29;color:var(--grn);margin-left:6px}
.tag.r{background:#3a1e24;color:var(--red)}
.imp{display:flex;gap:6px;align-items:center;margin:5px 0;font-size:11.5px}
.imp .n{width:96px;color:var(--dim)}
.imp .b{flex:1;height:9px;background:#100e18;border-radius:5px;overflow:hidden}
.imp .b i{display:block;height:100%;background:#3f3560}
"""

def bars():
    out=[]
    o=sorted(range(12),key=lambda i:-ens[i])
    for i in o:
        nm=ORDER[i]; nc=len(codes[nm])
        cls='hi' if i==o[0] else ''
        out.append('<div class="row %s"><span class="z">%s</span><div class="bar"><i style="width:%.1f%%"></i></div><span class="p">%.2f%%</span></div>'
                   %(cls,nm,(ens[i]-0.06)/0.05*100 if ens[i]>0.06 else 0,100*ens[i]))
    return ''.join(out)

def imp():
    out=[]
    for k,v in sorted(IM.items(),key=lambda x:-x[1]):
        out.append('<div class="imp"><span class="n">%s</span><div class="b"><i style="width:%.0f%%"></i></div><span class="p" style="width:38px;text-align:right;color:#8f87a8">%.2f</span></div>'%(k,v/0.375*100,v))
    return ''.join(out)

main=d['codes']['狗']
BODY=f"""
<h1>数字模型 · 单肖实测</h1>
<div class="sub">2461 期全量（2020-03-07 ~ 2026-12-12）| 12 项数值特征 + 49 号空间 | 逐期只押 1 肖</div>

<div class="card" style="border-color:#4a3a12;background:linear-gradient(160deg,#1d1710,#15131e)">
<div class="ttl">第 347 期 · 2026-12-13 21:32 · 模型定稿</div>
<div class="big"><b>狗</b><span>4 码 / 合成概率 9.02%</span></div>
<div class="nums">{''.join('<i>%02d</i>'%x for x in main)}</div>
<div class="note">上期 346 期开 <b style="color:#ffd76a">18 牛</b>。备选：羊（12 24 36 48，8.85%）、猴（11 23 35 47，8.77%）。</div>
</div>

<div class="card">
<div class="ttl">12 肖合成打分（LR + GBDT + 49 号汇总，等权）</div>
{bars()}
<div class="note">头名与第四名只差 0.4 个点 —— 分数几乎拉不开，这本身就是模型信号弱的表现。</div>
</div>

<div class="card">
<div class="ttl">样本外检验 · 训练 30–1487 期 / 测试 1488–2460 期（973 期）</div>
<table>
<tr><th class="l">特征组</th><th>模型</th><th>命中</th><th>应有</th><th>z</th><th>每元</th></tr>
<tr><td class="l">纯号码空间</td><td>LR</td><td>9.35%</td><td>8.58%</td><td class="pos">+0.86</td><td class="pos">+1.17%</td></tr>
<tr><td class="l">纯号码空间</td><td>GBDT</td><td>9.76%</td><td>9.31%</td><td class="pos">+0.49</td><td class="neg">−1.90%</td></tr>
<tr><td class="l">生肖周期量</td><td>LR</td><td>9.25%</td><td>8.31%</td><td class="pos">+1.07</td><td class="pos">+3.77%</td></tr>
<tr><td class="l">生肖周期量</td><td>GBDT</td><td>8.53%</td><td>8.32%</td><td class="pos">+0.24</td><td class="neg">−4.03%</td></tr>
<tr><td class="l">全部合并</td><td>LR</td><td>9.56%</td><td>8.40%</td><td class="pos">+1.30</td><td class="pos">+5.19%</td></tr>
<tr><td class="l">全部合并</td><td>GBDT</td><td>10.48%</td><td>9.37%</td><td class="pos">+1.19</td><td class="pos">+5.66%</td></tr>
</table>
<div class="note">"应有"= 按模型实际所选生肖的码数算的基准命中（4 码 8.16%、马 5 码 10.20%）。GBDT 那 10.48% 里有一大截是它爱挑 5 码的马，扣掉后只剩 +1.19 个点。</div>
</div>

<div class="card">
<div class="ttl">真实走查 · 每 50 期用当时全部历史重训（759–2460 期，1702 期）</div>
<table>
<tr><th class="l">模型</th><th>命中</th><th>应有</th><th>z</th><th>每元</th></tr>
<tr><td class="l">LR 逻辑回归</td><td>9.40%</td><td>8.35%</td><td class="pos">+1.57</td><td class="pos">+5.68%</td></tr>
<tr><td class="l">GBDT 梯度提升</td><td>9.05%</td><td>9.10%</td><td class="neg">−0.07</td><td class="neg">−7.16%</td></tr>
</table>
<div class="kv"><span>随机挑肖 200 次 · 中位</span><b>8.75%</b></div>
<div class="kv"><span>随机挑肖 · 95% 分位</span><b>9.87%</b></div>
<div class="kv"><span>随机挑肖 · 最好的一次</span><b>10.69%</b></div>
<div class="kv"><span>LR 走查命中落在随机第</span><b>81 百分位</b></div>
<div class="kv"><span>GBDT 走查命中落在随机第</span><b>62 百分位</b></div>
<div class="note">GBDT 分段：759-1099 7.04% / 1100-1499 10.25% / 1500-1899 9.75% / 1900-2199 8.00% / 2200-2460 9.96%，来回摆，没有稳定段。</div>
</div>

<div class="card">
<div class="ttl">另一条路：49 个号直接建模，再折回生肖</div>
<div class="kv"><span>单号取肖命中</span><b>9.45% / 8.33% / z+1.26</b></div>
<div class="kv"><span>12 肖汇总取最大</span><b>11.09% / 10.20% / z+0.92</b></div>
<div class="kv"><span>最高分单号 · 前五</span><b>04 12 44 33 24</b></div>
<div class="note">第二个 11.09% 同样是码数错觉：它几乎总选马，基准就是 10.20%。扣掉后只剩 +0.89 点。</div>
</div>

<div class="card">
<div class="ttl">GBDT 12 项特征重要度</div>
{imp()}
<div class="note">模型自己给出的答案：吃重的是"指数衰减热度"和"一阶转移概率"——即最近谁热、上期出谁之后谁跟。这两个恰好是这类序列里最不可靠的两类信号。</div>
</div>

<div class="card">
<div class="ttl">结论</div>
<div class="note">数字模型跑得出来，代码、走查、随机对照都做了。最好的一个（LR 全套特征）走查 9.40%，比按码数算的 8.35% 高 1.05 个点，z = +1.57；但随机挑 200 次里有 19% 能比它更好，够不上可用。<br><br>
所以这一期给的是<b style="color:#ffd76a">狗 09 21 33 45</b>，属于"模型排序第一"，不是"模型找到了规律"。真要按规律下注，这套东西目前还撑不起来；要继续往上做，得换特征方向——现有 12 项已被证明到顶。</div>
</div>
"""

HTML = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>数字模型单肖</title><style>{CSS}</style></head><body>{BODY}</body></html>"""
open('数字模型单肖347.html','w',encoding='utf-8').write(HTML)
print('ok', len(HTML))
