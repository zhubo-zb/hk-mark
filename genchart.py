# -*- coding: utf-8 -*-
import json, math
cd=json.load(open("chartdata.json"))
roll=cd["roll"]; yr=cd["yr"]
D={"base":289,"p1":46,"p2":61,"p3":48,"miss":107}
N=551
def pc(v): return v/N*100.0

# ---------- 1 环形图 ----------
cx,cy,r,sw=180,118,70,26.0
C=2*math.pi*r
segs=[("底组6肖",D["base"],"#58d68d"),("补肖1",D["p1"],"#3fb8af"),
      ("补肖2",D["p2"],"#4a9eda"),("补肖3",D["p3"],"#8e7cc3"),("未中",D["miss"],"#ff6b7a")]
acc=0.0; rings=[]
for nm,v,col in segs:
    L=pc(v)/100*C
    rings.append('<circle cx="%d" cy="%d" r="%d" fill="none" stroke="%s" stroke-width="%.0f" '
                 'stroke-dasharray="%.2f %.2f" stroke-dashoffset="%.2f" transform="rotate(-90 %d %d)" stroke-linecap="butt"/>'
                 %(cx,cy,r,col,sw,L,C-L,-acc,cx,cy))
    acc+=L
ring_svg=('<svg viewBox="0 0 360 240" style="width:100%%;height:auto">'+ "".join(rings) +
 '<text x="180" y="112" text-anchor="middle" fill="#58d68d" font-size="26" font-weight="800">80.58%</text>'
 '<text x="180" y="132" text-anchor="middle" fill="#6f7686" font-size="9">444 / 551 组</text>'
 '</svg>')
lg="".join('<div class="lg"><i style="background:%s"></i><span class="ln">%s</span><span class="lv">%d</span><span class="lp">%.2f%%</span></div>'
           %(col,nm,v,pc(v)) for nm,v,col in segs)

# ---------- 2 补位柱状 ----------
bars=[("底组\n6肖",pc(D["base"]),48.98,"#58d68d"),("补肖1",pc(D["p1"]),8.16,"#3fb8af"),
      ("补肖2",pc(D["p2"]),8.16,"#4a9eda"),("补肖3",pc(D["p3"]),8.16,"#8e7cc3")]
X0,Y0,W,H=34,175,300,140
maxv=60.0
def bx(i): return X0+i*(W/4)+14
def bh(v): return v/maxv*H
b_svg=['<svg viewBox="0 0 360 210" style="width:100%;height:auto">']
for gy in [0,15,30,45,60]:
    y=Y0-bh(gy)
    b_svg.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#1e232d" stroke-width="1"/>'%(X0,y,X0+W,y))
    b_svg.append('<text x="%d" y="%.1f" text-anchor="end" fill="#4d5462" font-size="8">%d%%</text>'%(X0-4,y+3,gy))
for i,(nm,v,th,col) in enumerate(bars):
    x=bx(i); w=W/4-24; h=bh(v)
    b_svg.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="4" fill="%s" opacity=".9"/>'%(x,Y0-h,w,h,col))
    b_svg.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="%s" font-size="10" font-weight="700">%.2f%%</text>'%(x+w/2,Y0-h-5,col,v))
    ty=Y0-bh(th)
    b_svg.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#e0b341" stroke-width="1.2" stroke-dasharray="3 2"/>'%(x,ty,x+w,ty))
    b_svg.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#8a93a6" font-size="8">%s</text>'%(x+w/2,Y0+12,nm.replace("\n","")))
    b_svg.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#5f6675" font-size="7.5">理论%.1f%%</text>'%(x+w/2,Y0+23,th))
b_svg.append('</svg>')
barr="".join(b_svg)

# ---------- 3 分年柱 ----------
ks=sorted(yr)
X0,Y0,W,H=34,150,306,118
lo,hi=60.0,95.0
def yh(v): return Y0-(v-lo)/(hi-lo)*H
ys=['<svg viewBox="0 0 360 185" style="width:100%;height:auto">']
for gy in [60,70,80,90]:
    y=yh(gy)
    ys.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#1e232d" stroke-width="1"/>'%(X0,y,X0+W,y))
    ys.append('<text x="%d" y="%.1f" text-anchor="end" fill="#4d5462" font-size="8">%d%%</text>'%(X0-4,y+3,gy))
bw=W/len(ks)*0.56
pts=[]
for i,k in enumerate(ks):
    c,t,w2=yr[k]
    cx2=X0+W/len(ks)*(i+0.5)
    col="#58d68d" if w2>=84 else ("#e0b341" if w2>=76 else "#ff6b7a")
    ys.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="3" fill="%s" opacity=".88"/>'%(cx2-bw/2,yh(w2),bw,Y0-yh(w2),col))
    ys.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="%s" font-size="8.5" font-weight="700">%.1f</text>'%(cx2,yh(w2)-4,col,w2))
    ys.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#6f7686" font-size="8">%s</text>'%(cx2,Y0+12,k[2:]))
    pts.append((cx2,yh(w2)))
ys.append('<polyline points="%s" fill="none" stroke="#e0b341" stroke-width="1" opacity=".45"/>'%" ".join("%.1f,%.1f"%p for p in pts))
ys.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#4a9eda" stroke-width="1" stroke-dasharray="4 3"/>'%(X0,yh(80.58),X0+W,yh(80.58)))
ys.append('<text x="%d" y="%.1f" fill="#4a9eda" font-size="7.5">80.58%% 总平均</text>'%(X0+2,yh(80.58)+9))
ys.append('</svg>')
ysr="".join(ys)

# ---------- 4 滚动折线 ----------
X0,Y0,W,H=30,140,310,110
lo2,hi2=60.0,95.0
def yy(v): return Y0-(v-lo2)/(hi2-lo2)*H
ls=['<svg viewBox="0 0 360 178" style="width:100%;height:auto">']
for gy in [60,70,80,90]:
    y=yy(gy)
    ls.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#1e232d" stroke-width="1"/>'%(X0,y,X0+W,y))
    ls.append('<text x="%d" y="%.1f" text-anchor="end" fill="#4d5462" font-size="8">%d%%</text>'%(X0-4,y+3,gy))
n2=len(roll)
P=[]
for i,v in enumerate(roll):
    x=X0+W*i/(n2-1); P.append((x,yy(v)))
area="M %.1f,%.1f "%(P[0][0],Y0)+ " ".join("L %.1f,%.1f"%p for p in P) + " L %.1f,%.1f L %.1f,%.1f Z"%(P[-1][0],Y0,P[0][0],Y0)
ls.append('<path d="%s" fill="url(#g1)" opacity=".55"/>'%area)
ls.append('<polyline points="%s" fill="none" stroke="#58d68d" stroke-width="1.6"/>'%" ".join("%.1f,%.1f"%p for p in P))
ls.insert(0,'<defs><linearGradient id="g1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#58d68d" stop-opacity=".45"/><stop offset="1" stop-color="#58d68d" stop-opacity="0"/></linearGradient></defs>')
ls.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#e0b341" stroke-width="1" stroke-dasharray="4 3" opacity=".7"/>'%(X0,yy(80.58),X0+W,yy(80.58)))
for i,(idx,lab) in enumerate([(0,"最早"),(n2-1,"最新")]):
    x,y=P[idx]
    ls.append('<circle cx="%.1f" cy="%.1f" r="2.6" fill="#58d68d"/>'%(x,y))
ls.append('<text x="%d" y="%.1f" fill="#6f7686" font-size="7.5">第 1 组</text>'%(X0,Y0+12))
ls.append('<text x="%d" y="%.1f" text-anchor="end" fill="#6f7686" font-size="7.5">第 551 组</text>'%(X0+W,Y0+12))
ls.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#8a93a6" font-size="7.5">窗口 50 组</text>'%((X0+X0+W)/2,Y0+23))
ls.append('</svg>')
lsr="".join(ls)

# ---------- 5 冷热对撞 ----------
X0,Y0,W,H=50,120,270,90
def cy2(v): return Y0-(v-60)/40*H
cs=['<svg viewBox="0 0 360 162" style="width:100%;height:auto">']
for gy in [60,70,80]:
    y=cy2(gy)
    cs.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#1e232d" stroke-width="1"/>'%(X0,y,X0+W,y))
    cs.append('<text x="%d" y="%.1f" text-anchor="end" fill="#4d5462" font-size="8">%d%%</text>'%(X0-4,y+3,gy))
for i,(nm,v,col) in enumerate([("补最冷3",80.58,"#58d68d"),("补最热3",76.59,"#ff6b7a")]):
    x=X0+W*(i*0.5)+24; w=76
    cs.append('<rect x="%.1f" y="%.1f" width="%d" height="%.1f" rx="4" fill="%s" opacity=".9"/>'%(x,cy2(v),w,Y0-cy2(v),col))
    cs.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="%s" font-size="12" font-weight="800">%.2f%%</text>'%(x+w/2,cy2(v)-6,col,v))
    cs.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#8a93a6" font-size="9">%s</text>'%(x+w/2,Y0+13,nm))
cs.append('<text x="180" y="155" text-anchor="middle" fill="#4d5462" font-size="8">差额 +3.99 点 = 冷肖效应的全部身价</text>')
cs.append('</svg>')
csr="".join(cs)

CSS="""
*{box-sizing:border-box}
body{margin:0;padding:14px 11px 40px;background:#0f1116;color:#e8eaf0;line-height:1.5;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}
.wrap{max-width:760px;margin:0 auto}
h1{font-size:17px;margin:0 0 3px}
.sub{font-size:12px;color:#7d8494;margin-bottom:12px}
.hero{background:linear-gradient(135deg,#16281f,#161a20);border:1px solid #24402f;border-radius:14px;padding:15px;margin-bottom:11px;text-align:center}
.hero .n{font-size:34px;font-weight:800;color:#58d68d;font-variant-numeric:tabular-nums;letter-spacing:-1.4px;line-height:1.05}
.hero .t{font-size:11px;color:#8fa3bf;margin-top:3px}
.hero .k{display:flex;gap:5px;margin-top:10px}
.hero .k div{flex:1;background:#12161b;border-radius:8px;padding:8px 2px}
.hero .k b{display:block;font-size:14px;font-variant-numeric:tabular-nums}
.hero .k span{font-size:8.5px;color:#6f7686}
.card{background:#171a21;border:1px solid #232833;border-radius:12px;padding:12px;margin-bottom:10px}
.ttl{font-size:13px;font-weight:600;margin-bottom:4px}
.desc{font-size:10.5px;color:#767d8d;margin-bottom:8px}
.lg{display:flex;align-items:center;gap:6px;font-size:10px;padding:4px 0;border-bottom:1px solid #1c2029}
.lg i{width:9px;height:9px;border-radius:2px;flex:none}
.lg .ln{flex:1;color:#c9d0dd}
.lg .lv{width:38px;text-align:right;color:#8a93a6;font-variant-numeric:tabular-nums}
.lg .lp{width:52px;text-align:right;color:#dfe4ec;font-weight:700;font-variant-numeric:tabular-nums}
.note{font-size:10px;color:#6b7280;margin-top:8px;line-height:1.75}
"""

BODY="""
<div class="wrap">
<h1>九肖统计视图</h1>
<div class="sub">B 分支 551 组 · 全部图形化</div>

<div class="hero">
<div class="n">80.58%</div>
<div class="t">444 / 551 · 均码 36</div>
<div class="k">
<div><b>73.47%</b><span>号码理论值</span></div>
<div><b>+7.11</b><span>冷肖超额</span></div>
<div><b>+3.99</b><span>冷热差</span></div>
<div><b>3 组</b><span>最长连败</span></div>
</div>
</div>

<div class="card">
<div class="ttl">一、命中来源构成</div>
<div class="desc">环上一圈是 551 组，每块是命中的来路</div>
@@RING@@
@@LG@@
<div class="note">底组那一段最粗（52.45%），说明九肖的一半以上命中其实来自"本来就会中的 6 肖"。<br>
真正靠加肖赚到的只有 28.13%。</div>
</div>

<div class="card">
<div class="ttl">二、每块 vs 理论值</div>
<div class="desc">黄虚线是理论值（该块号码数 ÷ 49）</div>
@@BAR@@
<div class="note">补肖 2 高出虚线最明显（+2.91），补肖 1、补肖 3 几乎贴线。<br>
底组 6 肖也超了 3.47，说明"最冷的 6 个"本身就有真实溢价。</div>
</div>

<div class="card">
<div class="ttl">三、分年走势</div>
<div class="desc">蓝虚线是七年总平均 80.58%</div>
@@YS@@
<div class="note">2020 的 68.18% 是整条曲线的最低点，2025 的 86.42% 是最高。<br>
黄线是连接各年的走势，看得出整体在往上走。</div>
</div>

<div class="card">
<div class="ttl">四、滚动窗口曲线</div>
<div class="desc">每 50 组一个窗口，看短期会不会崩</div>
@@LS@@
<div class="note">101 个窗口：最低 70.00%，最高 90.00%，最新 84.00%。<br>
绿线始终在 70 以上，没有出现过塌到 60 以下的窗口。</div>
</div>

<div class="card">
<div class="ttl">五、冷 vs 热 直接对撞</div>
<div class="desc">同样 9 肖、同样 551 组，只换补法</div>
@@CS@@
<div class="note">这就是"冷肖"三个字值多少钱的全部答案：3.99 点。<br>
不是玄学，也不是运气，是七年 551 组算出来的固定差额。</div>
</div>

<div class="card">
<div class="ttl">六、结论汇总</div>
<div style="font-size:11.5px;line-height:1.95;color:#c9d0dd">
九肖 80.58% = <b style="color:#58d68d">号码多带来的 73.47%</b> + <b style="color:#e0b341">冷肖带来的 7.11</b>。<br><br>
其中冷肖那 7.11，拆成两块差不多各一半：底组 6 肖 +3.47，补 3 肖 +3.64。<br><br>
补的 3 个肖里只有补肖 2 确定有效（+2.91），补肖 1 和补肖 3 基本是概率。
</div>
</div>
</div></body></html>
"""

html=('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
      '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
      '<title>九肖统计视图</title><style>'+CSS+'</style></head><body>'+BODY)
html=html.replace("@@RING@@",ring_svg).replace("@@LG@@",lg).replace("@@BAR@@",barr)
html=html.replace("@@YS@@",ysr).replace("@@LS@@",lsr).replace("@@CS@@",csr)
open("九肖视图.html","w",encoding="utf-8").write(html)
print("ok",len(html),"unrep","@@" in html)
