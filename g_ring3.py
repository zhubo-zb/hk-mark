# -*- coding: utf-8 -*-
import json
from scipy.stats import chisquare
R12 = json.load(open('ring12.json'))
EV = json.load(open('ring_ev.json'))
YE = json.load(open('ring_year.json'))

obs = [round(x[3] * x[5]) for x in R12]
exp = [x[3] * 0.2143 for x in R12]
s = sum(obs) / sum(exp)
p12 = chisquare(obs, [e * s for e in exp]).pvalue
# 去掉环1 再算
o10 = obs[1:]; e10 = [e * s for e in exp][1:]
s2 = sum(o10) / sum(e10)
p11 = chisquare(o10, [e * s2 for e in e10]).pvalue
print(f"12 环卡方 p={p12:.4f}  去除环1 后 p={p11:.4f}")

ZO = ['马', '蛇', '龙', '兔', '虎', '牛', '鼠', '猪', '狗', '鸡', '猴', '羊']
codes12 = {1: '01 13 25 37 49', 2: '02 14 26 38', 3: '03 15 27 39', 4: '04 16 28 40',
           5: '05 17 29 41', 6: '06 18 30 42', 7: '07 19 31 43', 8: '08 20 32 44',
           9: '09 21 33 45', 10: '10 22 34 46', 11: '11 23 35 47', 12: '12 24 36 48'}

yr_rows = EV['yrs']
ycol = ['#7dd3fc', '#a3e635', '#fbbf24', '#f87171', '#c4b5fd', '#5eead4', '#fb923c']

def bar(v, mx, color, label):
    w = v / mx * 100
    return f'<div class="bw"><span class="bl">{label}</span><div class="bt"><s style="width:{w:.1f}%;background:{color}"></s></div><b class="bv">{v:.1f}%</b></div>'

r1 = R12[0]
h12 = ''.join(
    f'<div class="hr{" hl" if x[0]==1 else ""}"><span class="hn">环{x[0]}</span><span class="hz">{x[1]}</span>'
    f'<span class="hc">{x[2]}码</span><span class="hcod">{codes12[x[0]]}</span>'
    f'<span class="hp">{x[4]*100:.1f}%</span></div>' for x in R12)

# 12 环覆盖条形
mx = max(x[4] for x in R12) * 100
rings_bars = ''
for x in R12:
    v = x[4] * 100
    c = '#f87171' if x[0] == 1 else ('#7dd3fc' if v >= 80 else '#a3e635')
    rings_bars += bar(v, mx, c, f'{x[1]}{x[0]}')

# 环1 五号
k5 = ''
mxk = max(k[2] for k in EV['ring_each'])
for k in EV['ring_each']:
    lr = k[2] / k[1] * 100
    k5 += f'<div class="bw"><span class="bl">{k[0]:02d}号</span><div class="bt"><s style="width:{lr/mxk*100:.1f}%;background:{"#f87171" if lr>35 else "#fb923c"}"></s></div><b class="bv">{lr:.1f}%<i>{k[2]}/{k[1]}</i></b></div>'

ys = ''
for y in yr_rows:
    ys += f'<tr><td>{y[0]}</td><td>{y[1]}</td><td>{y[2]:+.2f}</td><td>{y[3]:+.2f}</td><td>{y[4]:+.2f}</td><td>{y[5]:+.2f}</td></tr>'

y26 = EV['y26']

html = f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>本命环审计</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#0b0f14;color:#e6edf3;font:14px/1.65 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:16px 14px 44px;max-width:100%;overflow-x:hidden}}
h1{{font-size:19px;letter-spacing:.5px;margin-bottom:4px}}
.sub{{color:#7d8998;font-size:12px;margin-bottom:18px}}
.k{{background:linear-gradient(135deg,#171f2a,#141a23);border:1px solid #2a3543;border-radius:12px;padding:13px 14px;margin-bottom:14px}}
.k .t{{color:#fbbf24;font-size:12px;font-weight:600;margin-bottom:6px}}
.k p{{font-size:13.5px;color:#c9d5e3}}
h2{{font-size:15px;margin:22px 0 10px;padding-left:9px;border-left:3px solid #38bdf8;color:#dbeafe}}
.note{{color:#8b97a6;font-size:12px;margin:8px 0 12px}}
table{{width:100%;border-collapse:collapse;font-size:12.5px;margin:10px 0}}
th,td{{padding:6px 4px;border-bottom:1px solid #202934;text-align:right}}
th{{color:#8b97a6;font-weight:500;font-size:11.5px;border-bottom:1px solid #2a3543}}
th:first-child,td:first-child{{text-align:left}}
tr.hl td{{color:#fca5a5}}
.hr{{display:flex;align-items:center;gap:8px;padding:7px 9px;border-radius:8px;font-size:12.5px;margin-bottom:5px;background:#131922;border:1px solid #1e2732}}
.hr.hl{{background:#2a1518;border-color:#5c2328}}
.hn{{width:34px;color:#8b97a6}}
.hz{{width:26px;font-weight:700}}
.hc{{width:34px;color:#5eead4;font-size:11.5px}}
.hcod{{flex:1;font-family:ui-monospace,monospace;color:#8fa3b8;font-size:11.5px}}
.hp{{width:52px;text-align:right;font-weight:700}}
.hr.hl .hp{{color:#f87171}}
.bw{{display:flex;align-items:center;gap:7px;margin-bottom:6px;font-size:12px}}
.bl{{width:46px;color:#9aa7b6;flex:none}}
.bt{{flex:1;height:13px;background:#1a222d;border-radius:7px;position:relative;overflow:hidden}}
.bt s{{position:absolute;left:0;top:0;height:100%;border-radius:7px;display:block}}
.bv{{width:78px;text-align:right;flex:none;font-weight:600}}
.bv i{{display:block;font-size:10px;color:#6b7888;font-style:normal;font-weight:400}}
.big{{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin:12px 0}}
.bg{{background:#131922;border:1px solid #1e2732;border-radius:10px;padding:11px;text-align:center}}
.bg .v{{font-size:22px;font-weight:800;line-height:1.2}}
.bg .l{{font-size:11px;color:#7d8998;margin-top:3px}}
.r{{color:#f87171}}.g{{color:#7dd3fc}}.y{{color:#fbbf24}}
.card{{background:#131922;border:1px solid #1e2732;border-radius:11px;padding:12px 13px;margin:10px 0;font-size:13px;color:#b9c6d4}}
.card b{{color:#e6edf3}}
.warn{{border-left:3px solid #f87171}}
.okc{{border-left:3px solid #7dd3fc}}
.codew{{background:#0f1620;border:1px solid #2a3543;border-radius:10px;padding:11px 12px;font-family:ui-monospace,monospace;font-size:13px;color:#5eead4;word-break:break-all;line-height:1.9}}
.hl2{{color:#fbbf24;font-weight:700}}
</style></head><body>
<h1>本命环审计</h1>
<div class="sub">环 1 ≡ 本命年生肖 ≡ 唯一 5 码环 ｜ 2361 期全样本</div>

<div class="k"><div class="t">一句话</div>
<p>环 1（<span class="hl2">01 13 25 37 49</span>）在码表上<span class="hl2">恒等于当年的本命年生肖</span>，也是 12 环里唯一有 5 个码的一环。它被池系统性打压：整环覆盖率只有 <span class="r">62.5%</span>，其余 11 环是 71.5%~89.2%，差 9~27 个点，跨 7 年方向一致（4 负 / 2 平 / 1 正）。这才是"1 号漏 49%"的真正来源——<b>不是 1 号特殊，是整个环 1 特殊</b>。</p></div>

<h2>一、恒等式：环 1 ≡ 本命年肖 ≡ 5 码</h2>
<div class="note">1 号永远是当年生肖（马年 1=马、羊年 1=羊），而环 1 = {{1,13,25,37,49}} 五个号同肖，所以环 1 在任何一年都整环等于本命年肖。</div>
{h12}

<h2>二、12 环整环覆盖率</h2>
<div class="note">覆盖率 = 特码落在该环的期次里，池至少含该环 1 个码的比例。</div>
{rings_bars}
<div class="card warn"><b>环 1 独低，但不止它一个。</b>12 环卡方 p&lt;0.0001；把环 1 剔除后，其余 11 环仍剩 p={p11:.4f} 的残余差异（环 4 兔 71.5% 最低 ↔ 环 12 羊 89.2% 最高，17.7 点）。所以结构是：<b>环 1 一个超大坑（−26.7 点，独占大头）+ 其余环之间一个 17.7 点的小起伏</b>，后者不构成可利用的稳定信号（逐年不稳定）。</div>

<h2>三、环 1 五个号，各自被漏掉多少</h2>
{k5}
<div class="card">五号全高：1 号 49.2%、25 号 41.9%、37 号 38.3%、49 号 30.6%、13 号 26.1%。<b>其余 11 环 44 个号的平均漏率是 20.2%</b>——环 1 连最"稳"的 13 号都比别人差一档。</div>

<h2>四、7 年逐年：本命肖 vs 其余肖</h2>
<table><tr><th>年</th><th>本命肖期数</th><th>原池EV</th><th>只护01</th><th>护整环1</th><th>环码数增量</th></tr>{ys}</table>
<div class="note">逐年：2020 / 2021 / 2023 / 2026 强烈为负（本命肖被漏 23~35 点）；2022 / 2024 基本持平；2025 反而 +13.9 点。7 年合计本命肖覆盖 65.3%，其余 80.1%，差 −14.8 点，二项 p≈0。</div>

<h2>五、修补账：为什么这个洞补不上</h2>
<div class="big">
<div class="bg"><div class="v g">{EV['hb']*100:.2f}%</div><div class="l">原池命中 / {EV['kb']:.2f} 码</div></div>
<div class="bg"><div class="v y">{EV['h1']*100:.2f}%</div><div class="l">只护 01 / {EV['k1']:.2f} 码</div></div>
</div>
<table>
<tr><th>方案</th><th>命中</th><th>码数</th><th>47倍 EV</th></tr>
<tr><td>原池</td><td>{EV['hb']*100:.2f}%</td><td>{EV['kb']:.2f}</td><td>{EV['hb']*47/EV['kb']*100-100:+.2f}%</td></tr>
<tr><td>只护 01</td><td>{EV['h1']*100:.2f}%</td><td>{EV['k1']:.2f}</td><td>{EV['h1']*47/EV['k1']*100-100:+.2f}%</td></tr>
<tr class="hl"><td>护整环 1（5 码）</td><td>{EV['hr']*100:.2f}%</td><td>{EV['kr']:.2f}</td><td>{EV['hr']*47/EV['kr']*100-100:+.2f}%</td></tr>
</table>
<div class="card warn"><b>护整环：+{EV['kr']-EV['kb']:.2f} 码，换来 +{(EV['hr']-EV['hb'])*100:.2f} 点命中。</b>当前 36.58 码底子上，每加 1 码要换 {EV['hb']/EV['kb']*100:.2f} 点命中，加 {EV['kr']-EV['kb']:.2f} 码就需要 {(EV['kr']-EV['kb'])*EV['hb']/EV['kb']*100:.2f} 点，实得 {(EV['hr']-EV['hb'])*100:.2f} 点 —— 差 {(EV['kr']-EV['kb'])*EV['hb']/EV['kb']*100-(EV['hr']-EV['hb'])*100:.2f} 点，正好卡在打平线上。</div>
<div class="card">置换（随机护 5 个号，400 次）：护整环 EV {EV['hr']*47/EV['kr']*100-100:+.2f}% vs 随机中位 {EV['perm_med']*100:+.2f}% / 95% 分位 {EV['perm95']*100:+.2f}% / 最大 {EV['perm_max']*100:+.2f}% → <b>p={EV['p_perm']:.3f}，不显著</b>。所以"环 1 有洞"是事实，"整环护住能赚钱"不成立。</div>

<h2>六、2026 单年最极端</h2>
<div class="big">
<div class="bg"><div class="v r">{y26['base']*100:.1f}%</div><div class="l">2026 原池命中</div></div>
<div class="bg"><div class="v y">{y26['after']*100:.1f}%</div><div class="l">环1 全护后</div></div>
</div>
<div class="card">2026 年环 1（马）作特码 <b>{y26['ring_n']} 期</b>，池只覆盖 <span class="r">{y26['ring_cov']*100:.1f}%</span>；其余 {y26['n']-y26['ring_n']} 期覆盖 {y26['oth_cov']*100:.1f}%。若把环 1 五个码全护进池，2026 命中可到 {y26['after']*100:.2f}%，<b>+{(y26['after']-y26['base'])*100:.1f} 点</b>，但要加 2.95 码（36.4→39.4）→ 47 倍下 EV 只有 {(y26['after']*47/39.4-1)*100:+.1f}%，和原池 {(y26['base']*47/36.41-1)*100:+.1f}% 打平。<b>多命中 24 期，多花 2.95 码，正好抵掉。</b></div>

<h2>七、机制：为什么偏偏是环 1</h2>
<div class="card">B/C/D 三法投票的排除对象是"码"，不是"肖"。环 1 有 5 个码，是唯一多出一个码的环 —— 这个多出来的码不是均匀分摊在 12 环里，而是全部堆在环 1。于是：</div>
<div class="card">① 环 1 的五个号各自被独立投票、独立取尾、独立镜像判定，票分散在 5 条判据上；② 归一化后单个号的"安全分"被拉低；③ 5 个号中有任意 3 个被推进排除区，整环就漏；④ 其余 4 码环只要漏 1 个号不构成整环漏，环 1 的暴露面天然更大。</div>
<div class="card okc">换句话说，<b>池的偏置不在生肖层，而在"5 码环的结构"上</b>。这也解释了为什么之前查"生肖层护头"全部无效（单肖数字模型 9.40%、生肖层护头 0 增量）——因为偏置根本不在肖这一层，而在环 1 这 5 个号作为一组时的投票行为上。</div>

<h2>八、能落地的只有一条：37 码带 01</h2>
<div class="codew">03 04 05 06 07 08 09 11 12 15 16 17 18 19 20 21 23 24 27 28 29 30 31 32 33 35 36 39 40 41 42 43 44 45 47 48 <span class="hl2">01</span></div>
<div class="note">共 37 码。环 1 只护头号 01（+0.42 码换 +1.31 点，是全 49 号里唯一还在正收益区的）；13 / 25 / 37 / 49 不进池 —— 因为它们的边际已经换不回来（25 −0.134、37 −0.134、49 −0.091）。</div>
<div class="card">347 期参考：最新 346 期（2026-12-12）特 18 → 环 6 牛。环 1 已被打压到 37.5% 漏，若这期特码再次落在马肖，37 码里只有 01 一个码能接住。</div>

<div class="sub" style="margin-top:26px;text-align:center">环 1 ≡ 本命年肖 ≡ 5 码 ｜ 覆盖率 62.5% vs 其余 71.5%~89.2% ｜ 7 年 −14.8 点 p≈0 ｜ 修补 p=0.237</div>
</body></html>'''
open('本命环审计.html', 'w', encoding='utf-8').write(html)
print('ok', len(html))
