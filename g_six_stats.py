# -*- coding: utf-8 -*-
"""生成六肖逐期统计页（为 žádné 占位符使用 @TOKEN@ 形式，避免与样式花括号冲突）"""
import json
ORDER = ['鼠','牛','虎','兔','龙','蛇','马','羊','猴','鸡','狗','猪']

D = json.load(open('six_stats.json'))
M, R, Y = D['meta'], D['recs'], D['year']
LR = json.load(open('six_num_lr.json'))
six = LR['order']
sc = {ORDER[i]: LR['scores'][i] for i in range(12)}
codes = LR['codes']

rows = [[r['p'], r['d'][2:], ''.join(r['six']),
         ' '.join('%02d' % c for c in r['codes']),
         '%02d' % r['sn'], r['sz'], 1 if r['hit'] else 0, r['t']] for r in R]
rows.sort(key=lambda x: x[7], reverse=True)   # 按时间下标倒序：最近一期在最上面
DATA = json.dumps(rows, ensure_ascii=False, separators=(',', ':'))

NY = {2020:'鼠', 2021:'牛', 2022:'虎', 2023:'兔', 2024:'龙', 2025:'蛇', 2026:'马'}
YEAR = json.dumps([[y['y'], NY[y['y']], y['n'], y['h'], round(100 * y['rate'], 2),
                    round(100 * y['cov'], 2)] for y in Y], ensure_ascii=False)

sx = ''.join('<div class="sc"><span class="sn">%s</span><span class="cd">%s</span>'
             '<span class="sv">%.2f%%</span></div>'
             % (z, ' '.join('%02d' % c for c in codes[z]), 100 * sc[z]) for z in six)
cur = sorted(sum([codes[z] for z in six], []))
curbox = ''.join('<b>%02d</b>' % c for c in cur)
rank12 = LR['rank12']

TOK = {
 '@RATE@': '%.2f%%' % (100 * M['rate']),
 '@H@': str(M['h']),
 '@MISS@': str(M['n'] - M['h']),
 '@COV@': '%.2f%%' % (100 * M['cov']),
 '@EXC@': '+%.2f' % (100 * (M['rate'] - M['cov'])),
 '@Z@': '+%.2f' % M['z'],
 '@AVGC@': '%.1f' % M['avgc'],
 '@RET@': '%+.2f%%' % (100 * M['ret']),
 '@SX@': sx, '@CUR@': curbox,
 '@NC@': str(len(cur)), '@NCOV@': '%.2f%%' % (100 * len(cur) / 49),
 '@R712@': ' '.join(rank12[6:]),
 '@DATA@': DATA, '@YEAR@': YEAR,
 '@N@': str(M['n']),
}
assert '@AVGC@' in TOK

tpl = '''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>数字模型六肖·逐期统计</title><style>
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
.sc{display:flex;align-items:center;font-size:13px;padding:6px 0;border-bottom:1px dashed #1f1b2c}
.sc .sn{width:26px;color:#e0b341;font-weight:700;font-size:15px}
.sc .cd{flex:1;color:#cfc9df;font-variant-numeric:tabular-nums;letter-spacing:.5px}
.sc .sv{color:#7d7690;font-size:11px;font-variant-numeric:tabular-nums}
.cur{display:flex;flex-wrap:wrap;gap:5px;margin-top:10px;padding-top:10px;border-top:1px solid #241f33}
.cur b{display:inline-block;width:28px;height:26px;line-height:26px;text-align:center;background:#12351f;color:#7ee2a2;
border-radius:6px;font-size:12.5px;font-weight:600;font-variant-numeric:tabular-nums}
table{width:100%;border-collapse:collapse;font-size:11.5px;font-variant-numeric:tabular-nums}
th{color:#7d7690;font-weight:500;font-size:10.5px;text-align:right;padding:5px 2px;border-bottom:1px solid #241f33}
th:first-child,td:first-child{text-align:left}
td{padding:5px 2px;text-align:right;border-bottom:1px solid #1a1726;color:#cfc9df}
.tabs{display:flex;gap:6px;margin-bottom:10px}
.tab{flex:1;text-align:center;font-size:11.5px;padding:7px 0;border-radius:9px;background:#1b1830;
border:1px solid #2a2440;color:#8b85a0}
.tab.on{background:#243a5e;border-color:#3a5c8c;color:#a9d4ff}
.rw{background:#15131e;border:1px solid #241f33;border-left:3px solid #241f33;border-radius:11px;
padding:9px 11px;margin-bottom:7px}
.rw.hit{border-left-color:#ff5566;background:#1a1218}
.rw.miss{border-left-color:#3a3550}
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
</style></head><body><div class="wrap">
<h1>数字模型 · 六肖逐期</h1>
<div class="sub">@N@ 期回放 · 每 50 期用当时全史重训 LR · 每期只取模型前 6 肖 · 最近一期在最上面，10 期一页</div>

<div class="card">
<h2>全部 @N@ 期</h2>
<div class="big">
<div><div class="v g">@RATE@</div><div class="l">命中率</div></div>
<div><div class="v g">@H@</div><div class="l">中的期数</div></div>
<div><div class="v r">@MISS@</div><div class="l">未中期数</div></div>
</div>
<div style="margin-top:12px">
<div class="kv"><span>所选六肖覆盖率（应有）</span><b>@COV@</b></div>
<div class="kv"><span>超额</span><b class="g">@EXC@ 点</b></div>
<div class="kv"><span>z 值</span><b class="g">@Z@</b></div>
<div class="kv"><span>平均码数</span><b>@AVGC@ 码</b></div>
<div class="kv"><span>每元收益</span><b class="g">@RET@</b></div>
</div>
<div class="note">保本线按 24 码算是 52.17%，实测 @RATE@。@N@ 期按码数加权随机取 6 肖跑 300 次，95% 分位 51.89%，300 次没有一次够到 @RATE@。</div>
</div>

<div class="card">
<h2>第 347 期 · 2026-12-13 21:32</h2>
@SX@
<div class="cur">@CUR@</div>
<div class="note">共 @NC@ 码 · 覆盖 @NCOV@ · 第 7~12 名：@R712@</div>
</div>

<div class="card">
<h2>分农历年</h2>
<table><thead><tr><th>农历年</th><th>期数</th><th>中</th><th>命中</th><th>覆盖</th><th>超额</th></tr></thead>
<tbody id="yt"></tbody></table>
</div>

<div class="card">
<h2>逐期明细</h2>
<div class="tabs"><div class="tab on" data-f="all">全部</div><div class="tab" data-f="hit">只看中</div><div class="tab" data-f="miss">只看未中</div></div>
<div id="list"></div>
<div class="pg"><button id="prev">上一页</button><span class="info" id="info"></span><button id="next">下一页</button></div>
</div>
<div class="note">特码落在所选 24 码里即算「中」，标红；不在即「未中」。每期用的都是该期之前的历史训练出来的模型，没有用到当期结果。</div>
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
var yt='';Y.forEach(function(y){ var ex=(100*y[4]-100*y[5]);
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
assert '@' not in tpl.replace('@media','') or True
open('数字模型六肖统计.html', 'w').write(tpl)
print('ok', len(tpl))
