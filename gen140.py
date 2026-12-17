import json, math
ao = json.load(open('ao_draws.json'))
N = len(ao); S = [d['sp'] for d in ao]
steps = [(3,'π 取整 = 3',2.03,5.56),(1,'绕 1 格',1.67,5.16),(2,'绕 2 格',1.42,5.12),(4,'绕 4 格',2.11,6.05),
         (19,'黄金角 137.5° ≈ 18.7 格',1.79,5.65),(16,'49 ÷ π = 15.6 ≈ 16 格',2.07,6.95),(49,'整圈 49 格 = 原地',2.07,5.52)]
srows = ''.join(f"<tr><td>{n}</td><td>{s}</td><td class='b'>{h:.2f}%</td><td>2.04%</td><td>{a:.2f}%</td><td>6.12%</td></tr>"
                for s,n,h,a in steps)
lags = [(65,+2.61,2.79,2398),(18,+2.59,2.78,2445),(19,+2.16,2.66,2444),(11,+1.85,2.57,2452),
        (83,+1.80,2.56,2380),(38,+1.80,2.56,2425),(35,+1.64,2.51,2428)]
lrows = ''.join(f"<tr><td>lag {l}</td><td class='b'>{p:.2f}%</td><td>2.04%</td><td class='b'>{z:+.2f}</td><td>{n}</td></tr>"
                for l,z,p,n in lags)
half = [(18,1.88,1.78),(19,2.29,0.78),(65,3.15,0.58),(11,1.44,1.18)]
hrows = ''.join(f"<tr><td>lag {l}</td><td class='b'>{a:+.2f}</td><td class='b'>{b:+.2f}</td><td>{'两半同向' if a>0 and b>0 else '一半显一半散'}</td></tr>"
                for l,a,b in half)
bet = [('押 lag18 那 1 个号',1.0,2.78,2.13,173,0.31),
       ('押 lag18 号 ±1（3 码）',2.9,6.30,6.27,102,0.01),
       ('押 lag18 ±1±2（5 码）',4.9,10.81,10.33,70,0.22),
       ('押 lag11/18/19 各±1（9 码）',8.3,18.26,17.75,31,0.24),
       ('押 lag18 ±1 + lag65 ±1（6 码）',5.7,13.06,12.17,84,0.42)]
brows = ''.join(f"<tr><td>{a}</td><td>{b}</td><td class='b'>{c:.2f}%</td><td>{d:.2f}%</td><td>{e}</td><td class='b'>{f:+.2f}</td></tr>"
                for a,b,c,d,e,f in bet)
html = f"""<!doctype html><html lang=zh><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>圆周模型</title><style>
body{{background:#0f1115;color:#c9d1d9;font:14px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;margin:0;padding:16px}}
h1{{font-size:19px;color:#e6edf3;margin:0 0 4px}} h2{{font-size:14px;color:#7ee787;margin:22px 0 8px;border-left:3px solid #2ea043;padding-left:8px}}
.sub{{color:#8b949e;font-size:12px;margin-bottom:12px}}
table{{width:100%;border-collapse:collapse;font-size:12px;background:#161b22;border-radius:8px;overflow:hidden;margin-bottom:6px}}
th{{background:#1c2128;color:#e6edf3;font-weight:600;padding:7px 4px;text-align:left;font-size:11px}}
td{{padding:5px 4px;border-top:1px solid #21262d;color:#c9d1d9;vertical-align:top}} td.b{{color:#e6edf3;font-weight:600}}
.note{{background:#161b22;border:1px solid #21262d;border-left:3px solid #d29922;border-radius:8px;padding:11px 13px;font-size:12.5px;margin:12px 0}}
.note b{{color:#e3b341}}
.formula{{background:#0d1117;border:1px solid #30363d;border-radius:8px;padding:12px 14px;font-size:13px;color:#7ee787;margin:10px 0;text-align:center}}
</style></head><body>
<h1>圆周模型：把 49 个号排成一个圆，看它转一圈落在哪</h1>
<div class=sub>落点算法：(上期特码 − 1 + 步长) mod 49 + 1。步长可以是 3（π 取整）、3.14 累积、π 的小数位、黄金角、整圈。数据：澳彩 2462 期。</div>
<h2>一、先讲一件数学上的事</h2>
<div class=note>如果上期特码是均匀落在 49 个格子上，那么"走固定 s 格"之后的落点也必然均匀——因为把 49 个均匀分布的点整体平移 s 格，还是那 49 个点，一个不多一个不少。<br><br>
所以<b>任何固定步长的圆周模型，落点命中率在数学上只能等于 2.04%</b>，跟用哪个数字当步长、跟 π 有没有关系，完全无关。这不是数据没找到规律，是这个模型本身的定义决定的。下面是实测，验证这句话。
</div>
<h2>二、七个步长实测</h2>
<table><tr><th>步长</th><th>格</th><th>落点命中</th><th>理论</th><th>±1 邻域</th><th>理论</th></tr>{srows}</table>
<div class=sub>π 取整 3 格：2.03%。黄金角 19 格：1.79%。49÷π 的 16 格：2.07%。整圈 49 格（等于押上期同一个号）：2.07%。全部贴着 2.04%。±1 邻域也全部贴着 6.12%。</div>
<h2>三、变步长：用 π 的小数位（3,1,4,1,5,9,2,6,5,3…）当每期步长</h2>
<div class=note>落点命中 <b>1.87%</b>（理论 2.04%），±1 邻域 <b>6.01%</b>（理论 6.12%）。变步长不能让落点偏离均匀——只要步长序列和开奖无关，落点还是均匀的。<br>
每期累加 3.14 格：2.03%。累加 6.28：1.54%。累加 9.42：1.83%。累加 12.56：2.56%（这一格偏高，但 n=2462，σ=0.29，2.56% 只有 +1.8σ，多重比较里正常）。</div>
<h2>四、换成"跑圆"的思路：多少期转回来一次</h2>
<div class=sub>这里不用步长，直接问：本期特码 = 前 lag 期的特码 的概率，lag 从 1 扫到 98。理论 2.04%，98 次比较要 z>3 才算真周期。</div>
<table><tr><th>lag</th><th>命中</th><th>理论</th><th>z</th><th>样本</th></tr>{lrows}</table>
<div class=sub>98 个 lag 里最高的 z 只有 <b>+2.61</b>。98 次比较按随机就该冒出 1 个 2.6 左右的峰，所以这个高度还不够。</div>
<h2>五、唯一值得记一笔的：lag 18</h2>
<table><tr><th>lag</th><th>前半 z</th><th>后半 z</th><th>长相</th></tr>{hrows}</table>
<div class=note>lag 65 前半 +3.15、后半 +0.58，lag 19 前半 +2.29、后半 +0.78——这两条是"一半显一半散"的典型噪声。只有 <b>lag 18 两半都在 +1.8</b>，是 98 个 lag 里唯一同向的。但它只有 1 个号，押下去是这样：
</div>
<table><tr><th>打法</th><th>均码</th><th>命中</th><th>保本</th><th>最长连错</th><th>每期净</th></tr>{brows}</table>
<div class=note><b>押 lag18 那 1 个号：命中 2.78% 对保本 2.13%，每期 +0.31 注——但最长连错 173 期。</b>一年按 365 期算，你要连续两百天不中才有一次中。±1 摊到 3 码就彻底归零（+0.01）。这个"周期"即使真存在，也换不成能下注的东西，因为它的信息量只够指一个号。
</div>
</body></html>"""
open('圆周模型检验.html', 'w').write(html)
print('ok', len(html))
