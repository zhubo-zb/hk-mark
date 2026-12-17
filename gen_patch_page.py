import json
L=[(0,78.84,6.00),(1,82.60,6.24),(2,85.87,6.48),(3,89.54,6.71),(4,93.14,6.95),(5,96.49,7.19)]
YR=[(2020,80.7,86.2),(2021,83.0,87.9),(2022,76.5,85.2),(2023,75.3,83.0),
    (2024,77.0,85.8),(2025,79.2,88.5),(2026,80.7,84.3)]
OOS=[(0,78.95,78.95,6.00),(1,78.95,81.95,6.24),(2,78.95,85.53,6.48),
     (3,78.95,88.35,6.71),(4,78.95,91.54,6.95)]
D={"L":L,"YR":YR,"OOS":OOS}
html="""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>两期至少中一期</title>
<style>
*{box-sizing:border-box}body{margin:0;padding:14px 12px 40px;background:#0f1116;color:#e8eaf0;line-height:1.5;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}
.wrap{max-width:880px;margin:0 auto}h1{font-size:17px;margin:0 0 4px}
.sub{font-size:12px;color:#7d8494;margin-bottom:12px}
.card{background:#171a21;border:1px solid #232833;border-radius:12px;padding:13px;margin-bottom:11px}
.ttl{font-size:13px;font-weight:600;margin-bottom:2px}.desc{font-size:11px;color:#767d8d;margin-bottom:9px}
table{width:100%;border-collapse:collapse;font-size:12px}
th,td{padding:7px 3px;border-bottom:1px solid #1c212b;text-align:left;white-space:nowrap}
th{color:#767d8d;font-weight:400;font-size:10.5px}
td.n{font-variant-numeric:tabular-nums}
.good{color:#ff6b7a}.dim{color:#7f8798}.up{color:#58d68d}
.star{color:#ffd479;font-weight:600}
.note{font-size:11px;color:#666d7d;margin-top:9px;line-height:1.75}
.box{background:#12151b;border-left:2px solid #5b8def;border-radius:6px;padding:9px 11px;margin:8px 0;font-size:12px;color:#c3c9d6}
.z{background:#1f2a3d;color:#8fb6ff;border-radius:5px;padding:1px 5px;font-size:12px;font-weight:600;margin-right:3px;display:inline-block}
</style></head><body><div class="wrap">
<h1>两期至少中一期：阶梯</h1>
<div class="sub">2448 期 · 1224 组 · 底组按本命肖每年校准</div>

<div class="card">
<div class="ttl">一句话规则</div>
<div class="desc">第 1 期按六肖下注；<b>第 1 期没中，第 2 期才补肖</b>；第 1 期中了就不补，省钱</div>
<div class="box">补肖只在第 1 期开奖后发生，第 2 期开奖前完全来得及，属于实时可执行的动作，不是补历史。</div>
<div class="note">第 1 期的六肖永远是 6 个，只有第 1 期空掉的那一半组，第 2 期才扩成 8 个。<br>
所以平均每期只多 0.48 肖，却把「至少中一期」从 78.84% 拉到 85.87%。</div>
</div>

<div class="card">
<div class="ttl">阶梯表</div>
<div class="desc">k = 第 1 期空掉时，第 2 期补几个肖</div>
<table><thead><tr><th>k</th><th>第2期肖数</th><th>至少中一期</th><th>均肖/期</th><th>增幅</th></tr></thead>
<tbody id="lt"></tbody></table>
<div class="note">k=2 是拐点：85.87%，均 6.48 肖。再往上每多一个肖约 +3.5 个点，但成本线性涨。</div>
</div>

<div class="card">
<div class="ttl">分年（k=2）</div>
<div class="desc">七年全部为正，没有靠某一年撑着</div>
<table><thead><tr><th>年</th><th>六肖</th><th>补2肖</th><th>差</th></tr></thead>
<tbody id="yt"></tbody></table>
</div>

<div class="card">
<div class="ttl">样本外</div>
<div class="desc">底组和补肖顺序只用 2020–2023 定，2024–2026 三年纯验证</div>
<table><thead><tr><th>k</th><th>2024-26 六肖</th><th>2024-26 补肖</th><th>均肖/期</th></tr></thead>
<tbody id="ot"></tbody></table>
<div class="note">k=2 样本外 85.53%，与全样本 85.87% 只差 0.34 —— 这条不是拟合出来的。</div>
</div>

<div class="card">
<div class="ttl">现在怎么用（2026 马年，到 2027 春节）</div>
<div class="desc">底组已按本命肖校准成含「马」</div>
<div style="margin:8px 0"><span class="z">鼠</span><span class="z">牛</span><span class="z">虎</span><span class="z">兔</span><span class="z">龙</span><span class="z">马</span>
<span style="color:#767d8d;font-size:11px">← 第 1 期，6 肖</span></div>
<div style="margin:8px 0"><span class="z">鼠</span><span class="z">牛</span><span class="z">虎</span><span class="z">兔</span><span class="z">龙</span><span class="z">马</span><span class="z" style="background:#3a2416;color:#ffb347">羊</span><span class="z" style="background:#3a2416;color:#ffb347">狗</span>
<span style="color:#767d8d;font-size:11px">← 第 1 期没中时才用，8 肖</span></div>
<div class="note">第 1 期中了就停在 6 肖，不要因为手痒去补。</div>
</div>

<div class="note">更早试过的路都在这条线之下：固定六肖最优 77.70%，组合对 78.76% 属过拟合；一律给第 2 期加 1 肖是 82.03%（均 6.49 肖），同样肖数下不如这里 k=1 的 82.60%。</div>
</div>
<script>
const D=__DATA__;
let prev=null;
document.getElementById('lt').innerHTML=D.L.map(r=>{
 const d=prev===null?'—':'+'+(r[1]-prev).toFixed(2);
 const hi=r[0]===2?'star':'';
 prev=r[1];
 return '<tr><td class="'+hi+'">'+r[0]+'</td><td class="n dim '+(r[0]===0?'':'')+'">'+(r[0]===0?'6':6+r[0])+' 肖</td>'+
 '<td class="n '+hi+'">'+r[1].toFixed(2)+'%</td><td class="n dim">'+r[2].toFixed(2)+'</td>'+
 '<td class="n up">'+d+'</td></tr>';
}).join('');
document.getElementById('yt').innerHTML=D.YR.map(r=>
 '<tr><td>'+r[0]+'</td><td class="n dim">'+r[1].toFixed(1)+'%</td><td class="n good">'+r[2].toFixed(1)+'%</td>'+
 '<td class="n up">+'+(r[2]-r[1]).toFixed(1)+'</td></tr>').join('');
document.getElementById('ot').innerHTML=D.OOS.map(r=>
 '<tr><td>'+r[0]+'</td><td class="n dim">'+r[1].toFixed(2)+'%</td><td class="n '+(r[0]===2?'star':'good')+'">'+r[2].toFixed(2)+'%</td>'+
 '<td class="n dim">'+r[3].toFixed(2)+'</td></tr>').join('');
</script></body></html>"""
html=html.replace("__DATA__",json.dumps(D,ensure_ascii=False))
open("两期至少中一期.html","w",encoding="utf-8").write(html)
print("ok",len(html))
