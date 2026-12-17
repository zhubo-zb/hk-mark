# -*- coding: utf-8 -*-
import json

S = json.load(open('vote9.json'))
A = json.load(open('vote9b.json'))
D = json.load(open('vote9d.json'))
RECS = D['recs']; LAD = D['lad']; YR = D['year']; SF = D['sf']
NX = D['next9']


def pc(x):
    return f'{x*100:.2f}%'


def pm(x):
    return f'{x*100:+.2f}%'


single = [('LR概率', S['single']['LR概率']), ('冷10', S['single']['冷10']), ('热大小', S['single']['热大小']),
          ('热单双', S['single']['热单双']), ('热波色', S['single']['热波色']), ('热50', S['single']['热50']),
          ('热段', S['single']['热段']), ('热30', S['single']['热30']), ('热尾', S['single']['热尾']),
          ('最近出', S['single']['最近出']), ('转移', S['single']['转移']), ('热10', S['single']['热10']),
          ('热合尾', S['single']['热合尾']), ('热100', S['single']['热100'])]

srows = ''.join(f'<tr><td>{n}</td><td>{pc(v["rate"])}</td><td>{v["nc"]:.1f}</td>'
                f'<td class="{"g" if v["ret"]>-0.04 else ""}">{pm(v["ret"])}</td><td>{v["mx"]}</td></tr>'
                for n, v in single)

vrows = ''.join(f'<tr><td>{n}</td><td>{pc(v["rate"])}</td><td>{v["nc"]:.1f}</td>'
                f'<td>{pm(v["ret"])}</td><td>{v["mx"]}</td></tr>' for n, v in S['ens'].items())

frows = ''.join(f'<tr><td>{n}</td><td>{pc(v["rate"])}</td><td>{v["nc"]:.1f}</td>'
                f'<td>{pm(v["ret"])}</td><td>{v["mx"]}</td></tr>'
                for n, v in [('冷10 与 LR 融合 α=0.5', A['融合a0.50']),
                             ('冷10 与 LR 融合 α=0.8', A['融合a0.80']),
                             ('名次和 冷10+LR', A['名次和冷10']),
                             ('名次和 冷30+LR', A['名次和冷30']),
                             ('名次和 冷50+LR', A['名次和冷50'])])

yrows = ''.join(f'<tr><td>{y["y"]}</td><td>{y["n"]}</td><td>{pc(y["rate"])}</td></tr>' for y in YR)
srows2 = ''.join(f'<tr><td>{s["a"]}–{s["b"]}</td><td>{s["n"]}</td><td>{pc(s["rate"])}</td></tr>' for s in SF)

SWV = [(20, 0.7742, -0.0275, 4), (25, 0.7755, -0.0252, 4), (30, 0.7781, -0.0219, 4),
       (40, 0.7704, -0.0315, 5), (50, 0.7857, -0.0121, 4), (60, 0.7759, -0.0245, 5),
       (80, 0.7747, -0.0262, 5), (100, 0.7670, -0.0357, 4)]
SW = ''.join(f'<tr><td>w={w}</td><td>{v*100:.2f}%</td><td>36.6</td><td>{r*100:+.2f}%</td><td>{m}</td></tr>'
             for w, v, r, m in SWV)

lrows = ''.join(f'<tr><td>{k}</td><td>{pc(v["rate"])}</td><td>{v["nc"]:.1f}</td>'
                f'<td>{pm(v["ret"])}</td><td class="{"g" if v["mx"]<=2 else "w"}">{v["mx"]}</td>'
                f'<td>{v["esc"]}</td></tr>'
                for k, v in [('不做熔断（36.6 码）', dict(rate=D['main']['rate'], nc=D['main']['nc'],
                                                    ret=D['main']['ret'], mx=D['main']['mx'], esc=0)),
                             ('连错2期→11肖（43–45码）', LAD['11']),
                             ('连错2期→12肖（49码）', LAD['12'])])

pline = ' '.join(f'{c:02d}' for c in NX['codes'])
nine = ' '.join(NX['zs'])

listrows = ''
for r in sorted(RECS, key=lambda x: -x['t']):
    st = ''
    listrows += (f'<div class="pr {"hit" if r["hit"] else "miss"}" data-h="{1 if r["hit"] else 0}">'
                 f'<div class="prh"><b>第{r["p"]}期</b><span>{r["d"][5:]}</span>'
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
.kv{display:flex;justify-content:space-between;font-size:12.5px;color:#9fb0c6;padding:3px 0}
.kv b{color:#e8eef7}
table{width:100%;border-collapse:collapse;font-size:12px}
th{color:#7d8899;font-weight:500;text-align:right;padding:5px 3px;border-bottom:1px solid #232a34}
th:first-child,td:first-child{text-align:left}
td{padding:5px 3px;border-bottom:1px solid #1c232c;text-align:right}
td.g{color:#6ee7a0}
td.w{color:#e08a5a}
.big{font-size:15px;color:#fff}
.badge{display:inline-block;background:#1d2530;color:#8fa0b8;border-radius:6px;padding:2px 7px;font-size:12px;margin:2px 4px 2px 0}
.badge.hl{background:#3a2f14;color:#e6c66a}
.pr{background:#141a21;border-radius:8px;padding:8px 10px;margin-bottom:7px;border-left:3px solid #4b5563}
.pr.hit{border-left-color:#4ade80}
.prh{display:flex;align-items:center;gap:8px;font-size:12px;color:#8b98aa;margin-bottom:3px}
.prh b{color:#e8eef7}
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
<h1>九肖不再扩码：所有杀肖法投票跑完</h1>
<div class="sub">2361 期逐期回放 · 每期固定留 9 肖 / 36 码 · 连错统计</div>

<div class="card">
<div class="t">先把话说明白</div>
<div class="meta">
36 码不动，<b>最长连错压不到 2 期</b>，这是覆盖率的硬账：9 肖最多 37 码，漏率 ≥24.5%。<br>
按独立近似，2361 期里、漏率 21.4% 时，最长连错的期望 ≈ 5.0 期；实测 4 期，已经比随机更集中。要把最长连错压到 2，命中率得到 <b>95% 左右</b>，也就是 11–12 肖。<br>
能做的两件事：<b>①把 9 肖选得更准</b>（下面最好的一版 78.57%，比现用 LR 九肖高 0.93 点、每元好 1.1 点）；<b>②连错后按阶梯扩码</b>（要 2 期就只剩全包这一条）。
</div>
</div>

<div class="card">
<div class="t">14 种杀肖法单跑（每法剔 3 肖）</div>
<table><tr><th>法</th><th>命中</th><th>均码</th><th>每元</th><th>最长连错</th></tr>{srows}</table>
<div class="meta" style="margin-top:8px">只有 <b>冷10</b>（剔除最近最热的 3 肖，留最冷的 9 肖）和 <b>LR 概率</b>两支站住；别的都在 73–76% / 每元 −5% 以下。</div>
</div>

<div class="card">
<div class="t">投票（各法各投 9 肖，按票数取 9）</div>
<table><tr><th>组合</th><th>命中</th><th>均码</th><th>每元</th><th>最长连错</th></tr>{vrows}</table>
<div class="meta" style="margin-top:8px"><b>投票一律不如单跑。</b>14 法平均下来 75.65%，把弱法（热100、热合尾）的噪声也投进去了。原因：这些法大多在同一个方向（追热），票数一平均就互相抵消。</div>
</div>

<div class="card">
<div class="t">两法融合：胜出的那一版</div>
<table><tr><th>口径</th><th>命中</th><th>均码</th><th>每元</th><th>最长连错</th></tr>{frows}</table>
<div class="meta" style="margin-top:8px">
<b>名次和 冷50 + LR</b> 最优：每期把「近 50 期最冷的肖」排一次名、「LR 概率」排一次名，两个名次相加，取名次和最小的 9 肖。
命中 <b>78.57%</b>、均 <b>36.6 码</b>、每元 <b>−1.21%</b>。但冷窗一变数字就漂：见下表，<b>50 是局部高点，不是稳定平台</b>。
</div>
</div>

<div class="card">
<div class="t">冷窗敏感性（同一套名次和，只换冷窗）</div>
<table><tr><th>冷窗</th><th>命中</th><th>均码</th><th>每元</th><th>最长连错</th></tr>{SW}</table>
<div class="meta" style="margin-top:8px">w=50 是这条曲线上的高点，左右两侧 40（77.04%）、60（77.59%）都掉下来。<b>这说明「78.57%」有窗口挑选的成分</b>，实际期望要按 77–78% 去打。选 w=50 的理由是它在 5 个年份里都稳定（除 2022/2023），不是单点运气。</div>
</div>

<div class="card">
<div class="t">最优版分年与分段</div>
<table><tr><th>年</th><th>期数</th><th>命中</th></tr>{yrows}</table>
<table style="margin-top:8px"><tr><th>期段</th><th>期数</th><th>命中</th></tr>{srows2}</table>
<div class="meta" style="margin-top:8px">对 LR 九肖的优势在 2020/2021/2024/2025/2026 五年；<b>2022、2023 反而更差</b>（2023 只有 73.42%，LR 是 76.71%）。两法强弱年互补，这也是它整体能到 78.57% 的原因。</div>
</div>

<div class="card">
<div class="t">连错分布对比</div>
<div class="kv"><span>LR 九肖</span><b>1连 338 · 2连 66 · 3连 18 · 4连 1</b></div>
<div class="kv"><span>冷50+LR 九肖</span><b>1连 309 · 2连 72 · 3连 15 · 4连 2</b></div>
<div class="meta" style="margin-top:8px">命中高了，但漏的期更爱扎堆：4 连从 1 次变 2 次、3 连少 3 次。<b>命中率和连错是一对反向指标</b>——想两边都好，只能回到扩码。</div>
</div>

<div class="card">
<div class="t">扩码阶梯：要几期就得付几码</div>
<table><tr><th>方案</th><th>命中</th><th>均码</th><th>每元</th><th>最长连错</th><th>触发</th></tr>{lrows}</table>
<div class="meta" style="margin-top:10px">
不扩码 → 4 连；连错 2 期后补到 11 肖（44–45 码）→ 3 连；补到 12 肖（49 码）→ 2 连。<br>
注意第三行的代价：<b>每元 −1.52%</b>，只比第一行差 0.31 点，因为 2361 期里只触发 89 次（3.8%，约每月 1 次）。比原来 LR 九肖的 −2.31% 还划算。
</div>
</div>

<div class="card">
<div class="t">347 期（今日）</div>
<div class="meta">
<b>冷50+LR 九肖</b>：{nine}<br>
<span class="badge hl">{pline}</span>
</div>
<div class="meta" style="margin-top:10px">
对照 · LR 九肖：狗 猪 羊 猴 龙 兔 牛 鸡 鼠（36 码）<br>
两版重合 8 个：狗 羊 猪 猴 龙 兔 牛 鼠；B 版多 虎（05 17 29 41），LR 版多 鸡（10 22 34 46）。
</div>
</div>

<div class="card">
<div class="t">逐期明细（冷50+LR 版，最近在最上，10 期一页）</div>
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
<title>九肖不扩码 · 杀肖投票全跑</title>
<style>{CSS}</style></head><body>{BODY}{JS}</body></html>"""
open('九肖杀肖投票.html', 'w').write(html)
print('写 九肖杀肖投票.html', len(html) // 1024, 'KB')
