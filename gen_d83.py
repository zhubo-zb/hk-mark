# -*- coding: utf-8 -*-
import json
d=json.load(open("d83.json")); m=json.load(open("d83meta.json"))
ok=sum(1 for x in d if x["ok"]); tot=len(d)
yrrows=""
for y in sorted(m["yr"]):
    t,c=m["yr"][y]; w=c/t*100
    col="#58d68d" if w>=86 else ("#e0b341" if w>=80 else "#ff6b7a")
    yrrows+=f'<tr><td class="l">{y}</td><td>{c}/{t}</td><td class="v" style="color:{col}">{w:.2f}%</td><td class="bar"><span style="width:{(w-72)/20*100:.0f}%;background:{col}"></span></td></tr>'
rows=[]
for idx,x in enumerate(reversed(d),1):
    a="".join(x["a"]); b="".join(x["b"])
    if x["h1"]:
        cls = "g1" if x["h2"] else "g0"
        s=(f'<div class="gl">第1期 <i>{a}</i> → 特<b>{x["t1"]}</b> <em class="hit">中</em></div>'
           f'<div class="gl dim">第2期 {b}（第1期已中，未补）→ 特{x["t2"]} ' + ('<em class="hit2">也中</em>' if x["h2"] else '<em class="mis">未中</em>') + '</div>')
    elif x["ok"]:
        cls="g2"; s=(f'<div class="gl dim">第1期 {a} → 特{x["t1"]}</div>'
                     f'<div class="gl">第2期 {b}（补2肖到8肖）→ 特{x["t2"]} <em class="hit">中</em></div>')
    else:
        cls="g3"; s=(f'<div class="gl dim">第1期 {a} → 特{x["t1"]}</div>'
                     f'<div class="gl">第2期 {b}（补2肖到8肖）→ 特{x["t2"]} <em class="mis">未中</em></div>')
    rows.append(f'<div class="gp {cls}"><div class="gh"><span class="no">{tot-idx+1}</span><span class="dt">{x["r1"][5:]} → {x["r2"][5:]}</span></div>{s}</div>')
body="".join(rows)
html=f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>86.21% 明细</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;padding:14px 10px 40px;background:#0f1116;color:#e8eaf0;line-height:1.5;
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;overflow-x:hidden}}
.wrap{{max-width:900px;margin:0 auto}}h1{{font-size:17px;margin:0 0 3px}}
.sub{{font-size:12px;color:#7d8494;margin-bottom:12px}}
.hero{{background:linear-gradient(135deg,#16281f,#161a20);border:1px solid #24402f;border-radius:14px;padding:16px;margin-bottom:12px;text-align:center}}
.hero .n{{font-size:34px;font-weight:800;color:#58d68d;font-variant-numeric:tabular-nums;letter-spacing:-1.5px;line-height:1.1}}
.hero .t{{font-size:11px;color:#8fa3bf;margin-top:4px}}
.hero .k{{display:flex;gap:6px;margin-top:11px}}
.hero .k div{{flex:1;background:#12161b;border-radius:8px;padding:8px 3px}}
.hero .k b{{display:block;font-size:14px;font-variant-numeric:tabular-nums}}
.hero .k span{{font-size:9px;color:#6f7686}}
.card{{background:#171a21;border:1px solid #232833;border-radius:12px;padding:12px;margin-bottom:11px}}
.ttl{{font-size:13px;font-weight:600;margin-bottom:7px}}
table{{width:100%;border-collapse:collapse;font-size:11px}}
th,td{{padding:5px 3px;border-bottom:1px solid #1c2029;text-align:center}}
th{{color:#7d8494;font-weight:500;font-size:9px}}
td.l{{text-align:left;color:#c9d0dd}}td.v{{font-weight:700;font-variant-numeric:tabular-nums;text-align:right;width:56px}}
td.bar{{width:40%;padding-left:6px}}td.bar span{{display:block;height:5px;border-radius:3px;opacity:.8}}
.next{{background:linear-gradient(135deg,#241f14,#171a21);border:1px solid #4a3c1e;border-radius:12px;padding:13px;margin-bottom:11px;text-align:center}}
.next .t{{font-size:10px;color:#b9a06a;letter-spacing:1px;margin-bottom:6px}}
.next .x{{font-size:26px;font-weight:800;color:#ffd166;letter-spacing:3px}}
.next .s{{font-size:10px;color:#8a8272;margin-top:5px;line-height:1.7}}
.four{{display:flex;gap:5px;margin-top:8px}}
.four div{{flex:1;background:#12151b;border-radius:7px;padding:7px 3px;text-align:center}}
.four b{{display:block;font-size:13px;font-variant-numeric:tabular-nums}}
.four span{{font-size:8.5px;color:#6f7686}}
.lst{{background:#171a21;border:1px solid #232833;border-radius:12px;padding:6px 8px}}
.gp{{padding:6px 5px;border-bottom:1px solid #1a1e26;border-left:2px solid transparent}}
.gp:last-child{{border-bottom:none}}
.gp.g1{{border-left-color:#58d68d;background:#131a16}}
.gp.g2{{border-left-color:#4a9eda;background:#131820}}
.gp.g3{{border-left-color:#ff6b7a;background:#1a1416}}
.gh{{display:flex;justify-content:space-between;font-size:9px;color:#5f6776;margin-bottom:2px}}
.gh .no{{font-variant-numeric:tabular-nums}}
.gl{{font-size:10.5px;color:#c9d0dd;line-height:1.65}}
.gl.dim{{color:#767d8d}}
.gl i{{font-style:normal;color:#e8eaf0;letter-spacing:.5px}}
.gl b{{color:#ffd166;font-weight:600}}
em.hit{{font-style:normal;color:#58d68d;font-weight:700;font-size:9.5px;background:#1b2f22;padding:0 4px;border-radius:3px}}
em.mis{{font-style:normal;color:#ff6b7a;font-weight:700;font-size:9.5px;background:#2a1a1c;padding:0 4px;border-radius:3px}}
.note{{font-size:10px;color:#6b7280;margin-top:8px;line-height:1.7}}
</style></head><body><div class="wrap">
<h1>换 2 热肖 + 补 2 肖 · 实际账</h1>
<div class="sub">底：冷肖 6 肖 · {tot} 组 · 每一组都在下面</div>
<div class="hero">
<div class="n">{ok/tot*100:.2f}%</div>
<div class="t">两期至少中一期</div>
<div class="k">
<div><b>{ok}</b><span>中</span></div>
<div><b style="color:#ff6b7a">{tot-ok}</b><span>未中</span></div>
<div><b>{tot}</b><span>总组数</span></div>
<div><b>{m['mx']}</b><span>最长连中</span></div>
</div>
</div>
<div class="next">
<div class="t">下 一 组 · 第 {m['cur']+1} 期起</div>
<div class="x">{' '.join(m['nxt'])}</div>
<div class="s">6 肖 24 号 · 已换掉 {','.join(m['hot'])}<br>没中 → 第 2 期补 2 肖变 8 肖：{' '.join(m['patch2'])}</div>
</div>
<div class="card">
<div class="ttl">四类分布</div>
<div class="four">
<div><b>{m['both']}</b><span>两期都中 {m['both']/tot*100:.1f}%</span></div>
<div><b>{m['o1']}</b><span>只1期中 {m['o1']/tot*100:.1f}%</span></div>
<div><b>{m['o2']}</b><span>只2期中 {m['o2']/tot*100:.1f}%</span></div>
<div><b style="color:#ff6b7a">{m['nn']}</b><span>都不中 {m['nn']/tot*100:.1f}%</span></div>
</div>
<div class="note">第1期单期 {m['s1']*100:.2f}% · 第2期（含补）{m['s2']*100:.2f}% · 补肖 {m['patched']} 次<br>
每期平均 6.49 肖（31.8 号）</div>
</div>
<div class="card">
<div class="ttl">分年实际</div>
<table>
<tr><th style="text-align:left">年</th><th>中/总</th><th>命中率</th><th></th></tr>
{yrrows}
</table>
<div class="note">2020 只有 45 组（3 月才开始）。2021 之后 6 年全部 82% 以上，最近两年 88% / 90%。</div>
</div>
<div class="card" style="padding:10px 11px">
<div class="ttl">逐组明细</div>
<div class="note" style="margin:0 0 6px">最近一组在最上面 · 绿＝两期都中 · 青＝只第 1 期中 · 蓝＝只第 2 期中 · 红＝都没中</div>
</div>
<div class="lst">{body}</div>
</div></body></html>"""
open("八六明细.html","w",encoding="utf-8").write(html)
print("ok",tot,ok)
