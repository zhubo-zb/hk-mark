# -*- coding: utf-8 -*-
import json, numpy as np

MF = json.load(open('mat_full.json'))
MR = json.load(open('mat_row.json'))
MG = json.load(open('mat_gate.json'))
ML = json.load(open('mat_layer.json'))
cnt = np.array(MF['cnt'])
N = MF['n']; M = MF['M']

vmin = min(v for row in cnt[1:6, 1:13] for v in row if v)
vmax = max(v for row in cnt[1:6, 1:13] for v in row if v)

def shade(v):
    t = (v - vmin) / (vmax - vmin)
    h = 198
    l = 17 + t * 30
    s = 45 + t * 18
    return f"hsl({h},{s}%,{l:.0f}%)"

# 热力矩阵 12 列 5 行
grid = ''
for qq in range(1, 6):
    grid += f'<div class="mrow"><span class="qlab">q{qq}</span>'
    for rr in range(1, 13):
        v = cnt[qq, rr]
        n = (qq - 1) * 12 + rr
        if v:
            grid += f'<div class="mcell" style="background:{shade(v)}"><b>{n:02d}</b><i>{v}</i></div>'
        else:
            grid += '<div class="mcell empty"><b>·</b><i>空</i></div>'
    grid += '</div>'
head = '<div class="mrow hd"><span class="qlab"></span>' + ''.join(
    f'<div class="mcell hdc">环{i}</div>' for i in range(1, 13)) + '</div>'

perq = MR['per_q']; perr = MR['per_r']
qt = ''
seg = ['01-12', '13-24', '25-36', '37-48', '49']
for i, v in enumerate(perq):
    bar = v / 70 * 100
    col = '#f87171' if v < 47 else ('#fbbf24' if v > 55 else '#7dd3fc')
    qt += f'<div class="bw"><span class="bl">q{i+1} <em>{seg[i]}</em></span><div class="bt"><s style="width:{bar:.1f}%;background:{col}"></s></div><b class="bv">{v:.1f}</b></div>'

# 四格
obs = MF['obs4']; emp = MF['emp4']; th = MF['th4p']
names = ['同环同层（同号重开）', '同环换层（同肖换号）', '换环同层（平行移位）', '换环换层（全跳）']
o4 = ''
for i in range(4):
    o4 += f'<tr><td>{names[i]}</td><td>{obs[i]}</td><td>{obs[i]/M*100:.2f}%</td><td>{emp[i]*100:.2f}%</td><td>{th[i]:.2f}%</td></tr>'

# 切比雪夫
co = MF['chev_obs']
chevs = ''
theo = [2.04, 13.24, 20.57, 21.91, 17.24, 16.66, 8.33]
for k in range(7):
    d = (co[k] - theo[k] / 100) * 100
    cl = '#f87171' if d < -1 else ('#7dd3fc' if d > 1 else '#8b97a6')
    chevs += f'<div class="bw"><span class="bl">d={k}</span><div class="bt"><s style="width:{co[k]*100/24*100:.1f}%;background:#7dd3fc"></s></div><b class="bv">{co[k]*100:.2f}%<i>理论 {theo[k]:.2f}% / Δ{d:+.2f}</i></b></div>'

rings = ML['rings']
rt = ''
for x in rings:
    cl = '#f87171' if x[3] < 0.70 else ('#fbbf24' if x[3] < 0.78 else '#7dd3fc')
    rt += f'<div class="bw"><span class="bl">环{x[0]} <em>{len(x[1].split())}码</em></span><div class="bt"><s style="width:{x[3]*100/90*100:.1f}%;background:{cl}"></s></div><b class="bv">{x[3]*100:.1f}%</b></div>'

layers = ML['layers']
lt = ''
for x in layers:
    lt += f'<tr><td>q{x[0]}</td><td>{x[1]}</td><td>{x[2]}</td><td>{x[3]*100:.1f}%</td><td>{x[4]:.2f}</td></tr>'

C37 = '03 04 05 06 07 08 09 11 12 15 16 17 18 19 20 21 23 24 27 28 29 30 31 32 33 35 36 39 40 41 42 43 44 45 47 48 01'.split()
C29 = [c for c in C37 if c not in ('05','17','29','06','30','07','19','31')]
def ch(lst):
    return ''.join(f'<s class="{"h" if c=="01" else ""}">{c}</s>' for c in lst)

html = f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>矩阵落点审计</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#0b0f14;color:#e6edf3;font:14px/1.65 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:16px 12px 44px;overflow-x:hidden}}
h1{{font-size:19px;margin-bottom:4px}}
.sub{{color:#7d8998;font-size:12px;margin-bottom:16px}}
.k{{background:linear-gradient(135deg,#171f2a,#141a23);border:1px solid #2a3543;border-radius:12px;padding:13px 14px;margin-bottom:14px}}
.k .t{{color:#fbbf24;font-size:12px;font-weight:600;margin-bottom:6px}}
.k p{{font-size:13.5px;color:#c9d5e3}}
h2{{font-size:15px;margin:22px 0 10px;padding-left:9px;border-left:3px solid #38bdf8;color:#dbeafe}}
.note{{color:#8b97a6;font-size:12px;margin:8px 0 10px}}
.mrow{{display:flex;align-items:stretch;gap:3px;margin-bottom:3px}}
.qlab{{width:22px;flex:none;font-size:10px;color:#6b7888;display:flex;align-items:center;justify-content:center}}
.mcell{{flex:1;min-width:0;border-radius:5px;padding:3px 0 2px;text-align:center;display:flex;flex-direction:column;align-items:center;line-height:1.15}}
.mcell b{{font-size:10px;font-weight:600;letter-spacing:-.3px}}
.mcell i{{font-size:8.5px;font-style:normal;color:#c9d5e3;opacity:.85}}
.mcell.empty{{background:#10151c;border:1px dashed #2a3543;color:#3f4b5a}}
.mcell.empty i{{color:#3f4b5a}}
.mrow.hd .mcell{{background:transparent;padding:0 0 3px}}
.hdc{{font-size:9.5px;color:#7d8998;flex-direction:row}}
table{{width:100%;border-collapse:collapse;font-size:12px;margin:8px 0}}
th,td{{padding:6px 3px;border-bottom:1px solid #202934;text-align:right}}
th{{color:#8b97a6;font-weight:500;font-size:11px}}
th:first-child,td:first-child{{text-align:left}}
tr.hl td{{color:#fca5a5}}
.bw{{display:flex;align-items:center;gap:7px;margin-bottom:6px;font-size:12px}}
.bl{{width:62px;color:#9aa7b6;flex:none}}
.bl em{{font-style:normal;color:#5a6878;font-size:10px}}
.bt{{flex:1;height:12px;background:#1a222d;border-radius:6px;position:relative;overflow:hidden}}
.bt s{{position:absolute;left:0;top:0;height:100%;border-radius:6px;display:block}}
.bv{{width:96px;text-align:right;flex:none;font-weight:600;font-size:12px}}
.bv i{{display:block;font-size:9.5px;color:#6b7888;font-style:normal;font-weight:400;line-height:1.3}}
.big{{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin:12px 0}}
.bg{{background:#131922;border:1px solid #1e2732;border-radius:10px;padding:11px;text-align:center}}
.bg .v{{font-size:21px;font-weight:800;line-height:1.2}}
.bg .l{{font-size:11px;color:#7d8998;margin-top:3px}}
.r{{color:#f87171}}.g{{color:#7dd3fc}}.y{{color:#fbbf24}}
.card{{background:#131922;border:1px solid #1e2732;border-radius:11px;padding:12px 13px;margin:10px 0;font-size:13px;color:#b9c6d4}}
.card b{{color:#e6edf3}}
.warn{{border-left:3px solid #f87171}}
.okc{{border-left:3px solid #7dd3fc}}
.gold{{border-left:3px solid #fbbf24}}
.codew{{background:#0f1620;border:1px solid #2a3543;border-radius:10px;padding:11px 12px;font-family:ui-monospace,monospace;font-size:13px;color:#5eead4;word-break:break-all;line-height:1.9}}
.hl2{{color:#fbbf24;font-weight:700}}
.ct{{color:#7d8998;font-size:11.5px;margin-bottom:7px;font-family:-apple-system,sans-serif}}
.cg{{display:flex;flex-wrap:wrap;gap:4px 5px}}
.cg s{{font-size:13px;padding:2px 6px;border-radius:4px;background:#16202c;color:#5eead4;text-decoration:none;letter-spacing:.5px}}
.cg s.h{{background:#3a2c0c;color:#fbbf24;font-weight:700}}
.sm{{color:#8b97a6;font-size:11.5px;margin-top:6px}}
</style></head><body>
<h1>矩阵落点审计</h1>
<div class="sub">12 列（环位 r）× 5 行（层 q）｜ 49 个真格 + 11 个空格 ｜ {N} 期</div>

<div class="k"><div class="t">先把容量算清</div>
<p>49 个数排进"每格一个号"的矩阵，恰好是 <span class="hl2">4 个完整 12 环 + 环 1 多出的 1 个（49 号）</span> —— 所以矩阵不是 12×12，而是 <span class="hl2">12 列 × 5 行 = 60 格</span>：实填 49 格，空 11 格，空格全部落在第 5 行、列 2~12。你说的"12 面 × 12 数 = 144 格"是 2.94 倍冗余，49 个数只要 4.08 面就够。</p></div>

<h2>一、12×5 热力矩阵（格内：号码 / 开出次数）</h2>
{head}
{grid}
<div class="note">色越亮开出越多。全 49 格均值 {cnt[1:6,1:13][cnt[1:6,1:13]>0].mean():.2f} 次，最少 {vmin} 次（12 号），最多 {vmax} 次（39 号）。</div>
<div class="card okc"><b>49 格整体均匀：卡方 p={MF['p_grid']:.4f}。</b>矩阵格位本身没有"能量"——没有哪一格天生容易出现，37~67 次的落差是正常波动范围。</div>

<h2>二、列（环）与层（q）的边际</h2>
<div class="note">按码数归一后，每码的期望开出次数。</div>
{qt}
<div class="note">q1 每码 53.7 次 → q3（25-36 号段）只有 45.3 次，q5（49 号独占）63.0 次。</div>
<table><tr><th>层</th><th>号段</th><th>期数</th><th>池覆盖</th><th>池均含该层码</th></tr>{lt}</table>
<div class="card warn"><b>层 q 的分布是偏的：p={MR['p_q']:.4f}。</b>q3（25-36）每码比期望少 4.9 次（−9.8%），q1 每码多 3.5 次，q5 的 49 号每码多 12.8 次（+25%）。<b>而列（环）方向 p=0.9949，几乎完美贴合码数比例</b>（列每码 47.0~53.2）。所以：横向（环）是干净的，纵向（层）有偏。</div>
<div class="note">每环整环覆盖率：</div>
{rt}

<h2>三、四格结构：同环 / 同层 的四种跳法</h2>
<table><tr><th>跳法</th><th>次数</th><th>实测</th><th>保边际期望</th><th>均匀理论</th></tr>{o4}</table>
<div class="card okc">四格与"保留实测边际的独立重采样"对照：<b>p={MF['p4']:.4f}</b>（8000 次重采样）。也就是说，"下一期跟上一期同环/同层的概率"和纯随机没有区别——<b>矩阵的邻接关系不携带预测信息</b>。</div>

<h2>四、跳跃距离：球面上跳得远</h2>
{chevs}
<div class="card">切比雪夫 d=1（也就是 8 邻域，正上下左右加四个斜角）实测 {co[1]*100:.2f}%，理论 13.24%，<b>少了 {(0.1324-co[1])*M:.0f} 次</b>；d=4 反而多了 {(co[4]-0.1724)*M:.0f} 次。方向很明确：<b>特码不爱贴着上期的格子走，更爱跳到中距离（3~4 格）</b>。但 7 档整体卡方 p≈0.15，还不到可下注的强度。</div>

<h2>五、色格与中心对称</h2>
<div class="big">
<div class="bg"><div class="v g">50.81%</div><div class="l">棋盘色同色率（p=0.182）</div></div>
<div class="bg"><div class="v g">8.17%</div><div class="l">对角带同带率（p=0.570）</div></div>
</div>
<div class="card gold"><b>唯一低于 0.05 的一项：正对穿心。</b>把格子按中心点做 180° 对穿（(r,q)→(13−r,6−q)），实测只有 <b>34 次（1.382%）</b>，随机期望 50.2 次（2.041%），<b>p={json.load(open('mat_fix.json'))['p_sym']:.4f}</b>。也就是说，"上期在矩阵的这头、下期跳到正对面那头"这种最远的对称跳法，被压掉了三分之一。这是本轮唯一 p&lt;0.05 的结构，但一轮里做了十来个检验，Bonferroni 之后大约 0.18，只能当"观察项"。</div>

<h2>六、把矩阵变成规则：邻域过滤</h2>
<div class="note">逻辑：既然 d=1 的格子密度低，那就把"上期特码 8 邻域里、又已经在池里的码"踢掉，看池会变纯还是变残。</div>
<table><tr><th>操作</th><th>命中</th><th>码数</th><th>踢掉</th><th>47倍 EV</th></tr>
<tr><td>原池</td><td>{MG['h0']*100:.2f}%</td><td>{MG['k0']:.2f}</td><td>—</td><td>{MG['h0']*47/MG['k0']*100-100:+.2f}%</td></tr>
<tr class="hl"><td>踢 d≤1（8邻域）</td><td>{MG['h1']*100:.2f}%</td><td>{MG['k1']:.2f}</td><td>4.17</td><td>{MG['h1']*47/MG['k1']*100-100:+.2f}%</td></tr>
<tr><td>踢 d≤2</td><td>54.62%</td><td>25.11</td><td>11.48</td><td>+2.25%</td></tr>
<tr><td>踢 d≤3</td><td>36.86%</td><td>16.83</td><td>19.75</td><td>+2.94%</td></tr>
<tr><td>反向：只留 d≤3（踢远格）</td><td>42.92%</td><td>20.26</td><td>16.32</td><td>−0.42%</td></tr>
</table>
<div class="card warn"><b>方向是对的，幅度不够。</b>踢近邻把 36.58 码压到 32.41 码，EV 从 +0.93% 升到 +1.94%（+1.01）；反向踢远格则掉到 −0.42%（−1.35）—— 正好对称，说明池的密度确实沿"距离上一期"这个轴有微弱梯度。<b>但 300 次"随机踢同样多码"的置换：中位 +1.02% / 95% 分位 +2.43% / 最大 +3.17%，实测 +1.94% 落在里面，p={MG['p']:.3f}</b>，不显著。</div>
<div class="card">逐年（踢 d≤1 对原池）：2020 −0.33、2021 +2.95、2022 −1.71、2023 +1.16、2024 +1.80、2025 +2.17、2026 +0.25 —— 5 正 2 负，累计正，但 <b>2026 只有 +0.25 点</b>，也就是今年这个规则基本没用。</div>

<h2>七、矩阵到底给了什么</h2>
<div class="card gold"><b>给了一条从没连起来过的线：环 1 那一列的第 1 格和第 5 格，是矩阵上下两端。</b>01 号（环1·q1）开出 63 次、池只覆盖 50.8%（漏 49.2%）；49 号（环1·q5）开出 62 次（每码频次 63.0，全场最高）、池只覆盖 69.4%（漏 30.6%）。<b>同一列的上下两端，都是"开出偏多 + 池最容易漏"</b>，而中间三格 13/25/37 漏 26.1%/41.9%/38.3% 也很重——整列 62.5%，全场最低。</div>
<div class="card">这就是环形那条结论在矩阵里的样子：<b>环 1 不是"某一号特殊"，而是这一整列（5 格）在天生多一格、又整列被压的结构下同时暴露</b>。上一轮说"环 1 ≡ 本命年肖 ≡ 5 码"，这一轮补上了"它在矩阵上是唯一跨满 5 层的列，两端还各自带着边界效应"。</div>
<div class="card okc"><b>但矩阵不能给的是"该杀哪一格"。</b>49 格均匀 p={MF['p_grid']:.4f}、四格 p={MF['p4']:.4f}、色格 p=0.18、对角带 p=0.57、邻域过滤 p=0.14 —— 除了弱一点的"d=1 少跳"和"穿心被压"，矩阵上没有一条能稳定换钱的规则。</div>

<h2>八、347 期：两个口径</h2>
<div class="note">上期 346 期特 18 → 环 6 · q2。它的 8 邻域是：05 17 29 06 30 07 19 31。</div>
<div class="codew"><div class="ct">【37 码 · 基准口径】</div><div class="cg">{ch(C37)}</div></div>
<div class="codew" style="margin-top:8px"><div class="ct">【29 码 · 矩阵口径（踢掉 8 邻域）】</div><div class="cg">{ch(C29)}</div></div>
<div class="card">矩阵口径把 37 码压到 29 码，2026 口径下命中约 65%、EV 约 +4.7%（基准 37 码是 80.9% / +4.5%）。<b>码少了 8 个、期望值只抬 0.2 点、命中率掉 16 点</b>——要不要用这一档，取决于你更在意"少打码"还是"多中几期"。不显著的提升（p=0.14）我标在这里，不替它背书。</div>

<div class="sub" style="margin-top:24px;text-align:center">49 格 p=0.40 ｜ 列 p=0.9949 ｜ 层 p=0.0188 ｜ 四格 p=0.4534 ｜ 穿心 34/50 p=0.0184 ｜ 邻域 p=0.140</div>
</body></html>'''
open('矩阵落点审计.html', 'w', encoding='utf-8').write(html)
print('ok', len(html))
