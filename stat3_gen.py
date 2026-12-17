# -*- coding: utf-8 -*-
"""生成「三档统计版」页面：38 / 28 / 24 码 全历史 + 分年 + 逐期明细；供自动更新流水线调用。"""
import json

M38 = json.load(open('m38_auto.json', encoding='utf-8'))
M28 = json.load(open('m28_auto.json', encoding='utf-8'))
M24 = json.load(open('m24_auto.json', encoding='utf-8'))

AO = json.load(open('ao_draws.json', encoding='utf-8'))


def load(d):
    rows = []
    for y, p, sp, codes in d['hist']:
        l = [int(x) for x in str(codes).split() if x]
        rows.append({'y': int(y), 'p': int(p), 'sp': int(sp), 'c': l,
                     'ok': ('%02d' % int(sp)) in ['%02d' % x for x in l]})
    return rows


R38, R28, R24 = load(M38), load(M28), load(M24)
assert len(R38) == len(R28) == len(R24), (len(R38), len(R28), len(R24))

TAIL = AO[-len(R38):]

trip = []
prev_miss = True
for i, (a, b, c) in enumerate(zip(R38, R28, R24)):
    assert a['p'] == b['p'] == c['p'], (a['p'], b['p'])
    assert a['sp'] == int(TAIL[i]['sp']), (a['p'], a['sp'], TAIL[i]['sp'])
    date = str(TAIL[i]['date'])[:10]
    trip.append({'p': a['p'], 'sp': a['sp'], 'c38': a['c'], 'c28': b['c'], 'c24': c['c'],
                 'k38': a['ok'], 'k28': b['ok'], 'k24': c['ok'],
                 'rsq': 0 if prev_miss else 1, 'cy': date[:4], 'date': date})
    prev_miss = not b['ok']


def stats(rows, key):
    n = len(rows)
    hit = sum(1 for r in rows if r[key])
    cd = sum(len(r['c' + key[1:]]) for r in rows)
    return {'n': n, 'hit': hit, 'rate': round((hit * 100.0 / n) if n else 0.0, 2),
            'avg': round((cd / n) if n else 0.0, 2)}


CYS = sorted(set(r['cy'] for r in trip))
STAT = {}
for name, key in (('38', 'k38'), ('28', 'k28'), ('24', 'k24')):
    d = {'all': stats(trip, key)}
    for w in (330, 600, 1000):
        d['w%d' % w] = stats(trip[-w:], key)
    for yr in CYS:
        d['y' + yr] = stats([r for r in trip if r['cy'] == yr], key)
    STAT[name] = d

RESC = {'base': stats([r for r in trip if r['rsq'] == 1], 'k28'),
        'resc': stats([r for r in trip if r['rsq'] == 0], 'k28')}

meta28, meta38, meta24 = M28['meta'], M38['meta'], M24['meta']
cur = int(meta28['pend_p'])
next28 = M28['next'].get(str(cur), '')
next38 = M38['next'].get(str(cur), '')
next24 = M24['next'].get(str(cur), '')

rows_out = []
for r in trip:
    rows_out.append([r['cy'], r['p'], r['sp'], ' '.join('%02d' % x for x in r['c28']),
                     1 if r['k38'] else 0, 1 if r['k28'] else 0, 1 if r['k24'] else 0,
                     1 if r['rsq'] else 0, r['date']])


def cs(s):
    return ' '.join(('%02d' % int(t)) for t in s.split() if t) if s else '—'


def lc(s):
    return len([t for t in s.split() if t]) if s else 0


HTML = """<!doctype html><html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>澳彩特码 · 三档模型统计版</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#12101a;color:#e9e4f2;font:14px/1.6 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif;padding:14px}
.wrap{max-width:1080px;margin:0 auto}
h1{font-size:19px;font-weight:800;margin-bottom:4px}
.sub{color:#8a7fa8;font-size:12px;margin-bottom:14px}
.card{background:#1b1826;border:1px solid #302a44;border-radius:12px;padding:12px 14px;margin-bottom:12px}
.kv{display:flex;flex-wrap:wrap;gap:8px 18px;font-size:12px;color:#b7addc;font-variant-numeric:tabular-nums}
.kv b{color:#e8b64c}
.lab{color:#8a7fa8;font-size:12px;display:block;margin-bottom:6px}
.big{font-size:14px;font-weight:800;margin-top:10px}
.cd{font-family:ui-monospace,Menlo,Consolas,monospace;letter-spacing:.4px;word-spacing:3px;color:#ffe27a;font-size:14px;line-height:1.9}
table{width:100%;border-collapse:collapse;font-size:11.5px;font-variant-numeric:tabular-nums}
th,td{border-bottom:1px solid #262038;padding:4px 5px;text-align:center;white-space:nowrap}
th{color:#9c92c4;font-weight:600}
td.ok{color:#7fd8a0;font-weight:700}td.no{color:#ff8a65;font-weight:700}
td.buy{text-align:left;font-family:ui-monospace,Menlo,Consolas,monospace;white-space:normal;word-spacing:2px;font-size:10.5px;color:#cfc6ea}
.g{color:#7fd8a0}.r{color:#ff8a65}
.btn{background:#2b2340;border:1px solid #433a5e;color:#cfc6ea;border-radius:8px;padding:6px 12px;font-size:12px}
</style></head><body><div class="wrap">
<h1>澳彩特码 · 三档模型统计版</h1>
<div class="sub">38 码（模型排序）／28 码（上期平码入池）／24 码（稳健档）· 严格滚动回测、无前视 · 数据更新 __ASOF__ <button class="btn" style="margin-left:8px;padding:2px 10px;font-size:11px" onclick="hardReload()">重载</button></div>

<div class="card"><span class="lab">全历史概览（__N__ 期 · __FIRST__ 至 __LAST__）</span><div class="kv" id="topkv"></div></div>

<div class="card"><span class="lab">2026 年</span><div class="kv" id="y26"></div></div>

<div class="card"><span class="lab">第 __P__ 期 · 待开</span>
<div class="big" style="color:#8fc7ff">38 码 <span style="font-size:12px;color:#8a7fa8">__L38__ 枚</span></div><div class="cd">__C38__</div>
<div class="big" style="color:#e8b64c">28 码 <span style="font-size:12px;color:#8a7fa8">__L28__ 枚</span></div><div class="cd">__C28__</div>
<div class="big" style="color:#9fd8b0">24 码 <span style="font-size:12px;color:#8a7fa8">__L24__ 枚</span></div><div class="cd">__C24__</div>
</div>

<div class="card"><span class="lab">分年命中（期 · 中/未 · 命中率）</span>
<table id="ytab"><thead><tr><th>年</th><th>38 码</th><th>28 码</th><th>24 码</th></tr></thead><tbody></tbody></table></div>

<div class="card"><span class="lab">滚动窗口</span>
<table id="wtab"><thead><tr><th>窗口</th><th>38 码</th><th>28 码</th><th>24 码</th></tr></thead><tbody></tbody></table></div>

<div class="card"><span class="lab">28 码 基础档 / 救援档（上期未中即救援）</span><div class="kv" id="resc"></div></div>

<div class="card"><span class="lab">逐期明细（倒序 · 最近 60 期）</span>
<div style="margin-bottom:8px"><button class="btn" id="more">展开全部 __N__ 期</button></div>
<table id="det"><thead><tr><th>日期</th><th>期</th><th>实开</th><th>38</th><th>28</th><th>24</th><th>28 码买号</th></tr></thead><tbody></tbody></table></div>
</div>
<script>
var R=__ROWS__;
var S=__STAT__;
var RS=__RESC__;
var LIMIT=60;
function hardReload(){try{var u=location.href.split('#')[0];location.replace(u+(u.indexOf('?')<0?'?':'&')+'rv='+Date.now());}catch(e){try{location.reload();}catch(_e){}}}
var DV='__ASOF__';
function autoFresh(){try{var _k='dv_chk_s1';var _t=parseInt(localStorage.getItem(_k)||'0',10)||0;if(Date.now()-_t<10800000)return;localStorage.setItem(_k,String(Date.now()));var _self=location.href.split('#')[0].split('?')[0];if(!/^https?:/.test(_self))return;fetch(_self+'?dv='+Date.now(),{cache:'no-store'}).then(function(r){return r.ok?r.text():null;}).then(function(t){if(!t)return;var _m=/var DV='([^']+)'/.exec(t);if(_m&&_m[1]&&_m[1]!==DV){location.replace(_self+'?rv='+Date.now());}}).catch(function(){});}catch(e){}}
try{setTimeout(autoFresh,2500);}catch(e){}
function f(x){return x.toFixed(2)+'%';}
function ln(k,nm){var a=S[k].all,w1=S[k].w330,w2=S[k].w600;
 return '<span><b>'+nm+'</b> '+a.n+' 期 · 中 '+a.hit+' / 未 '+(a.n-a.hit)+' · <span class="'+(a.rate>=80?'g':'r')+'">'+f(a.rate)+'</span> · 均 '+a.avg.toFixed(2)+' 码 · 平衡赔率 '+(a.avg/(a.hit/a.n)).toFixed(1)+'</span>'
  +'<span style="color:#8a7fa8">近330 '+f(w1.rate)+' · 近600 '+f(w2.rate)+'</span>';}
document.getElementById('topkv').innerHTML=ln('38','38 码')+ln('28','28 码')+ln('24','24 码');

function y26(k,nm){var o=S[k].y2026;if(!o)return '<span><b>'+nm+'</b> 无数据</span>';
 return '<span><b>'+nm+'</b> '+o.n+' 期 · 中 '+o.hit+' / 未 '+(o.n-o.hit)+' · <span class="'+(o.rate>=80?'g':'r')+'">'+f(o.rate)+'</span> · 均 '+o.avg.toFixed(2)+' 码</span>';}
document.getElementById('y26').innerHTML=y26('38','38 码')+y26('28','28 码')+y26('24','24 码');

var tb='';Object.keys(S['38']).filter(function(k){return /^y\\d{4}/.test(k);}).sort().forEach(function(k){
 tb+='<tr><td>'+k.slice(1)+'</td>';
 ['38','28','24'].forEach(function(m){var o=S[m][k];tb+='<td>'+o.n+' · '+o.hit+'/'+(o.n-o.hit)+' · <span class="'+(o.rate>=80?'g':'r')+'">'+f(o.rate)+'</span></td>';});
 tb+='</tr>';});
document.querySelector('#ytab tbody').innerHTML=tb;

var wb='';[330,600,1000].forEach(function(w){wb+='<tr><td>近 '+w+' 期</td>';
 ['38','28','24'].forEach(function(m){var o=S[m]['w'+w];wb+='<td>'+o.hit+' / '+o.n+' · <span class="'+(o.rate>=80?'g':'r')+'">'+f(o.rate)+'</span></td>';});
 wb+='</tr>';});
document.querySelector('#wtab tbody').innerHTML=wb;

document.getElementById('resc').innerHTML=
 '<span><b>基础档</b> '+RS.base.n+' 期 · 中 '+RS.base.hit+' · <span class="g">'+f(RS.base.rate)+'</span> · 均 '+RS.base.avg.toFixed(2)+' 码</span>'
 +'<span><b>救援档</b> '+RS.resc.n+' 期 · 中 '+RS.resc.hit+' · <span class="r">'+f(RS.resc.rate)+'</span> · 均 '+RS.resc.avg.toFixed(2)+' 码</span>';

function p2(x){return ('0'+x).slice(-2);}
function draw(){
 var tb='',start=Math.max(0,R.length-LIMIT);
 for(var i=R.length-1;i>=start;i--){var r=R[i];
  tb+='<tr><td>'+r[8]+'</td><td>'+r[1]+'</td><td>'+p2(r[2])+'</td>'
   +'<td class="'+(r[4]?'ok':'no')+'">'+(r[4]?'中':'未')+'</td>'
   +'<td class="'+(r[5]?'ok':'no')+'">'+(r[5]?'中':'未')+'</td>'
   +'<td class="'+(r[6]?'ok':'no')+'">'+(r[6]?'中':'未')+'</td>'
   +'<td class="buy">'+r[3]+'</td></tr>';}
 document.querySelector('#det tbody').innerHTML=tb;}
draw();
var btn=document.getElementById('more');
btn.addEventListener('click',function(){LIMIT=R.length;draw();btn.textContent='已展开全部 '+R.length+' 期';btn.disabled=true;});
</script></body></html>"""

HTML = (HTML.replace('__ASOF__', meta38['asof'] + '（自动刷新）')
            .replace('__N__', str(len(trip)))
            .replace('__FIRST__', trip[0]['date'] or '2020')
            .replace('__LAST__', trip[-1]['date'] or '')
            .replace('__P__', str(cur))
            .replace('__C38__', cs(next38)).replace('__L38__', str(lc(next38)))
            .replace('__C28__', cs(next28)).replace('__L28__', str(lc(next28)))
            .replace('__C24__', cs(next24)).replace('__L24__', str(lc(next24)))
            .replace('__ROWS__', json.dumps(rows_out, ensure_ascii=False, separators=(',', ':')))
            .replace('__STAT__', json.dumps(STAT, ensure_ascii=False, separators=(',', ':')))
            .replace('__RESC__', json.dumps(RESC, ensure_ascii=False, separators=(',', ':'))))

open('三档统计版.html', 'w', encoding='utf-8').write(HTML)
print('ok', len(HTML), 'rows', len(trip),
      '38 ' + '%.2f' % STAT['38']['all']['rate'],
      '28 ' + '%.2f' % STAT['28']['all']['rate'],
      '24 ' + '%.2f' % STAT['24']['all']['rate'])
