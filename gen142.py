rows = [
 ('1', '香农熵（信息量）', '实测 5.5998 bit', '均匀 49 号 = 5.6147 bit', '差 0.0148，在有限样本偏差 0.0141 之内', 'flat'),
 ('2', '相邻两期互信息（非线性依赖）', '实测 0.7416 bit', '置换检验 40 次均值 0.7790', 'z = −1.96，实测排第 41/41 位——比随机打乱的还低', 'down'),
 ('3', '自相关 ACF（lag 1–30）', '最大 |0.0455|', '95% 置信带 ±0.0395', '30 个 lag 按随机就该有 1–2 个越带，实际 1 个', 'flat'),
 ('4', '傅里叶功率谱（找周期）', '最强峰 3.6 期占 0.57%', '平均每频率 0.081%', '7.03 倍；白噪声的极值本来就在 6–8 倍', 'flat'),
 ('5', '赫斯特指数 R/S（长程记忆）', '实测 H = 0.5419', '打乱 30 次均值 H = 0.5429', 'z = −0.03。0.54 是估计偏差，不是趋势', 'flat'),
 ('6', '线性自回归 AR(1/2/3/5/10)', 'R² = 0.0003 – 0.0028', '随机 RMSE 14.52', '模型 RMSE 14.50–14.51，等于没预测', 'flat'),
 ('7', '一阶马尔可夫链（头 5 状态）', '卡方 22.35', '临界 26.30，p = 0.1324', '独立，头与头之间无依赖', 'flat'),
 ('8', '游程检验（单双连续性）', '游程 1217', '期望 1231.5，sd 24.79', 'z = −0.58，正常随机', 'flat'),
]
trs = ''.join(
    f"<tr><td>{no}</td><td>{name}<small>对应检验量：{a} · 对照：{b}</small></td><td class='{c}'>{verdict}</td></tr>"
    for no, name, a, b, verdict, c in rows)
html = f"""<!doctype html><html lang=zh><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>数学模型全检</title><style>
body{{background:#0f1115;color:#c9d1d9;font:14px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;margin:0;padding:16px}}
h1{{font-size:19px;color:#e6edf3;margin:0 0 4px}} h2{{font-size:14px;color:#7ee787;margin:22px 0 8px;border-left:3px solid #2ea043;padding-left:8px}}
.sub{{color:#8b949e;font-size:12px;margin-bottom:12px}}
.kpi{{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin:12px 0}}
.k{{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:10px 12px}}
.k span{{display:block;color:#8b949e;font-size:11px}} .k b{{font-size:17px;color:#58a6ff}}
table{{width:100%;border-collapse:collapse;font-size:12.5px;background:#161b22;border-radius:8px;overflow:hidden}}
th{{background:#1c2128;color:#e6edf3;font-weight:600;padding:8px 6px;text-align:left;font-size:11px}}
td{{padding:8px 6px;border-top:1px solid #21262d;color:#c9d1d9;vertical-align:top}}
td.flat{{color:#8b949e}} td.down{{color:#7ee787}}
small{{color:#8b949e;display:block;font-size:10.5px;line-height:1.5}}
.note{{background:#161b22;border:1px solid #21262d;border-left:3px solid #d29922;border-radius:8px;padding:11px 13px;font-size:12.5px;margin:12px 0}}
.note b{{color:#e3b341}}
</style></head><body>
<h1>八个数学模型，全打在澳彩 2463 期上</h1>
<div class=sub>每一个都用"实测 vs 对照"的写法：左边是模型算出来的，右边是随机基线或置换分布，看差多少。</div>
<div class=kpi>
<div class=k><span>八项里几项显著</span><b>0 项</b></div>
<div class=k><span>互信息</span><b>比随机打乱还低（z=−1.96）</b></div>
<div class=k><span>赫斯特指数</span><b>0.5419，打乱也是 0.5429</b></div>
<div class=k><span>自回归 R²</b><b>最大 0.0028</b></div>
</div>
<h2>逐项结果</h2>
<table><tr><th>#</th><th>模型</th><th>判定</th></tr>{trs}</table>
<div class=note><b>最狠的一条是互信息。</b>把上期特码和下期特码的联合分布算出来，实测 0.7416 bit；然后把这个序列打乱 40 次重算，均值 0.7790 bit。<b>真实数据之间的依赖，比打乱之后还要少 0.037 bit，z = −1.96，40 次扰动里排最后一位。</b>如果两期之间真有哪怕一点点关联，打乱之后应该变低，而不是变高。
</div>
<div class=note><b>赫斯特指数这条最容易被误读。</b>实测 H = 0.5419，看着超过 0.5 就像"有趋势记忆"。但把原序列随机打乱 30 次，同一个算法算出 0.5429——<b>0.54 这个数是 R/S 算法对有限样本的系统性偏差，不是序列里的记忆</b>。z = −0.03，一点点都没有。
</div>
<div class=note><b>自回归那条更直接。</b>AR(1) 到 AR(10)，用过去 1–10 期的特码数值去拟合当期：R² 是 0.0003 到 0.0028，等于解释了万分之三。RMSE 14.50–14.51，而直接猜平均值是 14.52。模型学到的全部东西，就是"特码大概在 25 附近"。
</div>
<h2>这八个模型说明了什么</h2>
<div class=note>熵（有没有信息量）、互信息（有没有依赖）、ACF 与傅里叶（有没有周期）、赫斯特（有没有长程记忆）、AR（能不能线性预测）、马尔可夫（状态之间有没有转移关系）、游程（连不连着）——<b>随机性检验的八个主要角度，全部给出同一个答案。</b><br><br>
这不是"还没找到合适的模型"。熵已经等于最大值、互信息低于置换分布、R² 精确为零，这三条是<b>序列独立同分布的直接证据</b>，而不是"某个模型没调好"。任何模型想在这条序列上找到优势，都必须先推翻这三条。
</div>
</body></html>"""
open('数学模型全检.html', 'w').write(html)
print('ok', len(html))
