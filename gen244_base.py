import re, json
from collections import defaultdict
exec(open('gen224.py').read().split("def calc(v)")[0])

def seg_of(c):
    for i,(a,b) in enumerate(SEG):
        if a<=c<=b: return i

_h=defaultdict(lambda: defaultdict(int)); _t=defaultdict(int)
for r in recs:
    _h[r['pos']][r['a']]+=1; _t[r['pos']]+=1
K=50
_new={}
for p in range(1,7):
    n=_t[p] or 1
    sm={s: sum(_h[p].get(c,0) for c in range(SEG[s][0],SEG[s][1]+1))/len(range(SEG[s][0],SEG[s][1]+1))/n for s in range(10)}
    _new[p]={c: (_h[p].get(c,0)+K*sm[seg_of(c)])/(n+K) for c in range(1,50)}
CR=_new

def build(force, y=None):
    res=[]; cur_s=0
    for r in recs:
        b13=trim(r['pos'],codes(pick_f(r['pos'], r['hs']//10, r['hs']%10, force)[1]))
        pool=sorted(b13)
        cd=sorted(sorted(pool,key=lambda c:-CR[r['pos']][c])[:11]+
                  sorted([c for c in range(1,50) if c not in pool],key=lambda c:-CR[r['pos']][c])[:2])
        if cur_s>=2: cd=rescue_v(r, b13, 3+cur_s)
        h=r['a'] in cd
        res.append((r, cd, h))
        cur_s=0 if h else cur_s+1
    return res

def stat(res, yf=None):
    xs=[x for x in res if not yf or x[0]['d'].startswith(yf)]
    n=len(xs); h=sum(x[2] for x in xs)
    n13=sum(1 for x in xs if len(x[1])<=13); h13=sum(1 for x in xs if len(x[1])<=13 and x[2])
    return dict(n=n, hit=h, miss=n-h, rate=100*h/n, n13=n13, h13=h13, nr=n-n13, hr=h-h13)

if __name__=='__main__':
    sw=build({1,2,3})
    rows_html=[]
    for r, cd, hit in reversed(sw):
        nums=' '.join(f'{c:02d}' for c in cd)
        tag="<span class='tag'>13码</span>" if len(cd)<=13 else "<span class='tag r'>救援</span>"
        res_s="中" if hit else "未中"
        cls="ok" if hit else "no"
        rows_html.append(
            f"<tr><td>{r['d']}</td><td>{r['p']}</td><td>{r['pos']}</td>"
            f"<td>{r['hs']//10}头/{r['hs']:02d}</td><td>{len(cd)}</td><td>{nums}</td>"
            f"<td>{r['a']:02d}</td><td class='{cls}'>{res_s}</td><td>{tag}</td></tr>")
    tbl=('<table id="det"><tr><th>日期</th><th>期</th><th>pos</th><th>港头/特</th><th>码数</th>'
         '<th>买号</th><th>实开</th><th>结果</th><th>档</th></tr>'+''.join(rows_html)+'</table>')
    h=open('救援版统计.html').read()
    h=h.replace(h[h.find('<table id="det">'):h.find('</table>')+8], tbl)
    s26=stat(sw,'2026')
    h=re.sub(r'2026 年 \d+ 期：.*?救援档 \d+/\d+',
             f"2026 年 {s26['n']} 期：<b>中 {s26['hit']} 期 · 未中 {s26['miss']} 期</b> · 命中率 {s26['rate']:.2f}%　｜　"
             f"13 码档 {s26['h13']}/{s26['n13']}　｜　救援档 {s26['hr']}/{s26['nr']}", h, count=1)
    h=h.replace('pos1-3 已改强制换段','pos1-3 强制换段 · CR 收缩去噪')
    # 349 期新号（pos4，港特 11）
    pos=4; g=1; gw=1
    sel=pick_f(pos, g, gw, {1,2,3})[1]
    pool=trim(pos, codes(sel))
    cd=sorted(sorted(pool,key=lambda c:-CR[pos][c])[:11]+
              sorted([c for c in range(1,50) if c not in pool],key=lambda c:-CR[pos][c])[:2])
    num349=' '.join(f'{c:02d}' for c in cd)
    h=re.sub(r'(本期 13 码</span><div class="cd">)(.*?)(</div>)', lambda m: m.group(1)+num349+m.group(3), h, count=1)
    open('救援版统计.html','w').write(h)
    s=stat(sw)
    print('全量 %.2f%% 净%+d 均%.2f | 2026 %.2f%% 中%d/%d 13档%d/%d 救援%d/%d'%(
        s['rate'], sum((47-len(cd)) if h else -len(cd) for _,cd,h in sw), sum(len(cd) for _,cd,h in sw)/len(sw),
        s26['rate'], s26['hit'], s26['n'], s26['h13'], s26['n13'], s26['hr'], s26['nr']))
    print('349:', num349, '| 行数', h.count('<tr><td>'))
