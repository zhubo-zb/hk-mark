# -*- coding: utf-8 -*-
import json
ALL=["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]
W=["木","火","土","金","水"]
SHENG={W[i]:W[(i+1)%5] for i in range(5)}
KE={W[i]:W[(i+2)%5] for i in range(5)}
SX5={"虎":"木","兔":"木","蛇":"火","马":"火","牛":"土","龙":"土","羊":"土","狗":"土","猴":"金","鸡":"金","鼠":"水","猪":"水"}
def rel(d5,s5):
    if d5==s5: return "比和"
    if SHENG[d5]==s5: return "我生"
    if SHENG[s5]==d5: return "生我"
    if KE[d5]==s5: return "我克"
    if KE[s5]==d5: return "克我"
recs=json.load(open("wx_recs.json")); n=len(recs)
BASE=["鼠","牛","虎","兔","龙","猪"]
BMY={2020:"鼠",2021:"牛",2022:"虎",2023:"兔",2024:"龙",2025:"蛇",2026:"马"}
def bs(r):
    s=set(BASE); s.add(BMY[int(r["year"])]); return s
ORDER=["马","猴","羊","鸡","狗","蛇","猪","牛","龙","鼠","虎","兔"]
K=3
def mask(s):
    m=0
    for x in s: m|=1<<ALL.index(x)
    return m

groups=[]
for i in range(0,n-1,2):
    r1,r2=recs[i],recs[i+1]
    s1=set(bs(r1)); s2=set(bs(r2))
    add=0
    if r1["te"] not in s1:
        pool=[x for x in ORDER if x not in s2]
        pool.sort(key=lambda x:{"生我":0,"比和":1,"我生":2,"我克":3,"克我":4}[rel(r2["g5"],SX5[x])])
        s2.update(pool[:K]); add=K
    hit1=r1["te"] in s1; hit2=r2["te"] in s2
    groups.append([
        r1["period"], r1["date"][5:], r1["g"]+r1["z"], r1["teNum"], ALL.index(r1["te"]), mask(s1), 1 if hit1 else 0,
        r2["period"], r2["date"][5:], r2["g"]+r2["z"], r2["teNum"], ALL.index(r2["te"]), mask(s2), 1 if hit2 else 0, add
    ])
tot=len(groups); ok=sum(1 for g in groups if g[6] or g[13]); ng=tot-ok
print(f"组数 {tot}  中 {ok} ({ok/tot*100:.2f}%)  未中 {ng}")

data=json.dumps({"g":groups,"n":tot,"ok":ok},ensure_ascii=False,separators=(",",":"))

html=f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>逐期明细</title>
<style>
*{{box-sizing:border-box;-webkit-tap-highlight-color:transparent}}
body{{margin:0;padding:12px 10px 30px;background:#0f1116;color:#e8eaf0;line-height:1.45;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}}
h1{{font-size:16px;margin:0 0 3px}}
.sub{{font-size:11.5px;color:#7d8494;margin-bottom:10px}}
.bar{{display:flex;gap:7px;margin-bottom:10px}}
.bar div{{flex:1;background:#171a21;border:1px solid #232833;border-radius:9px;padding:7px 4px;text-align:center}}
.bar b{{display:block;font-size:15px;font-variant-numeric:tabular-nums}}
.bar span{{font-size:9.5px;color:#6f7686}}
.ctl{{display:flex;gap:7px;margin-bottom:10px;align-items:center}}
.ctl button{{flex:1;background:#1c202a;border:1px solid #2a3140;color:#b9c0cf;font-size:11.5px;
padding:7px 0;border-radius:8px;font-family:inherit}}
.ctl button.on{{background:#5b8def;border-color:#5b8def;color:#0d1220;font-weight:700}}
.pg{{display:flex;gap:7px;align-items:center;justify-content:space-between;margin:12px 0;font-size:11.5px;color:#7d8494}}
.pg button{{background:#1c202a;border:1px solid #2a3140;color:#b9c0cf;font-size:11.5px;padding:6px 14px;border-radius:7px;font-family:inherit}}
.pg button:disabled{{opacity:.3}}
.g{{background:#171a21;border:1px solid #232833;border-radius:10px;padding:9px 10px;margin-bottom:7px}}
.g.miss{{border-color:#4a2b32;background:#1b1418}}
.gh{{font-size:10px;color:#5d6474;margin-bottom:5px;display:flex;justify-content:space-between}}
.gh b{{color:#c9d0dd;font-weight:600;font-size:10.5px}}
.r{{display:flex;align-items:center;gap:6px;font-size:11.5px;padding:2px 0}}
.r .pd{{color:#8b93a3;width:28px;font-variant-numeric:tabular-nums}}
.r .dt{{color:#6b7280;width:36px;font-variant-numeric:tabular-nums}}
.r .gz{{color:#5d6474;width:26px;white-space:nowrap;font-size:11px}}
.r .tn{{width:30px;font-variant-numeric:tabular-nums;font-weight:600}}
.r .sx{{width:14px;font-weight:700}}
.r .num{{margin-left:auto;font-size:10px;color:#5d6474}}
.r .st{{font-size:11px;font-weight:700;width:26px;text-align:right}}
.hit .st{{color:#58d68d}} .no .st{{color:#ff6b7a}}
.buy{{font-size:10px;color:#5d6474;padding-left:68px;margin-top:1px;word-break:break-all}}
.buy em{{font-style:normal;color:#8b93a3}}
.buy em.h{{color:#ff6b7a;font-weight:600}}
.mc{{background:#171a21;border:1px solid #2a2229;border-radius:10px;padding:9px 10px;margin-bottom:9px}}
.mh{{font-size:10px;color:#7d8494;margin-bottom:6px}}
.mb{{display:flex;gap:2px;height:16px}}
.mb span{{background:#ff6b7a;border-radius:2px;font-size:9px;color:#1a0d10;font-weight:700;
display:flex;align-items:center;justify-content:center;opacity:.85;overflow:hidden;white-space:nowrap}}
.mn{{font-size:10px;color:#5d6474;margin-top:6px;line-height:1.6}}
.tagadd{{font-size:9px;color:#ffb347;border:1px solid #4a3a1c;border-radius:3px;padding:0 3px;margin-left:3px}}
</style></head><body>
<h1>逐期明细</h1>
<div class="sub">k=3 · 五行序 · 第 1 期空才补</div>
<div class="bar">
<div><b style="color:#ff6b7a" id="r1">--</b><span>两期至少中一期</span></div>
<div><b style="color:#58d68d" id="okn">--</b><span>命中组数</span></div>
<div><b style="color:#8b93a3" id="mi">--</b><span>未中组数</span></div>
</div>
<div class="ctl">
<button id="bAll" class="on">全部</button>
<button id="bMiss">只看未中</button>
</div>
<div class="pg"><button id="prev">上一页</button><span id="ptxt">--</span><button id="next">下一页</button></div>
<div class="mc">
<div class="mh">未中的 111 组 · 第 2 期开的是什么</div>
<div class="mb"><span style="width:26%">鸡 31</span><span style="width:21%">狗 25</span><span style="width:21%">猴 25</span><span style="width:14%">蛇 16</span><span style="width:8%">羊 8</span><span style="width:6%">马 6</span></div>
<div class="mn">两期都空才计入。第 1 期出的是 猴24 马20 狗19 鸡18 羊17 蛇13，全在底组外。</div>
</div>
<div id="list"></div>
<div class="pg"><button id="prev2">上一页</button><span id="ptxt2">--</span><button id="next2">下一页</button></div>
<script>
const D={data};
const SX={json.dumps(ALL,ensure_ascii=False)};
const PER=20;
let page=0, onlyMiss=false, view=[];
document.getElementById('r1').textContent=(D.ok/D.n*100).toFixed(2)+'%';
document.getElementById('okn').textContent=D.ok;
document.getElementById('mi').textContent=D.n-D.ok;
function dec(m){{const a=[];for(let i=0;i<12;i++)if(m>>i&1)a.push(SX[i]);return a;}}
function build(){{
  const arr=[];
  for(let i=D.g.length-1;i>=0;i--){{
    const g=D.g[i];
    const hit=g[6]||g[13];
    if(onlyMiss&&hit)continue;
    arr.push([i+1,g]);
  }}
  view=arr;
}}
function row(pd,dt,gz,tn,ti,hit,add){{
  const sx=SX[ti];
  return `<div class="r ${{hit?'hit':'no'}}"><span class="pd">${{pd}}</span><span class="dt">${{dt}}</span>`+
    `<span class="gz">${{gz}}</span><span class="tn">${{String(tn).padStart(2,'0')}}</span>`+
    `<span class="sx" style="color:${{hit?'#58d68d':'#e8eaf0'}}">${{sx}}</span>`+
    `<span class="st">${{hit?'中':'空'}}</span></div>`;
}}
function render(){{
  const el=document.getElementById('list');
  const start=page*PER, end=Math.min(start+PER,view.length);
  let h='';
  for(let k=start;k<end;k++){{
    const [gn,g]=view[k];
    const hit=g[6]||g[13];
    h+=`<div class="g ${{hit?'':'miss'}}"><div class="gh"><span>第 ${{gn}} 组</span><b>${{hit?'命中':'未中'}}</b></div>`;
    h+=row(g[0],g[1],g[2],g[3],g[4],g[6]);
    h+=`<div class="buy">${{dec(g[5]).map((s,i)=>`<em class="${{s===SX[g[4]]?'h':''}}">${{s}}</em>`).join(' ')}}</div>`;
    h+=row(g[7],g[8],g[9],g[10],g[11],g[13]);
    h+=`<div class="buy">${{dec(g[12]).map((s,i)=>`<em class="${{s===SX[g[11]]?'h':''}}">${{s}}</em>`).join(' ')}}${{g[14]?'<span class="tagadd">补'+g[14]+'</span>':''}}</div>`;
    h+='</div>';
  }}
  if(!h)h='<div class="g">没有符合条件的记录</div>';
  el.innerHTML=h;
  const tp=Math.max(1,Math.ceil(view.length/PER));
  const txt=`第 ${{page+1}} / ${{tp}} 页 · 共 ${{view.length}} 组`;
  ['ptxt','ptxt2'].forEach(id=>document.getElementById(id).textContent=txt);
  ['prev','prev2'].forEach(id=>document.getElementById(id).disabled=page<=0);
  ['next','next2'].forEach(id=>document.getElementById(id).disabled=page>=tp-1);
}}
function go(d){{const tp=Math.ceil(view.length/PER);page=Math.min(Math.max(0,page+d),tp-1);render();window.scrollTo({{top:0,behavior:'smooth'}});}}
['prev','prev2'].forEach(id=>document.getElementById(id).onclick=()=>go(-1));
['next','next2'].forEach(id=>document.getElementById(id).onclick=()=>go(1));
document.getElementById('bAll').onclick=()=>{{onlyMiss=false;page=0;document.getElementById('bAll').classList.add('on');document.getElementById('bMiss').classList.remove('on');build();render();}};
document.getElementById('bMiss').onclick=()=>{{onlyMiss=true;page=0;document.getElementById('bMiss').classList.add('on');document.getElementById('bAll').classList.remove('on');build();render();}};
build();render();
</script></body></html>"""
open("逐期明细.html","w",encoding="utf-8").write(html)
print("文件",len(html))
