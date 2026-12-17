# -*- coding: utf-8 -*-
import json

d = json.load(open('zod_final.json'))
A, SEG, YR, ROWS, NX = d['all'], d['seg'], d['year'], d['rows'], d['next']
LA = d['lr']['all']
ORDER = ['鼠', '牛', '虎', '兔', '龙', '蛇', '马', '羊', '猴', '鸡', '狗', '猪']


def pct(x, n=2):
    return f'{x*100:.{n}f}'


def sg(x, n=2):
    return f'{x*100:+.{n}f}'


VAR = [
    ('热10 剔6', '近10期特肖频次排名，最热 6 肖剔掉', 49.52, -0.08, 53.80, 4.18, ''),
    ('热30 剔6', '近30期频次', 49.46, -0.54, 52.13, 2.33, ''),
    ('衰减热度剔6', '指数衰减 1/12 加权频次', 49.66, -0.34, 53.28, 3.48, ''),
    ('三法（热10+热30+转移）', '三套定义各排名次，名次相加取最热 6 肖', 50.75, 1.31, 53.17, 3.40, '选段最优 → 定稿'),
    ('三法（热10+衰减+转移）', '第三票换成衰减热度', 49.73, -0.04, 54.53, 4.87, ''),
    ('四法（热5+热10+衰减+转移）', '四票合投', 49.80, 0.30, 55.05, 5.22, ''),
    ('冷10 剔6（反向对照）', '故意剔最冷的 6 肖', 50.48, 1.07, 46.20, -4.18, '方向一反立刻转负'),
    ('最久未出 剔6', '按遗漏期数剔', 47.96, -1.78, 53.49, 3.60, ''),
    ('码级票数汇总到肖', '把 38 池剔码的票数累加到肖头上', 49.52, 0.23, 49.64, 0.35, '对象搬了，层次没搬对'),
]

rows_html = []
for r in sorted(ROWS, key=lambda x: -x['t']):
    cls = 'hit' if r['hit'] else 'miss'
    rows_html.append(
        f'<div class="pr {cls}" data-h="{1 if r["hit"] else 0}">'
        f'<div class="prh"><b>第{r["p"]}期</b><span>{r["d"][5:]}</span>'
        f'<span class="res">{"中" if r["hit"] else "未中"}</span></div>'
        f'<div class="l1"><span>留 {" ".join(r["six"])}</span><span class="sp">开 {r["sn"]:02d}·{r["sz"]}</span></div>'
        f'<div class="cd {"hc" if r["hit"] else ""}">{" ".join(f"{c:02d}" for c in r["codes"])}</div></div>')

sixchips = ''.join(f'<span class="chip on">{z}</span>' for z in NX['six'])
outchips = ''.join(f'<span class="chip off">{z}</span>' for z in NX['out'])
codechips = ''.join(f'<span class="cc">{c:02d}</span>' for c in NX['codes'])
detail = ''.join(f'<div class="dz"><b>{z}</b><span>{" ".join(f"{c:02d}" for c in NX["detail"][z])}</span></div>'
                 for z in NX['six'])
exset = set(NX['out'])
MXS = max(NX['score'].values()) or 1
score = ''.join(
    f'<div class="sr"><span class="{ "ex" if z in exset else "kp"}">{z}</span>'
    f'<i class="{"bx" if z in exset else "bk"}" style="width:{max(6, int((MXS - NX["score"][z]) / MXS * 100))}%"></i>'
    f'<em>{NX["score"][z]:.0f}</em><b class="{"tgx" if z in exset else "tgk"}">{"剔" if z in exset else "留"}</b></div>'
    for z in ORDER)

seg_tr = ''.join(f'<tr><td>{s["a"]}–{s["b"]}</td><td>{pct(s["rate"])}%</td>'
                 f'<td>{sg(s["rate"] - s["cov"])}</td><td>{sg(s["ret"])}%</td></tr>' for s in SEG)
yr_tr = ''.join(f'<tr><td>{s["y"]}</td><td>{pct(s["rate"])}%</td>'
                f'<td>{sg(s["rate"] - s["cov"])}</td><td>{sg(s["ret"])}%</td></tr>' for s in YR)
cmp_tr = ''.join(f'<tr><td>{s["a"]}–{s["b"]}</td><td>{pct(s["rate"])}%</td>'
                 f'<td>{pct(s["cov"])}%</td><td>{sg(s["rate"] - s["cov"])}</td><td>{sg(s["ret"])}%</td></tr>' for s in SEG)
var_list = ''.join(
    f'<div class="vr"><div class="vn">{v[0]}{"<span class=\'vd\'>" + v[6] + "</span>" if v[6] else ""}</div>'
    f'<div class="vs2">{v[1]}</div>'
    f'<div class="vrow"><span>选段 {v[2]:.2f}%（{v[3]:+.2f}）</span>'
    f'<span>留出 {v[4]:.2f}%（{v[5]:+.2f}）</span></div></div>' for v in VAR)

ln = len(NX['codes'])
brk = ln / 46.0 * 100
CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{background:#0d1117;color:#d7dde7;font:14px/1.65 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:14px 14px 30px}
h1{font-size:19px;color:#f3f6fb}
.sub{color:#7d8899;font-size:12px;margin:5px 0 14px;line-height:1.6}
.card{background:#161b22;border:1px solid #232a34;border-radius:12px;padding:13px;margin-bottom:12px}
.t{font-size:13px;color:#8fa0b8;letter-spacing:1px;margin-bottom:10px;font-weight:600}
.lead{font-size:13px;color:#9fb0c6;margin-top:9px}
.chip{display:inline-block;width:34px;height:34px;line-height:34px;text-align:center;border-radius:8px;margin:3px 3px 3px 0;font-size:15px;font-weight:600}
.chip.on{background:#233b2a;color:#6ee7a0;border:1px solid #2f5a3d}
.chip.off{background:#2a2323;color:#8a6a6a;border:1px solid #40302f;text-decoration:line-through}
.cc{display:inline-block;min-width:27px;height:26px;line-height:26px;text-align:center;background:#1d2530;color:#cbd5e3;border-radius:6px;margin:2px 3px 2px 0;font-size:13px}
.dz{display:flex;justify-content:space-between;font-size:12px;padding:4px 0;border-bottom:1px dashed #232a34;color:#9fb0c6}
.dz b{color:#e6c66a;width:30px;flex:none}
.sr{display:flex;align-items:center;gap:7px;font-size:12px;margin:4px 0}
.sr span{width:22px;color:#9fb0c6;flex:none}
.sr i{height:6px;border-radius:3px;display:block;flex:none}
.sr i.bx{background:linear-gradient(90deg,#c0533a,#7a2f22)}
.sr i.bk{background:linear-gradient(90deg,#5f7a52,#33422c)}
.sr span.ex{color:#e08a6a}
.sr span.kp{color:#8fd0a0}
.sr b{font-size:10px;font-weight:600;margin-left:6px;flex:none}
.sr .tgx{color:#c0533a}
.sr .tgk{color:#6ee7a0}
.sr em{color:#8894a5;font-style:normal;width:16px;text-align:right;flex:none}
.meta{font-size:12.5px;color:#8b98aa;line-height:2}
.meta b{color:#e6c66a}
table{width:100%;border-collapse:collapse;font-size:12px}
th{color:#7d8899;font-weight:500;text-align:left;padding:5px 3px;border-bottom:1px solid #232a34}
td{padding:5px 3px;border-bottom:1px solid #1c232c;vertical-align:top}
.vs{color:#66717f;font-size:11px;line-height:1.5}
.note{color:#c9903a;font-size:11px}
.vr{padding:7px 0;border-bottom:1px solid #1c232c}
.vn{font-size:13px;color:#e8eef7;font-weight:600}
.vd{color:#c9903a;font-size:11px;font-weight:400;margin-left:6px}
.vs2{font-size:11px;color:#66717f;margin:2px 0 3px}
.vrow{display:flex;justify-content:space-between;font-size:11.5px;color:#9fb0c6}
.pr{background:#141a21;border-radius:8px;padding:8px 10px;margin-bottom:7px;border-left:3px solid #33404f}
.pr.hit{border-left-color:#4ade80}
.pr.miss{border-left-color:#4b5563}
.prh{display:flex;justify-content:space-between;font-size:12px;color:#8b98aa;margin-bottom:4px}
.prh b{color:#e8eef7}
.prh .res{font-weight:700;margin-left:auto;padding-left:8px}
.hit .res{color:#4ade80}.miss .res{color:#6b7280}
.l1{display:flex;justify-content:space-between;font-size:12px;color:#c0cbd9;margin-bottom:3px}
.l1 .sp{color:#8b98aa;flex:none;padding-left:8px}
.cd{font-size:11px;color:#7f8b9b;line-height:1.75;word-break:break-word}
.cd.hc{color:#9ecfa6}
#bar{display:flex;gap:6px;margin-bottom:10px}
#bar button{background:#1d2530;color:#a9b6c6;border:1px solid #2a333f;border-radius:7px;padding:5px 11px;font-size:12px}
#bar button.on{background:#c9903a;color:#12161c;border-color:#c9903a;font-weight:600}
#pg{display:flex;gap:8px;align-items:center;justify-content:center;margin:12px 0 2px}
#pg button{background:#1d2530;color:#a9b6c6;border:1px solid #2a333f;border-radius:7px;padding:5px 10px;font-size:12px}
#info{color:#7d8899;font-size:12px}
.hl{color:#6ee7a0}
.warn{color:#e08a5a}
"""

BODY = f"""
<h1>六肖 · 借 38 码池的机制</h1>
<div class="sub">不是照搬号码交集，是把「多法投票 → 反向剔固定数量 → 剩下的是池」搬到生肖层<br>2461 期数据 · 2020-03-07 ~ 2026-12-12</div>

<div class="card">
<div class="t">347 期当期（2026-12-13 21:32 开）</div>
<div class="lead">留 6 肖（推荐）</div>
<div>{sixchips}</div>
<div class="lead">剔 6 肖</div>
<div>{outchips}</div>
<div class="lead">共 <b class="hl">{ln} 码</b> · 保本线 {brk:.2f}% · 均 {ln/6:.1f} 码/肖</div>
<div style="margin-top:6px">{codechips}</div>
<div style="margin-top:10px">{detail}</div>
</div>

<div class="card">
<div class="t">这一步借的是什么</div>
<div class="meta">
38 码池：<b>三套互不相关的标准各自排序</b> → 票数最高的 11 码剔掉 → 剩 38 码当池。<br>
我搬的是三件事：<br>
1. <b>多法投票</b>，不用单一指标（单指标要么太窄，要么太噪）<br>
2. <b>反向剔除固定数量</b>，剩下的是池，而不是直接挑最热<br>
3. <b>票数取名次和</b>，三法量纲不同，直接加权会被一头吃掉<br>
肖层落地：12 肖每法各排一次名（0 = 最热），三个名次相加，最小的 6 肖剔掉，剩 6 肖 = 六肖池。<br>
<span class="warn">38 池那条「护头不排除前 3 码」我也在肖层试了（最近 2/3/5 期开出的肖不剔），三档全部把命中拉低，所以定稿不带护头。</span>
</div>
</div>

<div class="card">
<div class="t">当期 12 肖票数（名次和，越小越该剔）</div>
{score}
</div>

<div class="card">
<div class="t">全段回测（2431 期，逐期只用手头数据）</div>
<div class="meta">
中 <b>{pct(A['rate'])}%</b>（{A['h']} 期）· 未中 {A['n'] - A['h']} 期<br>
覆盖 <b>{pct(A['cov'])}%</b> · 超额 <b>{sg(A['rate'] - A['cov'])} 点</b> · z <b>{A['z']:+.2f}</b><br>
均 <b>{A['nc']:.1f}</b> 码 · 每元 <b>{sg(A['ret'])}%</b>（{A['nc']:.1f} 码保本线 {A['nc']/46.0*100:.2f}%，差 {A['nc']/46.0*100 - A['rate']*100:.2f} 个点）
</div>
</div>

<div class="card">
<div class="t">分段</div>
<table><tr><th>区间</th><th>命中</th><th>超额</th><th>每元</th></tr>{seg_tr}</table>
</div>

<div class="card">
<div class="t">分年</div>
<table><tr><th>年</th><th>命中</th><th>超额</th><th>每元</th></tr>{yr_tr}</table>
</div>

<div class="card">
<div class="t">同网格对照：肖层投票 vs 数字模型 LR</div>
<table><tr><th>区间</th><th>投票命中</th><th>覆盖</th><th>超额</th><th>每元</th></tr>{cmp_tr}</table>
<div class="meta" style="margin-top:8px">LR 全段 <b>{pct(LA['rate'])}%</b> · 覆盖 {pct(LA['cov'])}% · 超额 {sg(LA['rate'] - LA['cov'])} · z {LA['z']:+.2f} · 每元 {sg(LA['ret'])}%<br>
两边都是 24 码上下、同一批期数，可直接比：<b>LR 在命中、超额、每元三项都更稳</b>；肖层投票只在 2200+ 那 261 期（{pct(SEG[-1]['rate'])}%、每元 {sg(SEG[-1]['ret'])}%）明显跑赢。
</div>
</div>

<div class="card">
<div class="t">试过的做法（只用选段 30–1499 定取法，留出 1500 之后一律不看）</div>
{var_list}
</div>

<div class="card">
<div class="t">结论</div>
<div class="meta">
1. 机制搬得动：<b>反向剔 6 肖</b>能压出 +2.13 点超额、z+2.11；把方向反过来（冷 10 剔 6）立刻掉到 −4.18，说明「热肖继续热」不是拟合出来的。<br>
2. 但<b>强度过不了保本线</b>：24 码要 52.17% 才不亏，这套 {pct(A['rate'])}%，每元 {sg(A['ret'])}%。优势集中在 2021（+3.98）与 2026（+4.47），2020（−1.95）和 2022（+0.27）几乎归零。<br>
3. 这 6 肖<b>照给</b>，但当候选池用，别当唯一注单：每元为正的是 LR 六肖（{sg(LA['ret'])}%）和上一版 LR∩38 池（19 码，每元 +1.6~+1.9%）。<br>
4. 往上推只有两条路：把票换成模型概率（已做了 LR），或把剔除数做成动态（护头、票数汇总都试过，全变差）。
</div>
</div>

<div class="card">
<div class="t">逐期明细（最近一期在最上，10 期一页）</div>
<div id="bar"><button class="on" data-f="all">全部</button><button data-f="hit">只看中</button><button data-f="miss">只看未中</button></div>
<div id="list">{''.join(rows_html)}</div>
<div id="pg"><button id="prev">上一页</button><span id="info"></span><button id="next">下一页</button></div>
</div>

"""

JS = """<script>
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
</script>"""


html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>六肖 · 借 38 码池机制</title>
<style>{CSS}</style></head><body>{BODY}{JS}</body></html>"""

open('六肖_38码机制.html', 'w').write(html)
print('写 六肖_38码机制.html', len(html) // 1024, 'KB，', len(ROWS), '期，', ln, '码')
