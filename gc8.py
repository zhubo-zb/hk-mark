# -*- coding: utf-8 -*-
import json
d=json.load(open("h8.json")); c=json.load(open("c8.json"))
T=d["T"];base=d["base"];a1=d["a1"];a2=d["a2"];no=d["no"];hit=d["hit"];hitH=d["hitH"]
yr=d["yr"]; dd=d["dd"]; mx=d["mx"]
P=lambda v,w=360,h=200: 0  # 占位

def hbar():
    segs=[("基础 6 肖",base,"#58d68d"),("补肖 1",a1,"#3fb8af"),("补肖 2",a2,"#4a9eda"),("未中",no,"#ff6b7a")]
    s=['<svg viewBox="0 0 360 92" style="width:100%;height:auto">']
    x=0; Wd=330
    for nm,v,col in segs:
        w=v/T*Wd
        s.append('<rect x="%.1f" y="18" width="%.1f" height="34" fill="%s" opacity=".92"/>'%(x,w,col))
        if w>28:
            s.append('<text x="%.1f" y="40" text-anchor="middle" fill="#0f1116" font-size="9" font-weight="700">%d</text>'%(x+w/2,v))
        x+=w
    s.append('<rect x="0" y="18" width="%d" height="34" fill="none" stroke="#2a3040" stroke-width="1" rx="4"/>'%Wd)
    # 图例两行
    lx=0
    for i,(nm,v,col) in enumerate(segs):
        cx=(i%2)*170; cy=68 if i<2 else 84
        s.append('<rect x="%d" y="%d" width="9" height="9" rx="2" fill="%s"/>'%(cx,cy-7,col))
        s.append('<text x="%d" y="%d" fill="#9aa2b2" font-size="9">%s %.2f%%（%d）</text>'%(cx+13,cy,nm,v/T*100,v))
    s.append('</svg>')
    return "".join(s)

def theo():
    blocks=[("基础6肖",49.47,52.45),("补肖1",8.16,8.35),("补肖2",8.16,11.07),("8肖合计",65.80,71.87)]
    X0,Y0,W,H=42,26,300,120
    lo,hi=0,80
    yv=lambda v: Y0+H-(v-lo)/(hi-lo)*H
    s=['<svg viewBox="0 0 360 210" style="width:100%;height:auto">']
    for gv in [0,20,40,60,80]:
        y=yv(gv); s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#1e232d"/>'%(X0,y,X0+W,y))
        s.append('<text x="%d" y="%.1f" text-anchor="end" fill="#4d5462" font-size="8">%d%%</text>'%(X0-4,y+3,gv))
    step=W/4; bw=step*0.22
    for i,(nm,th,ac) in enumerate(blocks):
        cx=X0+step*(i+0.5)
        for j,(v,col) in enumerate([(th,"#3a4152"),(ac,"#58d68d")]):
            x=cx-bw*1.1+j*bw*1.15
            s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="2" fill="%s"/>'%(x,yv(v),bw,Y0+H-yv(v),col))
        s.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#8a93a6" font-size="7.5">%.1f</text>'%(cx+bw*0.6,yv(ac)-3,ac))
        s.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#6f7686" font-size="8">%s</text>'%(cx,Y0+H+12,nm))
    s.append('<rect x="%d" y="186" width="9" height="9" rx="2" fill="#3a4152"/><text x="%d" y="194" fill="#8a93a6" font-size="8.5">号码数量理论值</text>'%(X0+2,X0+15))
    s.append('<rect x="%d" y="186" width="9" height="9" rx="2" fill="#58d68d"/><text x="%d" y="194" fill="#8a93a6" font-size="8.5">实测</text>'%(X0+108,X0+121))
    s.append('</svg>')
    return "".join(s)

def hotcold():
    X0,Y0,W,H=70,26,240,120
    yv=lambda v: Y0+H-(v-55)/(80-55)*H
    s=['<svg viewBox="0 0 360 176" style="width:100%;height:auto">']
    for gv in [60,65,70,75]:
        y=yv(gv); s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#1e232d"/>'%(X0,y,X0+W,y))
        s.append('<text x="%d" y="%.1f" text-anchor="end" fill="#4d5462" font-size="8">%d%%</text>'%(X0-4,y+3,gv))
    for i,(nm,v,col) in enumerate([("补最冷2",hit/T*100,"#58d68d"),("补最热2",hitH/T*100,"#ff6b7a")]):
        cx=X0+W/2*(i+0.5); bw=54
        s.append('<rect x="%.1f" y="%.1f" width="%d" height="%.1f" rx="4" fill="%s" opacity=".92"/>'%(cx-bw/2,yv(v),bw,Y0+H-yv(v),col))
        s.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="%s" font-size="11" font-weight="700">%.2f%%</text>'%(cx,yv(v)-6,col,v))
        s.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#6f7686" font-size="8.5">%s</text>'%(cx,Y0+H+13,nm))
    # 差值括号
    s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#e0b341" stroke-width="1.2"/>'%(X0+W/2+30,yv(hit/T*100),X0+W/2+62,yv(hit/T*100)))
    s.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#e0b341" font-size="10" font-weight="700">+6.35</text>'%(X0+W/2+30+16,yv(hit/T*100)-8))
    s.append('</svg>')
    return "".join(s)

def year():
    ks=sorted(yr); X0,Y0,W,H=40,24,300,120
    yv=lambda v: Y0+H-(v-45)/(82-45)*H
    s=['<svg viewBox="0 0 360 176" style="width:100%;height:auto">']
    for gv in [50,60,70,80]:
        y=yv(gv); s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#1e232d"/>'%(X0,y,X0+W,y))
        s.append('<text x="%d" y="%.1f" text-anchor="end" fill="#4d5462" font-size="8">%d%%</text>'%(X0-4,y+3,gv))
    bw=W/len(ks)*0.5
    for i,k in enumerate(ks):
        t,cc=yr[k]; v=cc/t*100
        cx=X0+W/len(ks)*(i+0.5)
        col="#58d68d" if v>=72 else ("#e0b341" if v>=60 else "#ff6b7a")
        s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="3" fill="%s" opacity=".92"/>'%(cx-bw/2,yv(v),bw,Y0+H-yv(v),col))
        s.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="%s" font-size="8" font-weight="700">%.1f</text>'%(cx,yv(v)-4,col,v))
        s.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#6f7686" font-size="8">%s</text>'%(cx,Y0+H+12,k[2:]))
    s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#e0b341" stroke-width="1" stroke-dasharray="4 3"/>'%(X0,yv(68.08),X0+W,yv(68.08)))
    s.append('<text x="%d" y="%.1f" fill="#e0b341" font-size="7">68.08%% 打平</text>'%(X0+2,yv(68.08)-4))
    s.append('</svg>')
    return "".join(s)

def roll():
    r=c["roll"]; n=len(r); X0,Y0,W,H=38,20,306,130
    yv=lambda v: Y0+H-(v-55)/(88-55)*H
    s=['<svg viewBox="0 0 360 188" style="width:100%;height:auto">']
    for gv in [60,70,80]:
        y=yv(gv); s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#1e232d"/>'%(X0,y,X0+W,y))
        s.append('<text x="%d" y="%.1f" text-anchor="end" fill="#4d5462" font-size="8">%d%%</text>'%(X0-4,y+3,gv))
    # 打平线
    s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#e0b341" stroke-width="1" stroke-dasharray="5 3"/>'%(X0,yv(68.08),X0+W,yv(68.08)))
    s.append('<text x="%d" y="%.1f" fill="#e0b341" font-size="7">68.08%%</text>'%(X0+W-34,yv(68.08)-4))
    pts=[]
    for i,v in enumerate(r):
        x=X0+W*i/(n-1); y=yv(v); pts.append("%.1f,%.1f"%(x,y))
    s.append('<polyline points="%s" fill="none" stroke="#58d68d" stroke-width="1.6"/>'%" ".join(pts))
    s.append('<text x="%d" y="%.1f" text-anchor="middle" fill="#6f7686" font-size="7.5">最早</text>'%(X0,Y0+H+12))
    s.append('<text x="%d" y="%.1f" text-anchor="middle" fill="#6f7686" font-size="7.5">最近</text>'%(X0+W,Y0+H+12))
    s.append('</svg>')
    return "".join(s)

def lose():
    ks=["1","2","3","4","5"]; vals=[dd.get(k,0) for k in ks]
    X0,Y0,W,H=38,20,300,120
    yv=lambda v: Y0+H-(v/90)*H
    s=['<svg viewBox="0 0 360 172" style="width:100%;height:auto">']
    for gv in [0,30,60,90]:
        y=yv(gv); s.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="#1e232d"/>'%(X0,y,X0+W,y))
        s.append('<text x="%d" y="%.1f" text-anchor="end" fill="#4d5462" font-size="8">%d</text>'%(X0-4,y+3,gv))
    bw=W/len(ks)*0.42
    for i,(k,v) in enumerate(zip(ks,vals)):
        cx=X0+W/len(ks)*(i+0.5)
        col="#ff6b7a" if i<2 else ("#f0b27a" if i<4 else "#e05555")
        s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="3" fill="%s" opacity=".9"/>'%(cx-bw/2,yv(v),bw,Y0+H-yv(v),col))
        s.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#c9d0dd" font-size="9" font-weight="700">%d</text>'%(cx,yv(v)-4,v))
        s.append('<text x="%.1f" y="%.1f" text-anchor="middle" fill="#6f7686" font-size="8">%s连</text>'%(cx,Y0+H+12,k))
    s.append('</svg>')
    return "".join(s)

CSS="""
*{box-sizing:border-box}
body{margin:0;padding:14px 11px 40px;background:#0f1116;color:#e8eaf0;line-height:1.5;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}
.wrap{max-width:760px;margin:0 auto}h1{font-size:17px;margin:0 0 3px}
.sub{font-size:12px;color:#7d8494;margin-bottom:12px}
.hero{background:linear-gradient(135deg,#16281f,#161a20);border:1px solid #24402f;border-radius:14px;padding:14px;margin-bottom:11px;text-align:center}
.hero .n{font-size:32px;font-weight:800;color:#58d68d;font-variant-numeric:tabular-nums;letter-spacing:-1.2px;line-height:1.05}
.hero .t{font-size:11px;color:#8fa3bf;margin-top:2px}
.card{background:#171a21;border:1px solid #232833;border-radius:12px;padding:12px;margin-bottom:10px}
.ttl{font-size:13px;font-weight:600;margin-bottom:3px}
.desc{font-size:10.5px;color:#767d8d;margin-bottom:6px}
.note{font-size:10px;color:#6b7280;margin-top:7px;line-height:1.75}
.big{font-size:11.5px;line-height:1.9;color:#c9d0dd}
.kv{display:flex;gap:6px;margin-top:8px}
.kv div{flex:1;background:#12161b;border-radius:7px;padding:7px 3px;text-align:center}
.kv b{display:block;font-size:12px;font-variant-numeric:tabular-nums}
.kv span{font-size:8px;color:#6f7686}
.warn{background:#241a15;border-color:#3a2a1e}.warn .ttl{color:#f0b27a}
.good{background:#14261c;border-color:#24402f}.good .ttl{color:#58d68d}
"""

BODY="""
<div class="wrap">
<h1>8 肖实际图表</h1>
<div class="sub">551 组 · 第 1 期 6 肖没中之后的第 2 期</div>

<div class="hero">
<div class="n">71.87%</div>
<div class="t">396 / 551 · 32.24 号 · 理论 65.80%</div>
</div>

<div class="card">
<div class="ttl">一、396 次怎么摊开的</div>
<div class="desc">一条 551 组的横条，绿色=基础6肖直接中，青/蓝=靠补肖救回，红=未中</div>
@@HB@@
<div class="note">基础 6 肖单独就有 52.45%（289 组）。补的 2 个肖只贡献了 107 组（19.42%）。</div>
</div>

<div class="card warn">
<div class="ttl">二、理论 vs 实测</div>
<div class="desc">灰=号码数量本身决定的概率，绿=实际命中</div>
@@TH@@
<div class="note">基础 6 肖超额 +2.98、补肖 1 只有 <b style="color:#6f7686">+0.19</b>、补肖 2 是 <b style="color:#4a9eda">+2.91</b>。<br>
<b style="color:#e0b341">补肖 1 那根几乎一样高——它就是白补。</b>整体 +6.07。</div>
</div>

<div class="card">
<div class="ttl">三、补冷和补热的差别</div>
<div class="desc">同样 8 肖、同样 551 组，只改补哪两个 · 纵轴从 45% 起（截断轴，只为看清差距）</div>
@@HC@@
<div class="note">6.35 点。这 6.35 就是"冷肖"这件事的全部价值，除此之外没有别的玄学成分。</div>
</div>

<div class="card">
<div class="ttl">四、分年</div>
<div class="desc">黄色虚线 = 1:48 盘口的打平线 68.08%</div>
@@YR@@
<div class="note"><b style="color:#ff6b7a">2020 只有 52.38%，在打平线下面很远</b>；2023 的 68.37%、2024 的 70.53% 也都贴着线。<br>
2022 的 78.43% 是最高，2026 目前 77.14%。</div>
</div>

<div class="card">
<div class="ttl">五、滚动 50 组命中率</div>
<div class="desc">每往后挪一组算一次，看稳定性（共 502 个点）</div>
@@RL@@
<div class="note">区间 <b>58.00% ~ 84.00%</b>，波动很宽。<br>
跌破 68.08% 打平线的时段确实存在——不是理论上的，是历史上真的出现过。<br>
低于线的那些窗口，那段时间押 8 肖是亏的。</div>
</div>

<div class="card">
<div class="ttl">六、连败长度分布</div>
<div class="desc">111 个连败段</div>
@@LS@@
<div class="note">1 连 83 次、2 连 17 次、3 连 7 次、<b>4 连 3 次、5 连 1 次</b>。<br>
最长 5 期。全量 2248 期单押 8 肖时最长到 6 期。</div>
</div>

<div class="card good">
<div class="ttl">七、这张图说明了什么</div>
<div class="big">
8 肖的 71.87% 拆开是三块：<br><br>
<b style="color:#58d68d">52.45%</b> 是 6 肖自己就中的 —— 这跟 8 肖没关系<br>
<b style="color:#3fb8af">8.35%</b> 是补第 1 个肖救的 —— 和纯概率 8.16% 一样，白补<br>
<b style="color:#4a9eda">11.07%</b> 是补第 2 个肖救的 —— 比理论 8.16% 高 2.91，这才是真东西<br><br>
所以 8 肖的"额外价值"实际只有 <b style="color:#4a9eda">2.91 点</b>。<br>
剩下 6.07 的超额里，2.98 来自 6 肖底组、2.91 来自补肖 2、0.19 来自补肖 1。
</div>
<div class="note">而滚动图显示，这 6.07 的余量在 1:48 盘口下会被波动吃掉——有整段时期在打平线以下。</div>
</div>
</div></body></html>
"""

html=('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
      '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
      '<title>8肖图表</title><style>'+CSS+'</style></head><body>'+BODY)
for k,v in [("@@HB@@",hbar()),("@@TH@@",theo()),("@@HC@@",hotcold()),
            ("@@YR@@",year()),("@@RL@@",roll()),("@@LS@@",lose())]:
    html=html.replace(k,v)
open("八肖图表.html","w",encoding="utf-8").write(html)
print("ok",len(html)//1024,"KB","leftover","@@" in html,"dbl",html.count("%%"))
