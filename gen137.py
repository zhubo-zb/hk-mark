import json, math
ao = json.load(open('ao_draws.json'))
N = len(ao)
w = lambda v: v if 1 <= v <= 49 else None
dsum = lambda v: v//10 + v % 10
REL = [
 ('同位', lambda x: {x}),
 ('邻码±1', lambda x: {w(x-1), w(x+1)} - {None}),
 ('邻码±2', lambda x: {w(x-2), w(x+2)} - {None}),
 ('对码50-x', lambda x: {w(50-x)} - {None}),
 ('同尾', lambda x: {y for y in range(1, 50) if y % 10 == x % 10}),
 ('同合数', lambda x: {y for y in range(1, 50) if dsum(y) % 10 == dsum(x) % 10}),
 ('同段', lambda x: {y for y in range(1, 50) if min(y//10, 4) == min(x//10, 4)}),
 ('镜像49-n', lambda x: {w(49-x)} - {None}),
]
PTS = [('特码', 'sp'), ('平1', 0), ('平2', 1), ('平3', 2), ('平4', 3), ('平5', 4), ('平6', 5)]
res = {}
for pname, key in PTS:
    for rn, f in REL:
        hit = tot = 0; base = 0.0
        for i in range(1, N):
            x = ao[i-1]['sp'] if key == 'sp' else ao[i-1]['nums'][key]
            cs = f(x)
            if not cs: continue
            tot += 1; base += len(cs)/49
            if ao[i]['sp'] in cs: hit += 1
        p = hit/tot; base = base/tot
        res[(pname, rn)] = (100*p, 100*base, (p-base)/math.sqrt(base*(1-base)/tot), tot)
rows = []
for pname, key in PTS:
    cells = []
    for rn, f in REL:
        p, b, z, t = res[(pname, rn)]
        cls = 'z3' if abs(z) >= 2.5 else ('z2' if abs(z) >= 2 else 'z1' if abs(z) >= 1.5 else '')
        cells.append(f"<td class='{cls}'><b>{z:+.1f}</b><small>{p:.1f}/{b:.1f}</small></td>")
    rows.append(f"<tr><td>{pname}</td>{''.join(cells)}</td></tr>".replace('</td></tr>', '</tr>'))
mx = max(abs(v[2]) for v in res.values())
half = [
 ('平4 同尾', 12.11, 10.05, 2.41, 10.55, 10.03, 0.61),
 ('平6 对码', 10.00, 10.05, -0.06, 11.20, 10.00, 1.40),
]
hrows = ''.join(f"<tr><td>{a}</td><td>{b:.2f}%</td><td>{c:.2f}%</td><td class='b'>{d:+.2f}</td>"
                f"<td>{e:.2f}%</td><td>{f:.2f}%</td><td class='b'>{g:+.2f}</td></tr>" for a,b,c,d,e,f,g in half)
html = f"""<!doctype html><html lang=zh><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>数之间的关联</title><style>
body{{background:#0f1115;color:#c9d1d9;font:14px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;margin:0;padding:16px}}
h1{{font-size:19px;color:#e6edf3;margin:0 0 4px}} h2{{font-size:14px;color:#7ee787;margin:22px 0 8px;border-left:3px solid #2ea043;padding-left:8px}}
.sub{{color:#8b949e;font-size:12px;margin-bottom:12px}}
table{{width:100%;border-collapse:collapse;font-size:12px;background:#161b22;border-radius:8px;overflow:hidden}}
th{{background:#1c2128;color:#e6edf3;font-weight:600;padding:7px 3px;text-align:left;font-size:11px}}
td{{padding:6px 3px;border-top:1px solid #21262d;color:#8b949e;text-align:center}}
td:first-child{{text-align:left;color:#e6edf3;font-weight:600}}
td b{{display:block;font-size:13px}}
td.z2{{background:#3a2a08;color:#e3b341}} td.z3{{background:#3a1010;color:#ff7b72}}
td.z1{{background:#1a2318;color:#a5d6a7}}
small{{color:#8b949e;font-size:10px;display:block}}
.note{{background:#161b22;border:1px solid #21262d;border-left:3px solid #d29922;border-radius:8px;padding:11px 13px;font-size:12.5px;margin:12px 0}}
.note b{{color:#e3b341}}
</style></head><body>
<h1>数跟数之间的关联：56 个格子里，哪个是信号点</h1>
<div class=sub>7 个参考点（上期特码 + 6 个平码）× 8 种关系，每一格都是"上期这个点 → 下期特码落进去"的实测。数据：澳彩 2020-03 至 2026-12-14，2462 个转移。</div>
<h2>信号矩阵（格内大字 = z 值，小字 = 实测% / 理论%）</h2>
<table><tr><th></th>{''.join(f'<th>{r}</th>' for r,_ in REL)}</tr>{''.join(rows)}</table>
<div class=note><b>最大的一格只有 +{mx:.2f}。</b>56 个格子做比较，按随机光靠运气就该蹦出 2–3 个 |z|>2.0 的格子；这次只有 2 个，而且都没过 2.5。换句话说：<b>这张表整体上比"纯随机"还更平一点</b>，找不出信号点。
反向证据：同位 1.9–2.4%（理论 2.0）、邻码±1 3.3–4.7%（理论 4.0）、对码 1.5–2.6%（理论 2.0）、镜像 2.0%（理论 2.0）——每一个关系都精确落在理论值上，连偏差的方向都是散的。
</div>
<h2>最接近的那两格，拆成前后两半就散了</h2>
<table><tr><th>格子</th><th>前半命中</th><th>前半理论</th><th>前半 z</th><th>后半命中</th><th>后半理论</th><th>后半 z</th></tr>{hrows}</table>
<div class=note>平4 同尾在前半有 z=+2.41，后一半掉到 +0.61；平6 对码前半是 −0.06，后半才 +1.40。两格都在一半显、一半不显——这是噪声的标准长相，不是信号。真信号应该两半同向且都在 2 以上。
</div>
<h2>那"哪个数是信号点"这个问题，答案是什么</h2>
<div class=note>两个层面都试过了：<br>
<b>位置层面</b>——上期特码、平1 到平6，七个点没有一个对下期特码有指示力，全部 = 理论。<br>
<b>关系层面</b>——同位、邻码、对码、同尾、同合数、同段、镜像，八种关系也全部 = 理论。<br>
所以"上一期某个号是信号点"这件事，在 2462 期的数据里找不到支撑。真正唯一打得住的东西还是之前那条：<b>0 头（01-09）整体偏热 2.1 个点，+2.6σ</b>——它是"哪个号段"的偏差，不是"哪个号指向哪个号"的关联。
</div>
</body></html>"""
open('数关联信号矩阵.html', 'w').write(html)
print('ok', len(html), 'maxz', round(mx, 2))
