kill = [(1,48,98.00,102.13,-4.13,-3104,-1.94),(2,47,95.81,100.00,-4.19,-3149,-1.97),
        (3,46,93.31,97.87,-4.56,-3429,-2.14),(4,45,91.31,95.74,-4.43,-3333,-2.08),
        (5,44,89.31,93.62,-4.30,-3237,-2.02),(7,42,85.31,89.36,-4.05,-3045,-1.90),
        (9,40,81.56,85.11,-3.54,-2665,-1.67)]
krows = ''.join(f"<tr><td>杀 {k} 码 · 押 {b} 码</td><td>{b}</td><td class='b'>{h:.2f}%</td><td>{be:.2f}%</td>"
                f"<td class='cold'>{d:+.2f}</td><td>{n}</td><td class='b cold'>{p:+.2f}</td></tr>"
                for k,b,h,be,d,n,p in kill)
th = [(49,'104.26%','必亏','全码都买，中了也只返 47'),(48,'102.13%','必亏','超过 100%，物理不可能'),
      (47,'100.00%','打平','要 100% 命中才刚好不亏'),(46,'97.87%','可能赚','至少要杀 3 个号'),
      (45,'95.74%','可能赚',''),(44,'93.62%','可能赚',''),(40,'85.11%','可能赚','')]
trows = ''.join(f"<tr><td class='b'>押 {k} 码</td><td class='b'>{be}</td><td>{v}</td><td>{note}</td></tr>" for k,be,v,note in th)
html = f"""<!doctype html><html lang=zh><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>排除法账本</title><style>
body{{background:#0f1115;color:#c9d1d9;font:14px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;margin:0;padding:16px}}
h1{{font-size:19px;color:#e6edf3;margin:0 0 4px}} h2{{font-size:14px;color:#7ee787;margin:22px 0 8px;border-left:3px solid #2ea043;padding-left:8px}}
.sub{{color:#8b949e;font-size:12px;margin-bottom:12px}}
.kpi{{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin:12px 0}}
.k{{background:#161b22;border:1px solid #21262d;border-radius:10px;padding:10px 12px}}
.k span{{display:block;color:#8b949e;font-size:11px}} .k b{{font-size:18px;color:#ff7b72}}
table{{width:100%;border-collapse:collapse;font-size:12px;background:#161b22;border-radius:8px;overflow:hidden;margin-bottom:8px}}
th{{background:#1c2128;color:#e6edf3;font-weight:600;padding:7px 5px;text-align:left;font-size:11px}}
td{{padding:5px 5px;border-top:1px solid #21262d;color:#c9d1d9}} td.b{{color:#e6edf3;font-weight:600}}
td.cold{{color:#ff7b72;font-weight:600}}
.note{{background:#161b22;border:1px solid #21262d;border-left:3px solid #d29922;border-radius:8px;padding:11px 13px;font-size:12.5px;margin:12px 0}}
.note b{{color:#e3b341}} .formula{{background:#0d1117;border:1px solid #30363d;border-radius:8px;padding:12px 14px;font-size:13px;color:#7ee787;margin:10px 0;text-align:center}}
</style></head><body>
<h1>"排除一个号"这笔账：预算一下就知道不行</h1>
<div class=sub>47 倍赔率（中一注返 47，含本金）。押 K 码，保本线 = K ÷ 47。实测为 walk-forward 1600 期，每期杀掉当期 CR 最低的 N 个号、押剩下全部。</div>
<div class=kpi>
<div class=k><span>杀 1 码押 48 码</span><b>每期 −1.94 注 · 月 −58</b></div>
<div class=k><span>保本线</span><b>102.13%（不可能达到）</b></div>
<div class=k><span>实测命中</b><b>98.00%</b></div>
<div class=k><span>lag18 那号出现率</b><b>2.78% > 2.04%，杀它正好杀错</b></div>
</div>
<h2>一、先把保本线摆出来</h2>
<div class=formula>押 K 个码，要盈利，命中率必须 > K / 47</div>
<table><tr><th>买多少码</th><th>保本线</th><th>能不能做</th><th>说明</th></tr>{trows}</table>
<div class=note><b>关键就在 48 这个数上。</b>杀 1 个号 = 买 48 个号，保本线 48÷47 = <b>102.13%</b>。命中率最高就是 100%，<b>物理上够不着</b>。所以这个打法不是"命中率低了一点"，是<b>结构性每期亏 1.94 注</b>，一期不落，一个月 58 注。
</div>
<h2>二、实测：杀掉 CR 最低的号，押剩下全部</h2>
<table><tr><th>方案</th><th>均码</th><th>命中</th><th>保本线</th><th>差</th><th>净(注)</th><th>每期</th></tr>{krows}</table>
<div class=sub>七种杀法全部亏 1.67–2.14 注一期。杀得越多亏得越少，但一直是负的。对照：不杀、直接押全 49 码，命中 100%，每期 −2.00——<b>这就是"全买"的下场</b>。</div>
<h2>三、为什么杀号反而更亏</h2>
<div class=note>杀 1 码押 48 码，命中 98.00%，意思是那 2% 正好是被杀的那个号开出来了。<br>
被杀的那些号，是"当期 CR 最低"的码，它们本来就只占 1/49 = 2.04%，而实测它们开出的概率是 <b>2.00%</b>——几乎一样。也就是说<b>这套杀号没有任何识别能力</b>，杀掉的和没杀掉的一样爱开。<br>
更糟的是 lag18 那个号：它实测出现率 <b>2.78%</b>，比随机 2.04% 高出三分之一。它是"更爱出现"的号，拿它来排除，等于专门把最该留的号切掉。
</div>
<h2>四、换个赔率口径也一样</h2>
<div class=note>如果盘口写的是"中一注净赚 47"（返 48），那么押 48 码保本线就变成 48÷48 = 100%，<b>刚好打平，一分不赚</b>；押 47 码才留出 2% 空间。<br>
两种口径都不是"排除 1 个号就能赚"：含本口径每期亏 1.94，净赔口径正好打平。要留出空间，<b>最少得一次杀掉 3 个号（押 46 码，保本 97.87%）</b>，而实测杀 3 码只有 93.31% 命中——离保本还差 4.56 个点。
</div>
</body></html>"""
open('排除法账本.html', 'w').write(html)
print('ok', len(html))
