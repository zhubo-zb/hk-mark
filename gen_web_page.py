import json
M=[("补肖法 · 上期未出的肖挑 6",48.67,73.86,5.87,"×"),
   ("追热法 · 上期出过的肖挑 6",46.38,71.32,5.54,"×"),
   ("平码补肖 · 6 平码未出的肖",50.18,74.43,6.00,"×"),
   ("跟随上期特肖（1+5）",50.92,75.98,6.00,"×"),
   ("避开上期特肖",51.25,75.98,6.00,"×"),
   ("固定最优组合（基准）",50.86,77.70,6.00,"基准"),
   ("本命肖校准",52.49,78.84,6.00,"√")]
T=[("特码尾数 → 下期特肖","90.9","99","0.707"),
   ("特码单双 → 下期特肖","14.9","11","0.186"),
   ("特码大小 → 下期特肖","5.7","11","0.894"),
   ("上期特肖 → 本期特肖 12×12","86.1","121","0.993")]
D={"M":M,"T":T}
html="""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>网上方法实测</title>
<style>
*{box-sizing:border-box}body{margin:0;padding:14px 12px 40px;background:#0f1116;color:#e8eaf0;line-height:1.5;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}
.wrap{max-width:880px;margin:0 auto}h1{font-size:17px;margin:0 0 4px}
.sub{font-size:12px;color:#7d8494;margin-bottom:12px}
.card{background:#171a21;border:1px solid #232833;border-radius:12px;padding:13px;margin-bottom:11px}
.ttl{font-size:13px;font-weight:600;margin-bottom:2px}.desc{font-size:11px;color:#767d8d;margin-bottom:9px}
table{width:100%;border-collapse:collapse;font-size:12px}
th,td{padding:7px 3px;border-bottom:1px solid #1c212b;text-align:left}
th{color:#767d8d;font-weight:400;font-size:10.5px}
td.n{font-variant-numeric:tabular-nums;text-align:right}
th.c,td.c{text-align:center;width:44px}
.good{color:#ff6b7a}.bad{color:#7f8798}.up{color:#58d68d}
.no{color:#6b7280}.yes{color:#58d68d;font-weight:600}
.note{font-size:11px;color:#666d7d;margin-top:9px;line-height:1.75}
.box{background:#12151b;border-left:2px solid #5b8def;border-radius:6px;padding:9px 11px;margin:8px 0;font-size:12px;color:#c3c9d6}
</style></head><body><div class="wrap">
<h1>网上方法实测</h1>
<div class="sub">2448 期 · 只用上一期信息预测本期 · 无前视</div>

<div class="card">
<div class="ttl">五类流行方法的真实成绩</div>
<div class="desc">两期口径，同底组、同肖数条件下对比</div>
<table><thead><tr><th>方法</th><th class="n">单期</th><th class="n">两期</th><th class="c">判定</th></tr></thead>
<tbody id="mt"></tbody></table>
<div class="note">判定列：✓ 有效 · 基准 = 固定组合 · × 不如固定。所有动态法都低于固定组合，<b>补肖法和追热法差得最远</b>，分别掉 3.84 和 6.38 个点。原因是它们把「上期开过什么」当成有效信息，而实际效应是 −0.14 个点，等于零。</div>
</div>

<div class="card">
<div class="ttl">统计检验</div>
<div class="desc">若真有规律，卡方应该显著</div>
<table><thead><tr><th>检验</th><th class="n">卡方</th><th class="n">df</th><th class="n">p</th></tr></thead>
<tbody id="tt"></tbody></table>
<div class="note">p 全部远大于 0.05。上期特肖 → 本期特肖的 12×12 转移表 p=0.993，等于纯随机。连肖率 7.85%，理论 8.33%，也没有粘性。</div>
</div>

<div class="card">
<div class="ttl">「上期已出的肖」到底压不压得住下期</div>
<div class="box">实测下期特肖落在本期已出肖里的比例：<b>47.12%</b><br>
按号码权重算的理论值：<b>47.26%</b><br>
差值 −0.14，z = −0.14 —— 完全在噪声里。</div>
<div class="note">所谓「上期出过的肖下期回避」，是数字巧合被大脑放大，不是机制。</div>
</div>

<div class="card">
<div class="ttl">真正有效的两条</div>
<table><thead><tr><th>方案</th><th class="n">两期至少中一期</th><th class="n">肖/期</th></tr></thead>
<tbody>
<tr><td>固定最优组合</td><td class="n bad">77.70%</td><td class="n">6.00</td></tr>
<tr><td><b>本命肖校准</b></td><td class="n good">78.84%</td><td class="n">6.00</td></tr>
<tr><td><b>条件补肖 k=2</b></td><td class="n good">85.87%</td><td class="n">6.48</td></tr>
<tr><td>条件补肖 k=3</td><td class="n good">89.54%</td><td class="n">6.71</td></tr>
<tr><td>条件补肖 k=4</td><td class="n good">93.14%</td><td class="n">6.95</td></tr>
</tbody></table>
<div class="note">一条是号码池结构（1/13/25/37/49 归本命肖，含它的六肖 25 码而非 24 码），一条是下注机制（第 1 期空掉才补）。都不是从历史波动里拟合的，样本外不掉。</div>
</div>

<div class="note">网上还说「周期表」「遗漏值」「黄金时段」。遗漏值试过 8 个窗口，最高 76.39%；周期表就是转移矩阵，p=0.993；时段与本项目数据无关。想再往上只剩加肖一条路。</div>
</div>
<script>
const D=__DATA__;
document.getElementById('mt').innerHTML=D.M.map(r=>{
 const cls=r[4]==='√'?'good':(r[4]==='基准'?'dim':'bad');
 const mark=r[4]==='√'?'<span class="yes">✓</span>':(r[4]==='基准'?'<span class="no">基准</span>':'<span class="no">×</span>');
 return '<tr><td class="'+cls+'">'+r[0]+'</td><td class="n '+cls+'">'+r[1].toFixed(2)+'%</td><td class="n '+cls+'">'+r[2].toFixed(2)+'%</td>'+
 '<td class="c">'+mark+'</td></tr>';
}).join('');
document.getElementById('tt').innerHTML=D.T.map(r=>
 '<tr><td>'+r[0]+'</td><td class="n dim">'+r[1]+'</td><td class="n dim">'+r[2]+'</td><td class="n no">'+r[3]+'</td></tr>').join('');
</script></body></html>"""
html=html.replace("__DATA__",json.dumps(D,ensure_ascii=False))
open("网上方法实测.html","w",encoding="utf-8").write(html)
print("ok",len(html))
