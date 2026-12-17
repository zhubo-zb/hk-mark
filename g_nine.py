# -*- coding: utf-8 -*-
import json

d = json.load(open('zod_nine.json'))
LAD, NINE, SEG, YR, ROWS = d['lad'], d['nine'], d['seg'], d['year'], d['rows']
N9, N6 = d['next9'], d['next6']
ORDER = ['鼠', '牛', '虎', '兔', '龙', '蛇', '马', '羊', '猴', '鸡', '狗', '猪']


def p2(x):
    return f'{x*100:.2f}'


def sg(x):
    return f'{x*100:+.2f}'


pad_pool_hit = 78.69
pad_pool_codes = 38.0
pad_pool_ret = pad_pool_hit / 100 * 46 / pad_pool_codes - 1

sixchips = ''.join(f'<span class="chip on">{z}</span>' for z in N9['six'])
n6chips = ''.join(f'<span class="chip core">{z}</span>' for z in N6['six'])
codechips = ''.join(f'<span class="cc">{c:02d}</span>' for c in N9['codes'])
c6chips = ''.join(f'<span class="cc d">{c:02d}</span>' for c in N6['codes'])

MX = max(N9['prob'].values())
prob_bars = ''.join(
    f'<div class="sr"><span>{z}</span>'
    f'<i style="width:{max(8, int(N9["prob"][z] / MX * 226))}px"></i>'
    f'<em>{N9["prob"][z]*100:.1f}</em>'
    f'<b class="{"tgk" if z in N9["six"] else "tgx"}">{"★" if z in N6["six"] else ("九" if z in N9["six"] else "")}</b></div>'
    for z in ORDER)

lad_rows = ''.join(
    f'<tr class="{"hl" if r["k"] == 9 else ""}"><td>{r["k"]} 肖</td><td>{p2(r["rate"])}%</td>'
    f'<td>{r["nc"]:.1f}</td><td>{sg(r["rate"] - r["cov"])}</td><td>{sg(r["ret"])}%</td></tr>'
    for r in LAD)
RANGES = ['100-599', '600-1099', '1100-1499', '1500-1899', '1900-2199', '2200-2460']
seg_rows = ''.join(f'<tr><td>{RANGES[i]}</td><td>{p2(s["rate"])}%</td>'
                   f'<td>{sg(s["rate"] - s["cov"])}</td><td>{sg(s["ret"])}%</td></tr>'
                   for i, s in enumerate(SEG))
yr_rows = ''.join(f'<tr><td>{2020 + i}</td><td>{p2(s["rate"])}%</td>'
                  f'<td>{sg(s["rate"] - s["cov"])}</td><td>{sg(s["ret"])}%</td></tr>'
                  for i, s in enumerate(YR))

PAGE_ROWS = []
for r in sorted(ROWS, key=lambda x: -x['t']):
    cls = 'hit' if r['hit'] else 'miss'
    PAGE_ROWS.append(
        f'<div class="pr {cls}" data-h="{1 if r["hit"] else 0}">'
        f'<div class="prh"><b>第{r["p"]}期</b><span>{r["d"][5:]}</span>'
        f'<span class="res">{"中" if r["hit"] else "未中"}</span></div>'
        f'<div class="l1"><span>{" ".join(r["six"])}</span><span class="sp">开 {r["sn"]:02d}·{r["sz"]}</span></div>'
        f'<div class="cd {"hc" if r["hit"] else ""}">{" ".join(f"{c:02d}" for c in r["codes"])}</div></div>')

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
.chip.core{background:#2f3a24;color:#d9e88a;border:1px solid #4a5730}
.cc{display:inline-block;min-width:27px;height:26px;line-height:26px;text-align:center;background:#1d2530;color:#cbd5e3;border-radius:6px;margin:2px 3px 2px 0;font-size:13px}
.cc.d{background:#2f3a24;color:#d9e88a}
.sr{display:flex;align-items:center;gap:7px;font-size:12px;margin:4px 0}
.sr span{width:22px;color:#9fb0c6;flex:none}
.sr i{height:6px;background:linear-gradient(90deg,#6ea8e0,#2f5a8a);border-radius:3px;display:block;flex:none}
.sr em{color:#8894a5;font-style:normal;width:30px;text-align:right;flex:none}
.sr b{font-size:11px;font-weight:600;flex:none;width:14px}
.tgk{color:#d9e88a}.tgx{color:#5f7a52}
.meta{font-size:12.5px;color:#8b98aa;line-height:2}
.meta b{color:#e6c66a}
table{width:100%;border-collapse:collapse;font-size:12px}
th{color:#7d8899;font-weight:500;text-align:left;padding:5px 3px;border-bottom:1px solid #232a34}
td{padding:5px 3px;border-bottom:1px solid #1c232c}
tr.hl td{color:#e6c66a;font-weight:600}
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
.hl2{color:#6ee7a0}
.warn{color:#e08a5a}
.kv{display:flex;justify-content:space-between;font-size:12.5px;color:#9fb0c6;padding:3px 0}
.kv b{color:#e8eef7}
"""

BODY = f"""
<h1>对标 38 码：九肖 36 码</h1>
<div class="sub">六肖 24 码碰不到 78%；要跟 38 码池打平，肖数得放到 9 个<br>2361 期逐期走查 · 100–2460 期</div>

<div class="card">
<div class="t">为什么 6 肖做不到 78%</div>
<div class="meta">
特码落在哪一肖，是 1/12 里的 1 个；押 6 肖 = 24 码（马年 5 码，浮动 ±1），<b>覆盖上限 49.8%</b>，模型再好也只能在这个上限上加几个点。<br>
38 码池 38 码覆盖 77.55%，所以它能到 78.69%。<b>同口径下，6 肖的理论天花板 ≈ 55%，无论如何到不了 78%。</b><br>
要命中率和 38 码池一样，不是换模型，而是<b>换肖数</b>：多押 3 肖，覆盖从 49.8% 抬到 74.6%。
</div>
</div>

<div class="card">
<div class="t">347 期当期（2026-12-13 21:32 开）</div>
<div class="lead">九肖（对标 36 码）</div>
<div>{sixchips}</div>
<div>{codechips}</div>
<div class="lead">六肖核心（24 码，先押这个）</div>
<div>{n6chips}</div>
<div>{c6chips}</div>
<div class="lead">九肖共 <b class="hl2">{len(N9['codes'])} 码</b> · 保本线 {len(N9['codes'])/46*100:.2f}% · 六肖 {len(N6['codes'])} 码</div>
</div>

<div class="card">
<div class="t">当期 12 肖概率（★ = 六肖核心，九 = 九肖补位）</div>
{prob_bars}
</div>

<div class="card">
<div class="t">命中率随肖数（同一模型，只改押几个肖）</div>
<table><tr><th>肖数</th><th>命中</th><th>均码</th><th>超额</th><th>每元</th></tr>{lad_rows}</table>
<div class="meta" style="margin-top:8px">6 肖 53.28%、9 肖 <b>77.64%</b>、10 肖 83.86%。九肖这档 36.6 码，<b>和 38 码池 38 码在同一区间，码还少 1.4 个</b>。</div>
</div>

<div class="card">
<div class="t">九肖 vs 38 码池（同一批期数口径）</div>
<div class="kv"><span>九肖命中</span><b>77.64%</b></div>
<div class="kv"><span>38 码池命中</span><b>78.69%</b></div>
<div class="kv"><span>九肖均码</span><b>36.6 码</b></div>
<div class="kv"><span>38 码池均码</span><b>38.0 码</b></div>
<div class="kv"><span>九肖每元</span><b>{sg(NINE['ret'])}%</b></div>
<div class="kv"><span>38 码池每元</span><b>{sg(pad_pool_ret)}%</b></div>
<div class="meta" style="margin-top:8px">
差 1.05 点命中，但少押 1.4 码，每元少亏 2.43 点。<b>等价于把 38 码池换成 36 码、命中几乎不动。</b><br>
近 500 期九肖 78.80%，已经和 38 码池的 78.69% 打平。
</div>
</div>

<div class="card">
<div class="t">九肖 全段 / 分段 / 分年</div>
<div class="meta">
全段 <b>{p2(NINE['rate'])}%</b>（{NINE['h']} 中 / {NINE['n'] - NINE['h']} 未中）· 均 {NINE['nc']:.1f} 码 · 覆盖 {p2(NINE['cov'])}% · 超额 {sg(NINE['rate'] - NINE['cov'])} · z {NINE['z']:+.2f} · 每元 {sg(NINE['ret'])}%
</div>
<table style="margin-top:8px"><tr><th>区间</th><th>命中</th><th>超额</th><th>每元</th></tr>{seg_rows}</table>
<table style="margin-top:10px"><tr><th>年</th><th>命中</th><th>超额</th><th>每元</th></tr>{yr_rows}</table>
</div>

<div class="card">
<div class="t">怎么用</div>
<div class="meta">
1. 想要 <b>78% 那个命中率</b>：照九肖下，36 码，一年约 365 期能中 283 期左右。<br>
2. 想省钱又要这个命中率：<b>六肖 24 码先押</b>，等六肖那档确认（历史上 53%），再补 牛 鸡 鼠 这 3 肖的 12 码——补的三肖本身就是模型排 7–9 位的。<br>
3. 别指望 6 肖既少码又 78%：<b>24 码的物理上限就是 49.8%</b>，这条不是模型能改的。
</div>
</div>

<div class="card">
<div class="t">逐期明细 · 九肖（最近一期在最上，10 期一页）</div>
<div id="bar"><button class="on" data-f="all">全部</button><button data-f="hit">只看中</button><button data-f="miss">只看未中</button></div>
<div id="list">{''.join(PAGE_ROWS)}</div>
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
<title>九肖 36 码 · 对标 38 码池</title>
<style>{CSS}</style></head><body>{BODY}{JS}</body></html>"""
open('九肖对标38码.html', 'w').write(html)
print('写 九肖对标38码.html', len(html) // 1024, 'KB')
