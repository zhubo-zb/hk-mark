# -*- coding: utf-8 -*-
import json
from collections import Counter
ao=sorted(json.load(open("ao_all.json")),key=lambda r:(r["lotteryDate"],int(r["period"])))
recs=[int(r["ns"]) for r in ao]; N=len(recs)
def pool(sub,w=120):
    allc=Counter(sub); wc=Counter(sub[-w:])
    def tc(t): return sum(wc[x] for x in (10,20,30,40)) if t==0 else sum(wc[x] for x in range(t,50,10))
    order=sorted(range(10),key=lambda t:(-tc(t),t)); tier={t:j for j,t in enumerate(order)}
    return sorted(sorted(range(1,50),key=lambda x:(tier[x%10],-allc[x],x))[:13])
rows=[]
for t in range(201,N):
    p=pool(recs[:t]); te=recs[t]; r=ao[t]
    rows.append(dict(pd=r["period"],d=r["lotteryDate"],te=te,sx=r["numberList"][6].get("shengXiao",""),
                     pool=p,hit=te in p))
# 连错计数
cur=0
for i,x in enumerate(rows):
    if x["hit"]: cur=0; x["fail"]=0
    else: cur+=1; x["fail"]=cur
tot=len(rows); h=sum(1 for x in rows if x["hit"])
rate=h/tot*100
CSS="""
*{margin:0;padding:0;box-sizing:border-box}
body{background:#0b0a10;color:#e8e4f0;font-family:-apple-system,"PingFang SC",sans-serif;font-size:13px;padding:12px 10px 40px}
.hd{font-size:20px;font-weight:800}
.sub{color:#8b849e;font-size:12px;margin-top:4px;line-height:1.55}
.stat{display:flex;gap:7px;margin:12px 0 10px}
.st{flex:1;background:#15131e;border:1px solid #262233;border-radius:11px;padding:9px 4px;text-align:center}
.st b{display:block;font-size:17px;font-weight:800}
.st span{display:block;font-size:10.5px;color:#8b849e;margin-top:2px}
.tb{display:flex;gap:6px;margin-bottom:9px;position:sticky;top:0;background:#0b0a10;padding:6px 0;z-index:5}
.btn{flex:1;padding:7px 0;text-align:center;border-radius:8px;background:#1b1826;color:#a9a2bc;font-size:12px;border:1px solid #2a2638;cursor:pointer}
.btn.on{background:#2a2440;color:#e8e4f0;border-color:#4a3f6e}
.row{background:#15131e;border-radius:10px;padding:8px 9px;margin-bottom:6px;border-left:3px solid #3a2430;content-visibility:auto;contain-intrinsic-size:auto 74px}
.row.h{border-left-color:#58d68d}
.l1{display:flex;align-items:baseline;gap:7px}
.pd{font-size:12px;color:#8b849e;font-variant-numeric:tabular-nums}
.dt{font-size:11px;color:#6f6885}
.sp{flex:1}
.te{font-size:14px;font-weight:800;font-variant-numeric:tabular-nums}
.tg{font-size:10.5px;padding:1px 6px;border-radius:6px;font-weight:700}
.tg.y{background:#1c3a28;color:#58d68d}
.tg.n{background:#3a1c22;color:#ff6b7a}
.po{font-size:11px;color:#7f7894;margin-top:4px;letter-spacing:.3px;font-variant-numeric:tabular-nums;line-height:1.5}
.hitn{color:#58d68d;font-weight:700;background:#1c3a28;border-radius:3px;padding:0 2px}
.lg{color:#8b849e;font-size:11px;margin:9px 0}
"""
B=[f"<div class='hd'>尾数版 · 每期中奖情况</div>",
f"<div class='sub'>近 120 期热尾 + 尾内按累计频次取 13 码 · walk-forward 2247 期<br>每期用当期之前的历史算池，不偷看当期结果</div>",
"<div class='stat'>",
f"<div class='st'><b class='g'>{tot}</b><span>总期数</span></div>",
f"<div class='st'><b style='color:#58d68d'>{h}</b><span>中</span></div>",
f"<div class='st'><b style='color:#ff6b7a'>{tot-h}</b><span>未中</span></div>",
f"<div class='st'><b class='y'>{rate:.2f}%</b><span>命中率</span></div>",
"</div>",
f"<div class='lg'>平衡线 28.26%（13/46）· 每元 {rate-13/46*100:+.2f}% · 绿色数字＝命中的那一码</div>",
"<div class='tb'><div class='btn on' data-f='all'>全部</div><div class='btn' data-f='h'>只看中</div><div class='btn' data-f='n'>只看未中</div></div>"]
for x in reversed(rows):
    cls="row h" if x["hit"] else "row"
    tag="<span class='tg y'>中</span>" if x["hit"] else "<span class='tg n'>未中</span>"
    st=""
    if not x["hit"] and x["fail"]>0:
        st=f"<span style='color:#ff6b7a;font-size:10.5px'>第 {x['fail']} 连</span>"
    ps=" ".join((f"<span class='hitn'>{n:02d}</span>" if n==x["te"] else f"{n:02d}") for n in x["pool"])
    B.append(f"<div class='{cls}' data-k='{'h' if x['hit'] else 'n'}'>"
             f"<div class='l1'><span class='pd'>{x['pd']}期</span><span class='dt'>{x['d'][5:]}</span><span class='sp'></span>"
             f"<span class='te'>特 {x['te']:02d}</span><span style='font-size:11px;color:#8b849e'>{x['sx']}</span>{tag}</div>"
             f"<div class='po'>{ps}</div>{('<div style=\"margin-top:3px\">'+st+'</div>') if st else ''}</div>")
JS="""<script>
document.querySelectorAll('.btn').forEach(function(b){b.onclick=function(){
document.querySelectorAll('.btn').forEach(function(x){x.classList.remove('on')});
b.classList.add('on');var f=b.dataset.f;
document.querySelectorAll('.row').forEach(function(r){
r.style.display=(f==='all'||r.dataset.k===f)?'':'none';
});
window.scrollTo(0,0);};});
</script>"""
html="<html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><style>"+CSS+"</style></head><body>"+"\n".join(B)+JS+"</body></html>"
open("尾数版逐期命中.html","w",encoding="utf-8").write(html)
print("ok",tot,h,f"{rate:.2f}",len(html))
