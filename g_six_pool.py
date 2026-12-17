# -*- coding: utf-8 -*-
"""生成「38 码池 × 六肖」页"""
import json

S = json.load(open('six_pool_stats.json'))
M, R, Y = S['meta'], S['recs'], S['year']
G = json.load(open('six_grid.json'))
P = json.load(open('pool347.json'))
LR = json.load(open('six_num_lr.json'))
ORDER = ['鼠', '牛', '虎', '兔', '龙', '蛇', '马', '羊', '猴', '鸡', '狗', '猪']
sc = {ORDER[i]: LR['scores'][i] for i in range(12)}
six = P['six']
codes = P['codes']
cur = P['inter']
dropped = P['out']
pool = P['pool']
ex = P['ex']

rows = [[r['p'], r['d'][2:], ''.join(r['six']), ' '.join('%02d' % c for c in r['inter']),
         '%02d' % r['sn'], r['sz'], 1 if r['hit'] else 0, r['t']] for r in R]
rows.sort(key=lambda x: x[7], reverse=True)
DATA = json.dumps(rows, ensure_ascii=False, separators=(',', ':'))

NY = {2020: '鼠', 2021: '牛', 2022: '虎', 2023: '兔', 2024: '龙', 2025: '蛇', 2026: '马'}
YEAR = json.dumps([[y['y'], NY[y['y']], y['n'], y['h'], round(100 * y['rate'], 2),
                    round(100 * y['cov'], 2)] for y in Y], ensure_ascii=False)


def rng(k):
    vs = G[k]
    return dict(lo=100 * min(v['rate'] for v in vs), hi=100 * max(v['rate'] for v in vs),
                rlo=100 * min(v['ret'] for v in vs), rhi=100 * max(v['ret'] for v in vs),
                elo=100 * min(v['rate'] - v['cov'] for v in vs),
                ehi=100 * max(v['rate'] - v['cov'] for v in vs),
                nc=vs[0]['nc'])


A, B, C = rng('LR六肖'), rng('LR∩池'), rng('池前6+LR')

sx = ''.join(
    '<div class="sc"><span class="sn">%s</span><span class="cd">%s</span>'
    '<span class="sv">筛后 %d/4 码</span></div>'
    % (z, ' '.join(('<b class="gp">%02d</b>' if c in cur else '<b class="gx">%02d</b>')
                   % c for c in codes[z]), len([c for c in codes[z] if c in cur]))
    for z in six)
curbox = ''.join('<b>%02d</b>' % c for c in cur)
dropbox = ''.join('<b>%02d</b> ' % c for c in dropped)
poolbox = ''.join('<b>%02d</b>' % c for c in pool)
exbox = ''.join('<b class="ex">%02d</b> ' % c for c in ex)

TOK = {
    '@A_LO@': '%.2f' % A['lo'], '@A_HI@': '%.2f' % A['hi'],
    '@A_RLO@': '%+.2f' % A['rlo'], '@A_RHI@': '%+.2f' % A['rhi'],
    '@B_LO@': '%.2f' % B['lo'], '@B_HI@': '%.2f' % B['hi'],
    '@B_RLO@': '%+.2f' % B['rlo'], '@B_RHI@': '%+.2f' % B['rhi'],
    '@C_LO@': '%.2f' % C['lo'], '@C_HI@': '%.2f' % C['hi'],
    '@C_RLO@': '%+.2f' % C['rlo'], '@C_RHI@': '%+.2f' % C['rhi'],
    '@RATE@': '%.2f%%' % (100 * M['rate']), '@H@': str(M['h']),
    '@MISS@': str(M['n'] - M['h']), '@N@': str(M['n']),
    '@COV@': '%.2f%%' % (100 * M['cov']),
    '@EXC@': '+%.2f' % (100 * (M['rate'] - M['cov'])), '@Z@': '+%.2f' % M['z'],
    '@RET@': '%+.2f%%' % (100 * M['ret']), '@NC@': '%.1f' % M['nc'],
    '@SX@': sx, '@CUR@': curbox, '@DROP@': dropbox,
    '@NCUR@': str(len(cur)), '@NDROP@': str(len(dropped)),
    '@POOL@': poolbox, '@EX@': exbox,
    '@NCONV@': '%.2f%%' % (100 * len(cur) / 49),
    '@BRK@': '%.2f%%' % (100 * len(cur) / 46),
    '@DATA@': DATA, '@YEAR@': YEAR,
    '@LRRATE@': '53.19%', '@LRNC@': '24.4 码',
}

tpl = '''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>38码池 × 六肖</title><style>
*{margin:0;padding:0;box-sizing:border-box}
body{background:#0b0a10;color:#e8e4f0;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;
-webkit-font-smoothing:antialiased;line-height:1.5;padding:14px 12px 40px}
.wrap{max-width:390px;margin:0 auto}
h1{font-size:20px;letter-spacing:.5px;margin-bottom:6px}
.sub{font-size:11.5px;color:#8b85a0;margin-bottom:14px;line-height:1.7}
.card{background:#15131e;border:1px solid #241f33;border-radius:14px;padding:14px;margin-bottom:12px}
.card h2{font-size:13.5px;color:#c9c2dd;font-weight:600;margin-bottom:10px;letter-spacing:.3px}
.big{display:flex;gap:8px}
.big>div{flex:1;background:#1b1830;border:1px solid #2a2440;border-radius:10px;padding:10px 6px;text-align:center}
.big .v{font-size:21px;font-weight:700;letter-spacing:-.5px;font-variant-numeric:tabular-nums}
.big .l{font-size:10px;color:#8b85a0;margin-top:3px}
.g{color:#58d68d}.r{color:#ff6b7a}.y{color:#e0b341}
.kv{display:flex;justify-content:space-between;font-size:12px;padding:6px 0;border-bottom:1px solid #1a1726;color:#8b85a0}
.kv b{color:#e8e4f0;font-variant-numeric:tabular-nums;font-weight:600}
.kv:last-child{border-bottom:none}
.note{font-size:11px;color:#7d7690;margin-top:9px;line-height:1.7}
.sc{display:flex;align-items:center;font-size:12.5px;padding:6px 0;border-bottom:1px dashed #1f1b2c;gap:6px}
.sc .sn{width:22px;color:#e0b341;font-weight:700;font-size:15px}
.sc .cd{flex:1;font-variant-numeric:tabular-nums;letter-spacing:.5px}
.sc .cd b{display:inline-block;font-size:11.5px;padding:1px 4px;margin-right:3px;border-radius:4px}
.sc .cd b.gp{color:#7ee2a2}
.sc .cd b.gx{color:#5d556e;text-decoration:line-through}
.sc .sv{color:#7d7690;font-size:10.5px;font-variant-numeric:tabular-nums;white-space:nowrap}
.cur{display:flex;flex-wrap:wrap;gap:5px;margin-top:10px;padding-top:10px;border-top:1px solid #241f33}
.cur b{display:inline-block;width:29px;height:27px;line-height:27px;text-align:center;background:#12351f;color:#7ee2a2;
border-radius:6px;font-size:12.5px;font-weight:600;font-variant-numeric:tabular-nums}
.drop{display:flex;flex-wrap:wrap;gap:5px;margin-top:7px;align-items:center}
.drop b{display:inline-block;width:29px;height:24px;line-height:24px;text-align:center;background:#241a1c;color:#8b6b72;
border-radius:6px;font-size:11.5px;text-decoration:line-through;font-variant-numeric:tabular-nums}
.drop i{font-size:10.5px;color:#7d7690;font-style:normal;margin-right:2px}
.pool{display:flex;flex-wrap:wrap;gap:4px;margin-top:8px}
.pool b{display:inline-block;width:27px;height:23px;line-height:23px;text-align:center;background:#1b2733;color:#7fb8dd;
border-radius:5px;font-size:11px;font-variant-numeric:tabular-nums}
.pool b.ex{background:#3a1a20;color:#ff7b88;text-decoration:line-through}
table{width:100%;border-collapse:collapse;font-size:11.5px;font-variant-numeric:tabular-nums}
th{color:#7d7690;font-weight:500;font-size:10.5px;text-align:right;padding:5px 2px;border-bottom:1px solid #241f33}
th:first-child,td:first-child{text-align:left}
td{padding:6px 2px;text-align:right;border-bottom:1px solid #1a1726;color:#cfc9df;font-size:11px}
.tabs{display:flex;gap:6px;margin-bottom:10px}
.tab{flex:1;text-align:center;font-size:11.5px;padding:7px 0;border-radius:9px;background:#1b1830;
border:1px solid #2a2440;color:#8b85a0}
.tab.on{background:#243a5e;border-color:#3a5c8c;color:#a9d4ff}
.rw{background:#15131e;border:1px solid #241f33;border-left:3px solid #241f33;border-radius:11px;
padding:9px 11px;margin-bottom:7px}
.rw.hit{border-left-color:#ff5566;background:#1a1218}
.l1{display:flex;align-items:center;gap:8px;font-size:12px;font-variant-numeric:tabular-nums}
.l1 .pp{color:#a79fc0;font-weight:600;min-width:32px}
.l1 .dd{color:#6f6885;min-width:62px;font-size:11px}
.l1 .tt{color:#e8e4f0;font-weight:700}
.l1 .ss{color:#8f88a6}
.l1 .kk{margin-left:auto;font-size:10.5px;padding:1px 8px;border-radius:20px;border:1px solid #2f2a44;color:#8b85a0}
.rw.hit .kk{background:#3a1420;border-color:#7d2233;color:#ff8f9c}
.l2{margin-top:5px;font-size:10.5px;line-height:1.9}
.l2 .gs{color:#e0b341;letter-spacing:1px;margin-right:6px}
.l2 .ns{color:#6f6885;font-variant-numeric:tabular-nums;word-break:break-all}
.pg{display:flex;align-items:center;gap:8px;margin-top:12px;font-size:12px;color:#8b85a0}
.pg button{flex:0 0 auto;background:#1b1830;border:1px solid #2a2440;color:#c9c2dd;border-radius:9px;padding:7px 12px;font-size:12px}
.pg button:disabled{opacity:.35}
.pg .info{flex:1;text-align:center;font-variant-numeric:tabular-nums}
.warn{border-color:#3a2a1e;background:#191410}
.warn h2{color:#e0b341}
</style></head><body><div class="wrap">
<h1>38 码池 × 六肖</h1>
<div class="sub">先用 38 码池（三法投票排除 11 码）出六肖，再把池当筛子叠在 LR 六肖上 · @N@ 期回放</div>

<div class="card">
<h2>第 347 期 · 2026-12-13 21:32 · 池筛六肖</h2>
@SX@
<div class="cur">@CUR@</div>
<div class="drop"><i>池剔掉</i>@DROP@</div>
<div class="note">六肖 24 码 → 池筛后 <b class="g">@NCUR@ 码</b> · 覆盖 @NCONV@ · 保本 @BRK@ · 剔掉 @NDROP@ 个（04 兔 / 08 猪 / 11 猴 / 12 24 羊）</div>
</div>

<div class="card">
<h2>当期 38 码池（剔 11 码）</h2>
<div class="pool">@POOL@</div>
<div class="pool">@EX@</div>
<div class="note">上面 38 码是池内存活码，下面红字是当期被三法投票剔掉的 11 码。池当期命中率历史 78.69%，理论 77.55%。</div>
</div>

<div class="card">
<h2>回测 · @N@ 期（同网格：锚点 60、每 50 期重训）</h2>
<div class="big">
<div><div class="v g">@RATE@</div><div class="l">池筛六肖命中</div></div>
<div><div class="v g">@EXC@</div><div class="l">超额（点）</div></div>
<div><div class="v g">@RET@</div><div class="l">每元</div></div>
</div>
<div style="margin-top:12px">
<div class="kv"><span>期数 / 中的 / 未中</span><b>@N@ / @H@ / @MISS@</b></div>
<div class="kv"><span>覆盖率（应有）</span><b>@COV@</b></div>
<div class="kv"><span>平均码数</span><b>@NC@ 码</b></div>
<div class="kv"><span>z 值</span><b class="g">@Z@</b></div>
<div class="kv"><span>同网格纯 LR 六肖</span><b>@LRRATE@ / @LRNC@</b></div>
</div>
<div class="note">池筛后码数从 24.4 掉到 19.0，命中率从 53 掉到 42，但每元从 +0.7 涨到 +1.9：少下 5 个码省下来的钱，比少中那 11 个点更值。</div>
</div>

<div class="card">
<h2>换 5 个重训锚点，看会不会翻脸</h2>
<table><thead><tr><th>取法</th><th>命中</th><th>超额</th><th>每元</th><th>均码</th></tr></thead><tbody>
<tr><td>LR 六肖（24 码）</td><td>@A_LO@~@A_HI@%</td><td>+3.07~+3.60</td><td class="r">@A_RLO@~@A_RHI@%</td><td>24.4</td></tr>
<tr><td>池筛 LR 六肖（19 码）</td><td>@B_LO@~@B_HI@%</td><td>+3.17~+3.53</td><td class="g">@B_RLO@~@B_RHI@%</td><td>19.0</td></tr>
<tr><td>纯池排六肖（22 码）</td><td>@C_LO@~@C_HI@%</td><td>+2.12~+2.46</td><td class="r">@C_RLO@~@C_RHI@%</td><td>21.9</td></tr>
</tbody></table>
<div class="note">锚点 10 / 30 / 60 / 90 / 120 五组全跑，池筛六肖的每元始终为正（+1.59~+2.52），纯池排六肖始终为负。</div>
</div>

<div class="card">
<h2>分农历年（池筛六肖）</h2>
<table><thead><tr><th>农历年</th><th>期数</th><th>中</th><th>命中</th><th>覆盖</th><th>超额</th></tr></thead>
<tbody id="yt"></tbody></table>
<div class="note">2020 与 2022 两年超额只有 +0.18 / +0.22 点，几乎等于零；优势集中在 2023 之后。</div>
</div>

<div class="card">
<h2>逐期明细（池筛后每期 15~24 码，均 19 码）</h2>
<div class="tabs"><div class="tab on" data-f="all">全部</div><div class="tab" data-f="hit">只看中</div><div class="tab" data-f="miss">只看未中</div></div>
<div id="list"></div>
<div class="pg"><button id="prev">上一页</button><span class="info" id="info"></span><button id="next">下一页</button></div>
</div>

<div class="card warn">
<h2>结论</h2>
<div class="note" style="font-size:11.5px;line-height:2">
① 拿池去「排六肖」不行：池只剔 11 个码，摊到 12 肖每肖还剩 3~4 个，排名几乎没有分辨力，22 码只中 47%，每元 −1.3%。<br>
② 拿池去「筛六肖」可行：先由 LR 定出六肖，再用池把被剔的码摘掉，24 码变 19 码，每元 +1.9%，五个锚点全正。<br>
③ 但代价是命中率从 53% 掉到 42%，2020、2022 两年几乎没有超额，这条路的钱是从省码来的，不是从猜准来的。<br>
④ 另：本页的 38 码池是按「热尾 3 + 热波 1 + 热段 2 → 投票剔 11 码」复刻的，原版 export_pools.py 不在环境里，若你手上的口径不同，这套数要重跑。
</div>
</div>
</div>
<script>
var D=@DATA@;
var Y=@YEAR@;
var PER=10,pg=0,f='all',V=D.slice();
function filt(){ if(f==='hit')V=D.filter(function(x){return x[6]===1});
 else if(f==='miss')V=D.filter(function(x){return x[6]===0}); else V=D.slice();
 pg=0; draw(); }
function draw(){
 var tot=Math.ceil(V.length/PER)||1; if(pg>tot-1)pg=tot-1; if(pg<0)pg=0;
 var a=pg*PER, b=Math.min(a+PER,V.length), h='';
 for(var i=a;i<b;i++){ var r=V[i];
  h+='<div class="rw '+(r[6]?'hit':'miss')+'"><div class="l1"><span class="pp">'+r[0]+'</span>'+
     '<span class="dd">'+r[1]+'</span><span class="tt">'+r[4]+'</span><span class="ss">'+r[5]+'</span>'+
     '<span class="kk">'+(r[6]?'中':'未中')+'</span></div>'+
     '<div class="l2"><span class="gs">'+r[2]+'</span><span class="ns">'+r[3]+'</span></div></div>';
 }
 document.getElementById('list').innerHTML=h;
 document.getElementById('info').textContent=(pg+1)+' / '+tot+' 页 · 共 '+V.length+' 期';
 document.getElementById('prev').disabled=(pg===0);
 document.getElementById('next').disabled=(pg>=tot-1);
}
var yt='';Y.forEach(function(y){ var ex=(y[4]-y[5]);
 yt+='<tr><td>'+y[0]+' '+y[1]+'</td><td>'+y[2]+'</td><td>'+y[3]+'</td>'+
 '<td class="'+(y[4]>y[5]?'g':'r')+'">'+y[4].toFixed(2)+'%</td><td>'+y[5].toFixed(2)+'%</td>'+
 '<td class="'+(ex>0?'g':'r')+'">'+(ex>0?'+':'')+ex.toFixed(2)+'</td></tr>'; });
document.getElementById('yt').innerHTML=yt;
document.querySelectorAll('.tab').forEach(function(t){ t.onclick=function(){
 document.querySelectorAll('.tab').forEach(function(q){q.classList.remove('on')});
 t.classList.add('on'); f=t.getAttribute('data-f'); filt(); }; });
document.getElementById('prev').onclick=function(){ pg--; draw(); };
document.getElementById('next').onclick=function(){ pg++; draw(); };
draw();
</script></body></html>'''

for k, v in TOK.items():
    tpl = tpl.replace(k, v)
open('38码池筛六肖.html', 'w').write(tpl)
print('ok', len(tpl))
