# -*- coding: utf-8 -*-
import json

d = json.load(open('zod_break2.json'))
B, R, RECS, YR, D0, D1 = d['base'], d['rule'], d['recs'], d['year'], d['dist0'], d['dist1']


def p2(x):
    return f'{x*100:.2f}'


def sg(x):
    return f'{x*100:+.2f}'


rows = []
for r in sorted(RECS, key=lambda x: -x['t']):
    cls = 'hit' if r['hit'] else 'miss'
    fuse = r['k'] == 12
    rows.append(
        f'<div class="pr {cls}{" fz" if fuse else ""}" data-h="{1 if r["hit"] else 0}">'
        f'<div class="prh"><b>第{r["p"]}期</b><span>{r["d"][5:]}</span>'
        f'<span class="tag{" on" if fuse else ""}">{"熔断全包" if fuse else "九肖"} {r["k"]}肖/{len(r["codes"])}码</span>'
        f'<span class="res">{"中" if r["hit"] else "未中"}</span></div>'
        f'<div class="l1"><span>开 {r["sn"]:02d}·{r["sz"]}</span></div>'
        f'<div class="cd {"hc" if r["hit"] else ""}">{" ".join(f"{c:02d}" for c in r["codes"])}</div></div>')

yr_rows = ''.join(
    f'<tr><td>{y["y"]}</td><td>{y["n"]}</td><td>{p2(y["rate"])}%</td>'
    f'<td>{y["esc"]}</td><td>{y["mx"]}</td></tr>' for y in YR)

dist_html = ''.join(
    f'<div class="kv"><span>连错 {k} 期</span><b>{D1.get(str(k), 0)} 次</b>'
    f'<em>（纯九肖 {D0.get(str(k), 0)} 次）</em></div>'
    for k in (1, 2, 3, 4))

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{background:#0d1117;color:#d7dde7;font:14px/1.6 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:14px 14px 30px}
h1{font-size:19px;color:#f3f6fb}
.sub{color:#7d8899;font-size:12px;margin:5px 0 14px;line-height:1.6}
.card{background:#161b22;border:1px solid #232a34;border-radius:12px;padding:13px;margin-bottom:12px}
.t{font-size:13px;color:#8fa0b8;letter-spacing:1px;margin-bottom:10px;font-weight:600}
.meta{font-size:12.5px;color:#8b98aa;line-height:2}
.meta b{color:#e6c66a}
.kv{display:flex;justify-content:space-between;font-size:12.5px;color:#9fb0c6;padding:3px 0}
.kv b{color:#e8eef7}
.kv em{color:#66717f;font-style:normal;font-size:11px}
table{width:100%;border-collapse:collapse;font-size:12px}
th{color:#7d8899;font-weight:500;text-align:left;padding:5px 3px;border-bottom:1px solid #232a34}
td{padding:5px 3px;border-bottom:1px solid #1c232c}
.big{font-size:15px;color:#fff}
.pr{background:#141a21;border-radius:8px;padding:8px 10px;margin-bottom:7px;border-left:3px solid #4b5563}
.pr.hit{border-left-color:#4ade80}
.pr.fz{border-left-color:#e6c66a;background:#1e1a12}
.prh{display:flex;align-items:center;gap:8px;font-size:12px;color:#8b98aa;margin-bottom:4px;flex-wrap:wrap}
.prh b{color:#e8eef7}
.tag{background:#1d2530;color:#8894a5;border-radius:5px;padding:1px 6px;font-size:11px}
.tag.on{background:#3a2f14;color:#e6c66a}
.prh .res{margin-left:auto;font-weight:700;padding-left:6px}
.hit .res{color:#4ade80}.miss .res{color:#6b7280}
.cd{font-size:11px;color:#7f8b9b;line-height:1.75;word-break:break-word}
.cd.hc{color:#9ecfa6}
#bar{display:flex;gap:6px;margin-bottom:10px}
#bar button{background:#1d2530;color:#a9b6c6;border:1px solid #2a333f;border-radius:7px;padding:5px 11px;font-size:12px}
#bar button.on{background:#c9903a;color:#12161c;border-color:#c9903a;font-weight:600}
#pg{display:flex;gap:8px;align-items:center;justify-content:center;margin:12px 0 2px}
#pg button{background:#1d2530;color:#a9b6c6;border:1px solid #2a333f;border-radius:7px;padding:5px 10px;font-size:12px}
#info{color:#7d8899;font-size:12px}
.hl2{color:#6ee7a0}
.warn{color:#e08a5a}
"""

BODY = f"""
<h1>连错熔断：最长连错 = 2 期</h1>
<div class="sub">九肖 36 码为底；连错 2 期后，下一期全包 49 码把连错截断<br>2361 期逐期回放</div>

<div class="card">
<div class="t">规则</div>
<div class="big">连错 0–1 期：照九肖 36 码下</div>
<div class="big" style="margin-top:6px">连错到第 2 期：<span class="hl2">下一期直接全包 49 码</span></div>
<div class="meta" style="margin-top:10px">
全包 49 码必中，所以连错<b>在数学上不可能超过 2 期</b>——这是规则保证，不是概率运气。<br>
代价：全包那一期必亏 49 码中的 46 码赔付，即 −6.12% 一手，但 2361 期里只触发 <b>85 次</b>（3.6%）。
</div>
</div>

<div class="card">
<div class="t">效果对比</div>
<div class="kv"><span>纯九肖 最长连错</span><b>{B['mx']} 期</b></div>
<div class="kv"><span>熔断后 最长连错</span><b class="hl2">{R['mx']} 期</b></div>
<div class="kv"><span>纯九肖 命中</span><b>{p2(B['rate'])}%</b></div>
<div class="kv"><span>熔断后 命中</span><b>{p2(R['rate'])}%</b></div>
<div class="kv"><span>纯九肖 均码</span><b>{B['nc']:.1f} 码</b></div>
<div class="kv"><span>熔断后 均码</span><b>{R['nc']:.1f} 码</b></div>
<div class="kv"><span>纯九肖 每元</span><b>{sg(B['ret'])}%</b></div>
<div class="kv"><span>熔断后 每元</span><b>{sg(R['ret'])}%</b></div>
<div class="meta" style="margin-top:8px">
拉高 0.80 点命中、均码只多 0.4 个、每元只差 0.15 点，换来最坏连错从 4 期砍到 2 期。
</div>
</div>

<div class="card">
<div class="t">连错分布（括号里是纯九肖）</div>
{dist_html}
<div class="meta" style="margin-top:8px">3 连、4 连两档<b>全部消失</b>；2 连由 66 次变 85 次（因为熔断当期算“中”，把它后面的走势重置了）。</div>
</div>

<div class="card">
<div class="t">分年：每年最长连错都是 2</div>
<table><tr><th>年</th><th>期数</th><th>命中</th><th>熔断次数</th><th>最长连错</th></tr>{yr_rows}</table>
</div>

<div class="card">
<div class="t">试过的其它熔断口径（都不如全包）</div>
<div class="meta">
2 错 → 11 肖：最长连错仍 3（11 肖只覆盖 91.5%，还会漏），每元 {sg(-0.0272)}%<br>
2 错 → 10 肖：最长 3，每元 −2.50%<br>
1 错 → 11 肖、2 错 → 全包：最长 2，但 435 期要用 11 肖，每元 −3.49%（更贵）<br>
1 错 → 10 肖、2 错 → 全包：最长 2，每元 −3.02%<br>
<b>结论：要“绝对不超过 2 期”，只能在第 3 期前把 49 码全盖上，这是唯一解。</b>
</div>
</div>

<div class="card">
<div class="t">今天怎么用</div>
<div class="meta">
截至 346 期（12-12 开 18 牛）<b>当前连错 0 期</b>，347 期还是正常九肖 36 码：<br>
<b>狗 猪 羊 猴 龙 兔 牛 鸡 鼠</b> · 03 04 06 07 08 09 10 11 12 15 16 18 19 20 21 22 23 24 27 28 30 31 32 33 34 35 36 39 40 42 43 44 45 46 47 48<br>
若 347 漏了（连错 1），348 继续九肖；<b>若 348 也漏（连错 2），349 就全包 49 码</b>。
</div>
</div>

<div class="card">
<div class="t">逐期明细（最近一期在最上，10 期一页；金色 = 熔断全包）</div>
<div id="bar"><button class="on" data-f="all">全部</button><button data-f="hit">只看中</button><button data-f="miss">只看未中</button><button data-f="fz">只看熔断</button></div>
<div id="list">{''.join(rows)}</div>
<div id="pg"><button id="prev">上一页</button><span id="info"></span><button id="next">下一页</button></div>
</div>
"""

JS = """
<script>
var items=[].slice.call(document.querySelectorAll('.pr')),f='all',pg=0,per=10;
function view(){
 var s=items.filter(function(x){return f=='all'||(f=='hit'&&x.dataset.h=='1')||(f=='miss'&&x.dataset.h=='0')||(f=='fz'&&x.classList.contains('fz'));});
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
<title>连错熔断 · 最长连错 2 期</title>
<style>{CSS}</style></head><body>{BODY}{JS}</body></html>"""
open('连错熔断2期.html', 'w').write(html)
print('写 连错熔断2期.html', len(html) // 1024, 'KB，', len(RECS), '期')
