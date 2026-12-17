import json
CMP=[("纯底组 6 肖",6.00,77.45,75.75,"dim"),
     ("旧：剔一个换本命肖",6.00,78.84,78.95,"dim"),
     ("新：不剔，直接加本命肖",6.27,80.39,82.52,"hi")]
YR=[(2020,"鼠",80.7,6),(2021,"牛",83.0,6),(2022,"虎",76.5,6),(2023,"兔",75.3,6),
    (2024,"龙",77.0,6),(2025,"蛇",83.6,7),(2026,"马",87.3,7)]
FUT=[(2027,"羊","鼠牛虎兔龙猪羊",7,"加羊"),(2028,"猴","鼠牛虎兔龙猪猴",7,"加猴"),
     (2029,"鸡","鼠牛虎兔龙猪鸡",7,"加鸡"),(2030,"狗","鼠牛虎兔龙猪狗",7,"加狗"),
     (2031,"猪","鼠牛虎兔龙猪",6,"已在，不加"),(2032,"鼠","鼠牛虎兔龙猪",6,"已在，不加")]
LAD=[("底组+本命肖（现方案）","6.27",80.39),("固定 7 肖 · 底组+马","7.00",84.72),
     ("8 肖 · +马+猴","8.00",90.77),("8 肖 · +马+蛇","8.00",90.11)]
NUM=[("鼠","07 19 31 43"),("牛","06 18 30 42"),("虎","05 17 29 41"),("兔","04 16 28 40"),
     ("龙","03 15 27 39"),("猪","08 20 32 44"),("马","01 13 25 37 49")]
D={"CMP":CMP,"YR":YR,"FUT":FUT,"LAD":LAD,"NUM":NUM}
html="""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>本命肖：不剔直接加</title>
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
td.n{font-variant-numeric:tabular-nums;text-align:right}
.hi{color:#ff6b7a}.dim{color:#7f8798}.up{color:#58d68d}
.star{color:#ffd479;font-weight:600}
.note{font-size:11px;color:#666d7d;margin-top:9px;line-height:1.75}
.box{background:#12151b;border-left:2px solid #5b8def;border-radius:6px;padding:9px 11px;margin:8px 0;font-size:12px;color:#c3c9d6}
.z{background:#1f2a3d;color:#8fb6ff;border-radius:5px;padding:1px 6px;font-size:13px;font-weight:600;display:inline-block;margin:0 3px 5px 0}
.zm{background:#3a2416;color:#ffb347;border-radius:5px;padding:1px 6px;font-size:13px;font-weight:600;display:inline-block;margin:0 3px 5px 0}
.kv{display:flex;justify-content:space-between;padding:5px 0;border-bottom:1px solid #1c212b;font-size:12px}
.kv:last-child{border:0}
</style></head><body><div class="wrap">
<h1>本命肖：不剔，直接加</h1>
<div class="sub">底组 鼠牛虎兔龙猪 · 2448 期 · 1224 组</div>

<div class="card">
<div class="ttl">改一个动作，多拿 1.55 个点</div>
<div class="desc">原来本命肖不在底组时，剔掉底组一个肖去换；现在改成不剔，直接加</div>
<table><thead><tr><th>方案</th><th class="n">肖/期</th><th class="n">全样本</th><th class="n">24-26</th></tr></thead>
<tbody id="ct"></tbody></table>
<div class="box">剔除一个 4 码肖，等于丢掉 4/49 = 8.2% 的号码；加一个肖只是多买 1 个。<b>这笔账原来算反了。</b></div>
<div class="note">新方案只在「本命肖不在底组」的年份才多一个肖（2025 蛇、2026 马），其余年份仍是 6 肖，所以平均只有 6.27 肖。</div>
</div>

<div class="card">
<div class="ttl">分年</div>
<div class="desc">2020–2024 本命肖都在底组内，2025 起才升 7 肖</div>
<table><thead><tr><th>年</th><th>本命肖</th><th>肖数</th><th class="n">两期</th></tr></thead>
<tbody id="yt"></tbody></table>
</div>

<div class="card">
<div class="ttl">下期配置（2026 马年，到 2027-02-05）</div>
<div class="desc">7 肖 29 码</div>
<div style="margin:8px 0 10px">
<span class="z">鼠</span><span class="z">牛</span><span class="z">虎</span><span class="z">兔</span><span class="z">龙</span><span class="z">猪</span><span class="zm">马</span>
</div>
<table><tbody id="nt"></tbody></table>
<div class="note">马是 2026 本命肖，独占 01 / 13 / 25 / 37 / 49，其余六肖各 4 码。合计 5 + 24 = 29 码。</div>
</div>

<div class="card">
<div class="ttl">未来年份</div>
<div class="desc">本命肖按生肖顺序推进，动作是确定的</div>
<table><thead><tr><th>年</th><th>本命肖</th><th>六肖</th><th class="n">肖数</th><th>动作</th></tr></thead>
<tbody id="ft"></tbody></table>
<div class="note">2027 春节 2 月 6 日换羊，此前仍是马年，配置不变。</div>
</div>

<div class="card">
<div class="ttl">再往上只能加肖</div>
<table><thead><tr><th>方案</th><th class="n">肖/期</th><th class="n">两期</th></tr></thead>
<tbody id="lt"></tbody></table>
</div>

<div class="note">这条路的依据是号码池结构，不是历史波动：含本命肖的七肖是 29 码，六肖是 25 码，七肖是 33 码，每一档的期望都能直接算出来。样本外 2024–2026 是 +6.77，不是拟合。</div>
</div>
<script>
const D=__DATA__;
document.getElementById('ct').innerHTML=D.CMP.map(r=>
'<tr><td class="'+r[4]+'">'+r[0]+'</td><td class="n '+r[4]+'">'+r[1].toFixed(2)+'</td>'+
'<td class="n '+r[4]+'">'+r[2].toFixed(2)+'%</td><td class="n '+r[4]+'">'+r[3].toFixed(2)+'%</td></tr>').join('');
document.getElementById('yt').innerHTML=D.YR.map(r=>
'<tr><td>'+r[0]+'</td><td>'+r[1]+'</td><td class="n dim">'+r[3]+'</td>'+
'<td class="n '+(r[3]===7?'hi':'dim')+'">'+r[2].toFixed(1)+'%</td></tr>').join('');
document.getElementById('nt').innerHTML=D.NUM.map(r=>
'<tr><td style="width:52px;color:#8fb6ff;font-weight:600">'+r[0]+'</td><td class="n dim" style="text-align:left">'+r[1]+'</td></tr>').join('');
document.getElementById('ft').innerHTML=D.FUT.map(r=>
'<tr><td>'+r[0]+'</td><td>'+r[1]+'</td><td style="color:#c3c9d6">'+r[2]+'</td>'+
'<td class="n '+(r[3]===7?'hi':'dim')+'">'+r[3]+'</td><td class="dim">'+r[4]+'</td></tr>').join('');
document.getElementById('lt').innerHTML=D.LAD.map(r=>
'<tr><td>'+r[0]+'</td><td class="n dim">'+r[1]+'</td><td class="n good">'+r[2].toFixed(2)+'%</td></tr>').join('');
</script></body></html>"""
html=html.replace("__DATA__",json.dumps(D,ensure_ascii=False))
open("本命肖不剔直接加.html","w",encoding="utf-8").write(html)
print("ok",len(html))
