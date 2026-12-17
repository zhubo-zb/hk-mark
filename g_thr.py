# -*- coding: utf-8 -*-
import json

D = json.load(open('thr9d.json'))
T = json.load(open('thr9.json'))
RECS = T['recs']; NX = T['next']; LAD = T['lad']
SW = D['sweep']

def pc(x): return f'{x*100:.2f}%'
def pm(x): return f'{x*100:+.2f}%'

bin_rows = ''
for r in D['bins']['phit']:
    bin_rows += f'<tr><td>{r["a"]*100:.0f}–{r["b"]*100:.0f}%</td><td>{r["n"]}</td><td class="{ "w" if r["miss"]>0.25 else ""}">{pc(r["miss"])}</td></tr>'
mg_rows = ''
for r in D['bins']['margin']:
    a = max(r['a'], 0)
    mg_rows += f'<tr><td>{a:.3f}–{r["b"]:.3f}</td><td>{r["n"]}</td><td>{pc(r["miss"])}</td></tr>'
en_rows = ''.join(f'<tr><td>{r["a"]:.2f}–{r["b"]:.2f}</td><td>{r["n"]}</td><td>{pc(r["miss"])}</td></tr>' for r in D['bins']['ent'])
ag_rows = ''.join(f'<tr><td>{r["k"]}/9 重合</td><td>{r["n"]}</td><td>{pc(r["miss"])}</td></tr>' for r in D['bins']['agree'])

sw_rows = ''
for k, v in sorted(SW.items(), key=lambda kv: kv[1]['x']):
    sw_rows += (f'<tr><td>0.0020 换成 {v["x"]:.4f}</td><td>{pc(v["rate"])}</td><td>{v["nc"]:.1f}</td>'
                f'<td>{pm(v["ret"])}</td><td class="{"g" if v["mx"]<=3 else "w"}">{v["mx"]}</td>'
                f'<td>{v["sw"]}</td></tr>')
sw_rows = sw_rows.replace('<td>0.0020 换成 ', '<td>X=')

lad_rows = ''.join(
    f'<tr><td>{lbl}</td><td>{pc(v["rate"])}</td><td>{v["nc"]:.1f}</td><td>{pm(v["ret"])}</td>'
    f'<td class="{"g" if v["mx"]<=2 else "w"}">{v["mx"]}</td><td>{v["esc"]}</td></tr>'
    for lbl, v in [('阀值基线（36.6 码）', T['base']),
                   ('连错2期→10肖', LAD['10']), ('连错2期→11肖', LAD['11']),
                   ('连错2期→12肖', LAD['12'])])

run3 = ''.join(f'<div class="r3"><b>{r["y"]}</b>{ " ".join(r["seq"]) }</div>' for r in sorted(D['runs3'], key=lambda x: x['end']))

listrows = ''
for r in sorted(RECS, key=lambda x: -x['t']):
    src = r['src']
    cls = 'hit' if r['hit'] else 'miss'
    listrows += (f'<div class="pr {cls}" data-h="{1 if r["hit"] else 0}">'
                 f'<div class="prh"><b>第{r["p"]}期</b><span>{r["d"][5:]}</span>'
                 f'<span class="tag">{ "冷50榜" if src=="冷50" else "LR榜"}</span>'
                 f'<span class="res">{"中" if r["hit"] else "未中"}</span></div>'
                 f'<div class="l1">开 {r["sn"]:02d}·{r["sz"]} · 九肖 {" ".join(r["z"])}</div>'
                 f'<div class="cd {"hc" if r["hit"] else ""}">{" ".join(f"{c:02d}" for c in r["codes"])}</div></div>')

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{background:#0d1117;color:#d7dde7;font:14px/1.65 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:14px 14px 30px}
h1{font-size:19px;color:#f3f6fb;line-height:1.4}
.sub{color:#7d8899;font-size:12px;margin:6px 0 14px;line-height:1.7}
.card{background:#161b22;border:1px solid #232a34;border-radius:12px;padding:13px;margin-bottom:12px}
.t{font-size:13px;color:#8fa0b8;letter-spacing:1px;margin-bottom:10px;font-weight:600}
.meta{font-size:12.5px;color:#8b98aa;line-height:1.95}
.meta b{color:#e6c66a}
.meta .g{color:#6ee7a0}
.kv{display:flex;justify-content:space-between;font-size:12.5px;color:#9fb0c6;padding:3px 0}
.kv b{color:#e8eef7}
table{width:100%;border-collapse:collapse;font-size:12px}
th{color:#7d8899;font-weight:500;text-align:right;padding:5px 3px;border-bottom:1px solid #232a34}
th:first-child,td:first-child{text-align:left}
td{padding:5px 3px;border-bottom:1px solid #1c232c;text-align:right}
td.g{color:#6ee7a0}td.w{color:#e08a5a}
.big{font-size:15px;color:#fff;line-height:1.7}
.r3{font-size:11.5px;color:#8b98aa;padding:4px 0;border-bottom:1px solid #1c232c;line-height:1.7}
.r3 b{color:#e8eef7;margin-right:6px}
.pr{background:#141a21;border-radius:8px;padding:8px 10px;margin-bottom:7px;border-left:3px solid #4b5563}
.pr.hit{border-left-color:#4ade80}
.prh{display:flex;align-items:center;gap:7px;font-size:12px;color:#8b98aa;margin-bottom:3px;flex-wrap:wrap}
.prh b{color:#e8eef7}
.tag{background:#1d2530;color:#8894a5;border-radius:5px;padding:1px 6px;font-size:11px}
.prh .res{margin-left:auto;font-weight:700}
.hit .res{color:#4ade80}.miss .res{color:#6b7280}
.l1{font-size:12px;color:#93a1b3;margin-bottom:3px}
.cd{font-size:11px;color:#7f8b9b;line-height:1.75;word-break:break-word}
.cd.hc{color:#9ecfa6}
#pg{display:flex;gap:8px;align-items:center;justify-content:center;margin:12px 0 2px}
#pg button,#bar button{background:#1d2530;color:#a9b6c6;border:1px solid #2a333f;border-radius:7px;padding:5px 11px;font-size:12px}
#bar{display:flex;gap:6px;margin-bottom:10px}
#bar button.on{background:#c9903a;color:#12161c;border-color:#c9903a;font-weight:600}
#info{color:#7d8899;font-size:12px}
"""

BODY = f"""
<h1>连错归因：为什么会连错，阀值能不能加</h1>
<div class="sub">2361 期 · 九肖 36 码 · 逐期回放诊断</div>

<div class="card">
<div class="t">先给结论</div>
<div class="big">
① 连错<b>不是</b>“越错越难中”：上期漏了，下期漏率 <span class="g">{pc(D['after_miss'])}</span>，比上期命中的 {pc(D['after_hit'])} <b>还低</b>。<br>
② 漏期本来就分散：3 连出现 19 次、4 连 1 次，独立模型期望是 19.6 次和 4.4 次——<b>实测比随机还少</b>。<br>
③ 唯一能当阀值用的信号是“第 9 名和第 10 名的概率差”。阀值 0.002 → 4 连彻底消失，最长 3 期，命中 78.36%、每元 −1.43%。<br>
④ 想压到 2 期，36 码里没有解，仍要扩码（见底部阶梯）。
</div>
</div>

<div class="card">
<div class="t">一、连错到底是不是“越错越倒霉”</div>
<div class="kv"><span>上期命中后，本期漏率</span><b>{pc(D['after_hit'])}（1832 期）</b></div>
<div class="kv"><span>上期漏掉后，本期漏率</span><b class="g">{pc(D['after_miss'])}（528 期）</b></div>
<div class="kv"><span>连错 3 期后，下一期再漏</span><b class="g">5.3%（19 期里 1 次）</b></div>
<div class="meta" style="margin-top:8px">
这三行说明<b>漏是有“回归”的</b>：模型漏完一期，下一期反而更稳。所以能连出 4 期，不是因为模型在某个阶段整体失灵，而是单个 4 期窗口里三支法同时押偏。
</div>
</div>

<div class="card">
<div class="t">二、连错长度 vs 独立模型（这是“阀值能不能救”的前提）</div>
<table><tr><th>档位</th><th>独立期望</th><th>实测</th></tr>
<tr><td>出现 3 连的次数</td><td>{D['exp3']:.1f}</td><td>{D['obs3']}</td></tr>
<tr><td>出现 4 连的次数</td><td>{D['exp4']:.1f}</td><td>{D['obs4']}</td></tr>
</table>
<div class="meta" style="margin-top:8px">
漏率 p={pc(D['p'])}。3 连与期望几乎一致，4 连<b>比期望少</b>——说明漏期没有被“挤”在一起。<br>
反过来说：<b>如果连错是随机长度，那就没有哪个“当期指标”能提前预告第 3 期会不会漏。</b>能做的只剩“在漏率高的期换一套选法”。
</div>
</div>

<div class="card">
<div class="t">三、四个候选阀值的分箱漏率（越低越可疑）</div>
<table><tr><th>自估命中概率</th><th>期数</th><th>实际漏率</th></tr>{bin_rows}</table>
<table style="margin-top:10px"><tr><th>第9/10 名概率差</th><th>期数</th><th>实际漏率</th></tr>{mg_rows}</table>
<table style="margin-top:10px"><tr><th>概率熵</th><th>期数</th><th>实际漏率</th></tr>{en_rows}</table>
<table style="margin-top:10px"><tr><th>两榜重合</th><th>期数</th><th>实际漏率</th></tr>{ag_rows}</table>
<div class="meta" style="margin-top:8px">
<b>自估命中概率</b>：0.74–0.76 那档漏 26.1%，0.78–0.80 只漏 20.7%，但两端又反弹，不是单调。
<b>概率差</b>：差越大反而漏得多（0.01–0.02 档漏 27.5%），看着反直觉，因为差大说明冷热极端、模型过度自信。
<b>熵</b>：平坦度基本无关。
<b>两榜重合</b>：重合 6/9 时 LR 漏 30.4%——但同一批期冷50榜只漏 17.4%，这是唯一一个“换法就能救”的信号。
</div>
</div>

<div class="card">
<div class="t">四、阀值扫描：X = 第9/10 名概率差</div>
<table><tr><th>阀值</th><th>命中</th><th>均码</th><th>每元</th><th>最长连错</th><th>换榜次数</th></tr>{sw_rows}</table>
<div class="meta" style="margin-top:9px">
规则：第 9 名和第 10 名的概率差 &lt; X 时，说明“第 9 个位子谁坐都行”，这时改用<b>冷50榜</b>（近 50 期最冷肖的名次 + 概率名次），否则用 LR 榜。全程仍是 9 肖 / 36 码。<br>
<b>X=0.002</b> 是分水岭：≤0.002 时 4 连全部消失（最长 3），&gt;0.0025 又冒出 4 连。<br>
X=0.0005 更省（只换 391 次）也能压到 3，代价是命中掉到 78.06%、每元 −1.79%。
</div>
</div>

<div class="card">
<div class="t">五、阀值版（X=0.002）实测</div>
<div class="kv"><span>命中</span><b>78.36%（LR 榜 77.64 / 冷50纯榜 78.57）</b></div>
<div class="kv"><span>均码</span><b>36.6</b></div>
<div class="kv"><span>每元</span><b>−1.43%</b></div>
<div class="kv"><span>最长连错</span><b class="g">3 期（LR 榜是 4 期）</b></div>
<div class="kv"><span>连错分布</span><b>1连 320 · 2连 73 · 3连 15 · 4连 0</b></div>
<div class="meta" style="margin-top:8px">
换到冷50榜的有 1220 期（51.7%），漏率 21.07%；留在 LR 榜 1141 期，漏率 22.26%。<b>所以它不是“偶尔的熔断”，而是半程仲裁</b>——正好一半一半，两边弱项互相补。
</div>
</div>

<div class="card">
<div class="t">六、唯一那条 4 连是怎么被拆掉的（2021-01-14 → 01-17）</div>
<div class="meta">
14 日 开 03 狗（margin 0.0018）→ 换冷50榜，仍漏<br>
15 日 开 01 鼠（margin 0.0022）→ 用 LR 榜，漏<br>
16 日 开 35 虎（margin 0.0002）→ <b>换冷50榜，中</b> ← 断在这里<br>
17 日 开 29 猴（margin 0.0009）→ 换冷50榜，漏<br>
结果：原来 4 连变 2 连 + 1 漏。21-01-18 开 33 龙（margin 0.0075）两边都中。
</div>
</div>

<div class="card">
<div class="t">七、还剩的 3 连（19 次，都是这类窗口）</div>
{run3}
<div class="meta" style="margin-top:8px">分年：2020 年 1 次、2021 年 5 次、2022 年 2 次、2023 年 3 次、2024 年 3 次、2025 年 2 次、2026 年 3 次——<b>2021 最多，其余年份 1–3 次</b>。要把 3 连也压掉，只能扩码。</div>
</div>

<div class="card">
<div class="t">八、扩码阶梯（在阀值基线上加）</div>
<table><tr><th>方案</th><th>命中</th><th>均码</th><th>每元</th><th>最长连错</th><th>扩码次数</th></tr>{lad_rows}</table>
<div class="meta" style="margin-top:9px">
<b>阀值基线</b>：36.6 码、最长 3 期、每元 −1.43%<br>
<b>+ 连错 2 期补到 12 肖（当期 49 码）</strong></b>：最长 2 期、每元 −1.83%，2361 期里只触发 88 次<br>
补到 10/11 肖压不到 2（10 肖只覆盖 83%、11 肖 88.6%，还会漏）。
</div>
</div>

<div class="card">
<div class="t">九、347 期（今日）判定</div>
<div class="meta">
当期第 9/10 名概率差 = <b>{NX['margin']:.5f}</b>，小于阀值 0.002 → <b>用冷50榜</b>。<br>
九肖：{' '.join(NX['chosen'])}（{len(NX['codes'])} 码）<br>
<span class="big">{' '.join(f'{c:02d}' for c in NX['codes'])}</span>
</div>
<div class="meta" style="margin-top:10px">
对照 LR 榜：{' '.join(NX['lr9'])}<br>
12 肖概率：{' · '.join(f'{z}{p*100:.1f}' for z, p in NX['prob'])}
</div>
</div>

<div class="card">
<div class="t">逐期明细（阀值版，最近在最上，10 期一页）</div>
<div id="bar"><button class="on" data-f="all">全部</button><button data-f="hit">只看中</button><button data-f="miss">只看未中</button></div>
<div id="list">{listrows}</div>
<div id="pg"><button id="prev">上一页</button><span id="info"></span><button id="next">下一页</button></div>
</div>
"""

JS = """
<script>
var items=[].slice.call(document.querySelectorAll('.pr')),f='all',pg=0,per=10;
function view(){
 var s=items.filter(function(x){return f=='all'||(f=='hit'&&x.dataset.h=='1')||(f=='miss'&&x.dataset.h=='0');});
 var tp=Math.max(1,Math.ceil(s.length/per)); if(pg>tp-1)pg=tp-1; if(pg<0)pg=0;
 items.forEach(function(x){x.style.display='none';});
 s.slice(pg*per,(pg+1)*per).forEach(function(x){x.style.display='block';});
 document.getElementById('info').textContent=(pg+1)+'/'+tp+' · 共'+s.length+'期';
}
document.querySelectorAll('#bar button').forEach(function(b){b.onclick=function(){
 document.querySelectorAll('#bar button').forEach(function(x){x.classList.remove('on');});
 b.classList.add('on'); f=b.dataset.f; pg=0; view();};});
document.getElementById('prev').onclick=function(){pg--;view();};
document.getElementById('next').onclick=function(){pg++;view();};
view();
</script>
"""

html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>连错归因与阀值</title>
<style>{CSS}</style></head><body>{BODY}{JS}</body></html>"""
open('连错归因阀值.html', 'w').write(html)
print('写 连错归因阀值.html', len(html) // 1024, 'KB')
