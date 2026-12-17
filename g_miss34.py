# -*- coding: utf-8 -*-
import json
D = json.load(open('p347b.json'))

# 排名桶
buck = [("第 1-3 名",7080,157),("第 4-6 名",7080,154),("第 7-10 名",9440,218),("第 11-15 名",11800,234),
        ("第 16-20 名",11800,247),("第 21-25 名",11800,275),("第 26-30 名",11800,251),("第 31-33 名",7080,140),
        ("第 34-40 名",8455,178)]
rows = ''
mx = 2.35
for nm, opp, hit in buck:
    p = hit / opp * 100
    w = p / mx * 100
    rows += f'<div class="bw"><span class="bl">{nm}</span><div class="bt"><s style="width:{w:.1f}%"></s></div><b class="bv">{p:.2f}%<i>{hit}/{opp}</i></b></div>'

# 分数点图（347 期 36 码）
sc = [("39",.5089),("05",.5082),("09",.5076),("08",.5070),("03",.5065),("06",.5062),("20",.5061),("44",.5058),
      ("41",.5058),("23",.5057),("35",.5057),("17",.5057),("21",.5055),("16",.5053),("24",.5052),("19",.5051),
      ("42",.5051),("04",.5050),("28",.5050),("45",.5050),("31",.5049),("30",.5048),("11",.5047),("48",.5045),
      ("36",.5043),("07",.5038),("43",.5036),("18",.5035),("32",.5033),("15",.5032),("27",.5032),("40",.5029),
      ("47",.5026),("33",.5024),("12",.5023),("29",.5018)]
lo, hi = .5018, .5089
dotsc = ''
BARW = 100 / (len(sc) + 1)
for i, (n, v) in enumerate(sc):
    x = (i + 0.6) * BARW
    h = v / 0.62 * 100
    red = n in ('12', '29')
    dotsc += f'<rect x="{x:.2f}" y="{100-h:.2f}" width="{BARW*0.78:.2f}" height="{h:.2f}" fill="{"#f87171" if red else "#38bdf8"}" opacity="{".85" if red else ".72"}"/>'

# 2026-03
m3 = [(61,'2026-03-02',29,[34,29,40]),(70,'2026-03-11',25,[34,40,25]),(73,'2026-03-14',34,[34,40]),
      (75,'2026-03-16',33,[40,26,33]),(77,'2026-03-18',29,[40,29,25]),(87,'2026-03-28',26,[40,26,25])]
m3s = ''
for p, d, y, c in m3:
    cs = ''.join(f'<span class="cutn">{v:02d}</span>' for v in c)
    m3s += f'<tr><td>{p}</td><td>{d[5:]}</td><td class="hl">{y:02d}</td><td style="text-align:left">{cs}</td></tr>'

# 7 方案
schemes = [("A 现状：组合分砍最低 3","73.22","1.22","—","当前口径"),
           ("B 优先砍 d≤1 邻域","73.22","1.22","+0","与 A 完全相同，说明 d≤1 的码本来就在末位"),
           ("C 优先砍 d≤2 邻域","73.43","1.51","+0.21","唯一略高，但 2026 只有 74.28%"),
           ("D 保 01 不砍","73.26","1.33","+0.04","01 很少进末位"),
           ("E 砍 d≤1 + 保 01","73.14","0.94","−0.08",'互相抵消'),
           ("F d≤1 加罚 0.05","73.18","1.07","−0.04","连续权重微调无效"),
           ("G 加罚 + 保 01","73.14","0.94","−0.08","同 E")]
sch = ''
for nm, hr, ev, d, note in schemes:
    cls = ' class="hl"' if d.startswith('+0.2') else ''
    sch += f'<tr{cls}><td>{nm}</td><td>{hr}%</td><td>{ev}%</td><td>{d}</td><td style="text-align:left;font-size:11px;color:#8b97a6">{note}</td></tr>'

# 分年 A vs C
yrs = [("2020",76.06,75.00),("2021",74.79,76.44),("2022",71.51,72.33),("2023",69.86,69.32),
       ("2024",72.68,72.13),("2025",72.88,75.34),("2026",75.72,74.28)]
ys = ''
for y, a, c in yrs:
    d = c - a
    ys += f'<tr><td>{y}</td><td>{a:.2f}%</td><td>{c:.2f}%</td><td class="{"g" if d>0 else "r"}">{d:+.2f}</td></tr>'

keep = ' '.join(f'{v:02d}' for v in D['keep'])
cut = ' '.join(f'{v:02d}' for v in D['cut'])

html = f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>34码漏号归因</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#0b0f14;color:#e6edf3;font:14px/1.65 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:16px 12px 40px;overflow-x:hidden}}
h1{{font-size:18px;margin-bottom:3px}}
.sub{{color:#7d8998;font-size:11.5px;margin-bottom:14px}}
.hero{{background:linear-gradient(140deg,#2a1520,#1a1319);border:1px solid #5c2430;border-radius:14px;padding:16px 15px;margin-bottom:10px;text-align:center}}
.hero .v{{font-size:40px;font-weight:800;color:#f87171;line-height:1.1;letter-spacing:-1px}}
.hero .l{{color:#a89198;font-size:12px;margin-top:5px}}
.hero .e{{margin-top:9px;font-size:12px;color:#fbbf24}}
.g2{{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin:10px 0}}
.bg{{background:#131922;border:1px solid #1e2732;border-radius:11px;padding:12px 10px;text-align:center}}
.bg .v{{font-size:25px;font-weight:800;line-height:1.15}}
.bg .l{{font-size:11px;color:#7d8998;margin-top:3px}}
h2{{font-size:14.5px;margin:22px 0 9px;padding-left:8px;border-left:3px solid #38bdf8;color:#dbeafe}}
h2.p{{border-left-color:#f87171}}
table{{width:100%;border-collapse:collapse;font-size:12.5px;margin:7px 0}}
th,td{{padding:6px 4px;border-bottom:1px solid #1e2732;text-align:right}}
th{{color:#8b97a6;font-weight:500;font-size:11px}}
th:first-child,td:first-child{{text-align:left}}
tr.hl td{{color:#fbbf24;font-weight:700}}
.g{{color:#7dd3fc}}.r{{color:#f87171}}
.bw{{display:flex;align-items:center;gap:7px;margin-bottom:6px;font-size:11.5px}}
.bl{{width:66px;color:#9aa7b6;flex:none}}
.bt{{flex:1;height:13px;background:#1a222d;border-radius:6px;position:relative;overflow:hidden}}
.bt s{{position:absolute;left:0;top:0;height:100%;border-radius:6px;display:block;background:#38bdf8}}
.bv{{width:88px;text-align:right;flex:none;font-weight:600;color:#7dd3fc}}
.bv i{{display:block;font-size:9.5px;color:#6b7888;font-style:normal;font-weight:400}}
.card{{background:#131922;border:1px solid #1e2732;border-radius:11px;padding:11px 12px;margin:9px 0;font-size:12.6px;color:#b9c6d4}}
.card b{{color:#e6edf3}}
.warn{{border-left:3px solid #f87171}}
.okc{{border-left:3px solid #7dd3fc}}
.gold{{border-left:3px solid #fbbf24}}
.cutn{{display:inline-block;font-family:ui-monospace,monospace;font-size:11.5px;padding:1px 5px;border-radius:4px;background:#2a1620;color:#f87171;margin-right:4px}}
.nums{{display:flex;flex-wrap:wrap;gap:5px;margin:7px 0}}
.n{{font-family:ui-monospace,monospace;font-size:14px;font-weight:600;padding:4px 7px;border-radius:5px;background:#16202c;color:#7dd3fc;border:1px solid #24445c}}
.n.c{{background:#2a1620;color:#f87171;border-color:#5c2430}}
.sv{{background:#0f1620;border:1px solid #24455c;border-radius:11px;padding:12px 8px 6px;margin:8px 0}}
.sv svg{{width:100%;height:150px;display:block}}
.svl{{display:flex;justify-content:space-between;font-size:10.5px;color:#6b7888;padding:0 3px}}
.kv{{font-family:ui-monospace,monospace;color:#5eead4}}
</style></head><body>
<h1>34 码漏号归因：为什么 37 中了 34 没中</h1>
<div class="sub">全样本 2360 期 · 37 码池 1854 中 · 34 码 1728 中</div>

<div class="hero">
<div class="v">128 期</div>
<div class="l">37 码中、34 码没中 · 占 37 命中的 6.9%</div>
<div class="e">剩下 506 期是 37 码本身就没覆盖，与砍码无关</div>
</div>

<div class="g2">
<div class="bg"><div class="v r">6.45 点</div><div class="l">砍 3 码的算术代价</div></div>
<div class="bg"><div class="v">61.3%</div><div class="l">比随机砍好的分位</div></div>
</div>

<h2 class="p">根因：模型的分数排序几乎没有区分力</h2>
<div class="sub" style="margin:0 0 8px">把每期池内 36~37 个码按分数排名，看每个名次上"真开出"的比例：</div>
{rows}
<div class="card warn">第一名 2.22%，最后一档 2.11%，<b>差 0.11 个点，等于没有</b>。排名第 35-37 的末位 3 码共 6095 个机会开出 128 次 = <b>2.10%</b>，前 34 码 80240 个机会开出 1726 次 = <b>2.15%</b>，两者只差 0.05 点。<b>所以"谁的分数低"跟"谁会开出"基本无关。</b></div>

<h2 class="p">铁证：直接随机砍 3 个，结果几乎一样</h2>
<div class="card">把每期的砍码换成<b>完全随机砍 3 个</b>，跑 400 次：中位 <b>73.05%</b>，95% 区间 72.08%~73.98%，最高 74.36%。按分数砍的实测 <b>73.22%</b> 落在 <b>61.3 分位</b>——也就是随机砍里有 39% 的运气比它好。<span class="kv">p ≈ 0.39</span>，统计上完全分不开。</div>

<h2 class="p">算术账：34 码的天花板在哪</h2>
<div class="card gold">池内每个码的平均开出率 <b>2.15%</b>。砍掉 3 个 → 必然丢掉 <b>3 × 2.15 = 6.45 点</b>。<br>78.56% − 6.45% = <b>72.11%</b>，这就是"合理砍法"的理论值；实测 73.22%，因为末位那 3 个码恰好是 2.10%（比平均低 0.05）。<br><b>所以 34 码的 73% 不是失误，是减法。</b>要让 34 码变成 78%，等于要求砍掉的 3 个码一次都不开出——这 3 码必须开出率 0%，数据里最低的 40 号也有 1.78%。</div>

<h2 class="p">2026 年 18 期漏号，6 期压在 3 月</h2>
<table><tr><th>期</th><th>日期</th><th>特码</th><th style="text-align:left">当时砍掉的码</th></tr>{m3s}</table>
<div class="card warn">注意 <b>40 号在 6 期里被砍了 6 次</b>（这 6 期的特码是 29/25/34/33/29/26，全是低密度号）。3 月 31 期里 37 码中 24（77.4%），34 码中 18（58.1%），<b>一个月差 19.4 点</b>——全年最惨的一段。<br>但这批号（25/26/29/33/34）本来就是密度垫底，被砍是"按规则执行"，不是临时失误。</div>
<div class="card">2026 全年"被砍后开出"的号：<b>29 号 4 次、40 号 4 次、25 号 3 次、26 号 2 次</b>，34/33/38/47/12 各 1 次。</div>

<h2>7 种砍法都试过了</h2>
<table><tr><th>砍法</th><th>命中</th><th>EV</th><th>对比A</th></tr>{sch}</table>
<div class="card">最好的是 C（优先砍 d≤2 邻域），73.43%，只多 5 期。但看分年它并不稳：</div>
<table><tr><th>年</th><th>A 现状</th><th>C 砍d≤2</th><th>C−A</th></tr>{ys}</table>
<div class="card warn">C 在 2021、2022、2025 赢，<b>2026 却输 1.44 点</b>（74.28% vs 75.72%）。全样本那 +0.21 点是年份拼出来的，不是稳定信号。<b>7 种砍法全部落在随机砍的 95% 区间（72.08~73.98）里。</b></div>

<h2>为什么排序会这么平：36 个码的分数挤成一团</h2>
<div class="sv"><svg viewBox="0 0 100 100" preserveAspectRatio="none">{dotsc}</svg></div>
<div class="svl"><span>分数 0</span><span>347 期 36 码的评分，全部挤在 0.50 附近</span><span>0.62</span></div><div class="card" style="margin-top:2px">36 根柱子高度看起来完全一样，因为最高的 0.5089 和最低的 0.5018 <b>只差 0.0071（1.4%）</b>。红色两根就是本期被砍的 12 和 29——它们和第一名 39 号的差距，肉眼根本分不出来。</div>
<div class="card">37 码池本身的命中率已经到 78.56%，池内 36 个号每一期的开出概率几乎相等（2.0~2.3%）。评分公式再怎么调，也只能在 0.007 的区间里排个先后——<b>这个区间里的顺序，本质是噪声的顺序</b>。这也是为什么加特征（LightGBM 24 特征、LR24、38 池当特征）都停在 76~77%，没有一个能突破。</div>

<h2 class="okc">结论：这条路已经到顶，该换方向</h2>
<div class="card okc">1. <b>池内砍 3 码没有信息可用</b>，任何砍法都在 73.1~73.6%，且 OOS 不稳。继续调砍码判据，收益最多 0.2 点，而且大概率是噪声。<br><br>2. <b>命中率与码数是跷跷板，每码 2.15 点。</b>要 78%，就得 37 码；要 34 码，就接受 73%。这不是模型问题，是池内概率近乎均分的结果。<br><br>3. <b>真正的增量只能来自池本身</b>：池从 78.56% 提到 82%，砍 3 码后才有 76%。改砍法不行，改上游三法投票才行。<br><br>4. <b>实操上把 34 码当"省码工具"用，不当"高命中工具"</b>：34 码 EV +1.22% 高于 37 码 +0.94%，靠的是每期少投 3 注，不是靠更准。</div>

<h2>347 期（2026-12-13）34 码</h2>
<div class="sub" style="margin:0 0 3px">池 36 码（本期无 01），砍掉分数垫底 2 个</div>
<div class="nums">{keep}</div>
<div class="sub" style="margin:8px 0 3px">砍掉（本期不进 34 码）</div>
<div class="nums"><span class="n c">12</span><span class="n c">29</span></div>
<div class="card">上期特码 18。这两个号在全样本密度排名分别是第 33 和第 34 位（1.58% / 1.52%），被砍是规则结果。<b>按上面的结论，砍它们与砍任意两个号期望相同</b>——如果你只想投 34 注，这就是标准答案；如果想追 78%，就别砍。</div>

<div class="sub" style="margin-top:22px;text-align:center">128 期漏号 / 排序无效 p≈0.39 / 34 码天花板 73.6% / 每码 2.15 点</div>
</body></html>'''
open('34码漏号归因.html', 'w', encoding='utf-8').write(html)
print('ok', len(html))
