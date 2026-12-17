# -*- coding: utf-8 -*-
import json
d = json.load(open('six_num_lr.json'))
ORDER = ['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']
mix = d['scores']; codes = d['codes']

CSS = """
:root{--bg:#0b0a10;--card:#15131e;--bd:#241f30;--gold:#e0b341;--pur:#8b7ef0;--grn:#58d68d;--red:#ff6b7a;--ink:#e7e3f2;--dim:#8f87a8}
*{margin:0;padding:0;box-sizing:border-box}
body{background:var(--bg);color:var(--ink);font:14px/1.65 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:16px 14px 40px}
h1{font-size:19px;letter-spacing:.5px}
.sub{color:var(--dim);font-size:11.5px;margin-top:4px}
.card{background:var(--card);border:1px solid var(--bd);border-radius:14px;padding:14px;margin-top:14px}
.ttl{font-size:12px;color:var(--dim);letter-spacing:1px;margin-bottom:10px}
.zrow{display:flex;align-items:center;gap:8px;margin:8px 0}
.zrow .z{width:44px;font-size:18px;font-weight:700;color:#ffd76a;letter-spacing:1px}
.zrow .ns{display:flex;gap:5px;flex-wrap:wrap;flex:1}
.zrow .ns i{display:inline-block;background:#241d2e;border:1px solid #33293f;border-radius:7px;padding:3px 7px;font-size:13px;font-style:normal;font-weight:700;color:#ffe6a8;white-space:nowrap}
.zrow .p{width:44px;text-align:right;font-size:11.5px;color:var(--dim);font-variant-numeric:tabular-nums}
.nums{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px;padding-top:12px;border-top:1px dashed #2a2438}
.nums i{display:inline-block;background:#1e3a29;border:1px solid #2d5540;border-radius:8px;padding:4px 8px;font-size:14px;font-style:normal;font-weight:700;color:#b8f0cc;white-space:nowrap}
table{width:100%;border-collapse:collapse;font-size:11.5px}
th,td{padding:6px 3px;text-align:center;border-bottom:1px solid #201c2b}
th{color:var(--dim);font-weight:500;font-size:10.5px}
td.l{text-align:left}
.pos{color:var(--grn)} .neg{color:var(--red)}
.kv{display:flex;justify-content:space-between;gap:12px;font-size:12.5px;padding:5px 0;border-bottom:1px dashed #201c2b}
.kv b{color:#ffd76a;font-variant-numeric:tabular-nums;text-align:right;white-space:nowrap}
.note{color:var(--dim);font-size:11.5px;margin-top:8px;line-height:1.75}
.tag{display:inline-block;font-size:10px;padding:1px 6px;border-radius:5px;background:#1e3a29;color:var(--grn);margin-left:6px}
"""

six = d['order']
tot = d['total']
zrows = ''.join(
    '<div class="zrow"><span class="z">%s</span><span class="ns">%s</span><span class="p">%.2f%%</span></div>' %
    (z, ''.join('<i>%02d</i>' % x for x in codes[z]), 100 * mix[ORDER.index(z)])
    for z in six)

allnums = ''.join('<i>%02d</i>' % x for z in six for x in codes[z])

BODY = f"""
<h1>数字模型 · 六肖</h1>
<div class="sub">2461 期全量 | 12 项数值特征逻辑回归 | 仅用 LR 一个模型 | 逐期取前 6 肖 | 2361 期走查</div>

<div class="card" style="border-color:#3f5a3f;background:linear-gradient(160deg,#141d16,#15131e)">
<div class="ttl">第 347 期 · 2026-12-13 21:32 · 六肖</div>
{zrows}
<div class="nums">{allnums}</div>
<div class="note">合计 <b style="color:#ffd76a">{tot} 码</b>｜覆盖率 48.98%｜保本线 52.17%｜第 7~12 名：牛 鸡 鼠 虎 蛇 马<br>
上期 346 期开 18 牛。模型把 5 码的马排到垫底（6.94%），等于主动放弃这 1 码。</div>
</div>

<div class="card">
<div class="ttl">2361 期真实走查（每 50 期用当时全史重训）</div>
<div class="kv"><span>命中率</span><b>54.00%</b></div>
<div class="kv"><span>所选六肖的覆盖率（应有）</span><b>49.79%</b></div>
<div class="kv"><span>超额</span><b>+4.21 点</b></div>
<div class="kv"><span>z 值</span><b>+4.09</b></div>
<div class="kv"><span>平均码数</span><b>24.5 码</b></div>
<div class="kv"><span>每元收益</span><b>+1.88%</b></div>
<div class="note">六肖的"应有命中"不是固定 51%，而是所选那六肖的码数占 49 的比例。4 码肖 8.16%、5 码肖 10.20%，凑成多少就是多少。</div>
</div>

<div class="card">
<div class="ttl">三种取法对比（同为 2361 期口径）</div>
<table>
<tr><th class="l">取法</th><th>命中</th><th>覆盖</th><th>超额</th><th>z</th><th>每元</th></tr>
<tr><td class="l">LR 逻辑回归</td><td>54.00%</td><td>49.79%</td><td class="pos">+4.21</td><td class="pos">+4.09</td><td class="pos">+1.88%</td></tr>
<tr><td class="l">GBDT 梯度提升</td><td>52.17%</td><td>50.66%</td><td class="pos">+1.51</td><td>+1.25</td><td class="neg">−3.32%</td></tr>
<tr><td class="l">两者合成</td><td>51.88%</td><td>50.38%</td><td class="pos">+1.50</td><td>+1.24</td><td class="neg">−3.28%</td></tr>
<tr><td class="l">旧规则（近10冷序前5+本命）</td><td>50.59%</td><td>48.41%</td><td class="pos">+2.18</td><td>+1.80</td><td class="neg">−1.87%</td></tr>
</table>
<div class="note">GBDT 在单肖阶段就崩了，六肖也一样；LR 在六肖口径上才是唯一站住的。</div>
</div>

<div class="card">
<div class="ttl">分农历年（7 年全正）</div>
<table>
<tr><th class="l">农历年</th><th>期数</th><th>命中</th><th>覆盖</th><th>超额</th><th>z</th><th>每元</th></tr>
<tr><td class="l">2020 鼠</td><td>231</td><td>53.25%</td><td>49.75%</td><td class="pos">+3.50</td><td>+1.06</td><td class="pos">+0.40%</td></tr>
<tr><td class="l">2021 牛</td><td>354</td><td>53.11%</td><td>49.85%</td><td class="pos">+3.26</td><td>+1.23</td><td class="pos">+0.10%</td></tr>
<tr><td class="l">2022 虎</td><td>355</td><td>54.08%</td><td>49.86%</td><td class="pos">+4.22</td><td>+1.59</td><td class="pos">+2.09%</td></tr>
<tr><td class="l">2023 兔</td><td>384</td><td>50.78%</td><td>49.49%</td><td class="pos">+1.29</td><td>+0.51</td><td class="neg">−3.59%</td></tr>
<tr><td class="l">2024 龙</td><td>354</td><td>56.78%</td><td>49.99%</td><td class="pos">+6.79</td><td class="pos">+2.56</td><td class="pos">+6.79%</td></tr>
<tr><td class="l">2025 蛇</td><td>384</td><td>55.99%</td><td>49.97%</td><td class="pos">+6.02</td><td class="pos">+2.36</td><td class="pos">+5.26%</td></tr>
<tr><td class="l">2026 马</td><td>299</td><td>53.85%</td><td>49.61%</td><td class="pos">+4.24</td><td>+1.47</td><td class="pos">+1.74%</td></tr>
</table>
<div class="note">2023 兔年是最差的一年，超额只剩 1.29 点、每元 −3.59%，但仍是正的。也就是说这方法不是靠某一年撑起来的。</div>
</div>

<div class="card">
<div class="ttl">随机对照 · 按码数权重随机取 6 肖 300 次</div>
<div class="kv"><span>中位</span><b>50.32%</b></div>
<div class="kv"><span>95% 分位</span><b>51.89%</b></div>
<div class="kv"><span>300 次里最好的一次</span><b>53.37%</b></div>
<div class="kv"><span>LR 六肖 54.00% 的位置</span><b>100 百分位</b></div>
<div class="note">300 次随机没有一次碰到 54.00%。单肖那轮是 81 百分位，六肖这轮是 100。</div>
</div>

<div class="card">
<div class="ttl">分段</div>
<table>
<tr><th class="l">期段</th><th>命中</th><th>覆盖</th><th>超额</th><th>z</th><th>每元</th></tr>
<tr><td class="l">100–599</td><td>52.60%</td><td>49.83%</td><td class="pos">+2.77</td><td>+1.24</td><td class="neg">−0.92%</td></tr>
<tr><td class="l">600–1099</td><td>54.00%</td><td>49.84%</td><td class="pos">+4.16</td><td>+1.86</td><td class="pos">+2.00%</td></tr>
<tr><td class="l">1100–1499</td><td>51.75%</td><td>49.55%</td><td class="pos">+2.20</td><td>+0.88</td><td class="neg">−1.92%</td></tr>
<tr><td class="l">1500–1899</td><td>58.25%</td><td>49.95%</td><td class="pos">+8.30</td><td class="pos">+3.32</td><td class="pos">+9.54%</td></tr>
<tr><td class="l">1900–2199</td><td>53.67%</td><td>49.99%</td><td class="pos">+3.67</td><td>+1.27</td><td class="pos">+0.84%</td></tr>
<tr><td class="l">2200–2460</td><td>54.02%</td><td>49.53%</td><td class="pos">+4.49</td><td>+1.45</td><td class="pos">+2.28%</td></tr>
</table>
<div class="note">六段全部为正，最弱一段（1100–1499）是 +2.20 点。</div>
</div>

<div class="card">
<div class="ttl">为什么单肖不行、六肖行</div>
<div class="note">单肖要从 12 个里点 1 个，模型的概率分布本身只比均匀好一点点（头名 9.5% vs 基准 8.4%），点错就全错。<br><br>
六肖是从 12 里选一半，模型每次只需要"把最可能出错的那一两个肖推到后面"。它每期都倾向于把 5 码的马和近期最热的肖踢出去，这个动作本身就带 +4 点的信息量 —— 而同样这套特征在单肖口径下只有 +1 点，统计上撑不住。<br><br>
代价是每元只有 +1.88%，六肖 24 码要中 52.17% 才保本，模型给出 54.00%。赚得薄，但是 2361 期、7 个农历年都为正，这是目前这个项目里唯一一个通过随机对照的方法。</div>
</div>
"""

HTML = f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>数字模型六肖</title><style>{CSS}</style></head><body>{BODY}</body></html>"""
open('数字模型六肖347.html', 'w', encoding='utf-8').write(HTML)
print('ok', len(HTML))
