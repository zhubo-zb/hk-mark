import re, json
exec(open('gen218.py').read().split("VS = ['base'")[0])
ao = json.load(open('ao_draws.json'))
per = {x['date']: x['period'] for x in ao}
meta = {r['d']: r for r in rows}
h = open('救援版统计_静态44%.bak.html').read()
body = h[h.find('<table id="det">'):h.find('</table>')]
TR = re.compile(r"<tr><td>(.*?)</td><td>(\d+)</td><td>(\d+)</td><td>(.*?)</td><td>(\d+)</td><td>(.*?)</td><td>(.*?)</td><td class='(\w+)'>(.*?)</td><td>(.*?)</td></tr>")
trs = TR.findall(body)
recs = []
for t in trs:
    d = t[0]; pos = int(t[2]); hs = int(t[3].split('/')[1]); a = int(t[6])
    m = meta[d]
    recs.append(dict(d=d, p=int(t[1]), pos=pos, hs=hs, a=a, pa=m['pa'], sg=m['sg']))


recs.reverse()


def pick_f(pos, g, gw, force):
    if pos <= 3 and g >= 3 and gw <= 4:
        return [0,1,8,9],[0,1,8,9],['S']
    if pos >= 5:
        return list(ns['POSPOOL'][pos]),list(ns['POSPOOL'][pos]),['P']
    base = list(PJ[pos]); order = sorted(range(10), key=lambda i: -R[g][i])
    low = min(base, key=lambda i: R[g][i])
    if pos in force:
        out = [s for s in order if s not in base]
        return base, [out[0] if i == low else i for i in base], []
    top1 = order[0]
    if top1 in base: return base, base, []
    return base, [top1 if i == low else i for i in base], []

def base13_f(r, force):
    bs, sel, _ = pick_f(r['pos'], r['hs']//10, r['hs']%10, force)
    return trim(r['pos'], codes(sel))

def out13_f(r, force):
    pool = sorted(base13_f(r, force))
    cd = sorted(pool, key=lambda c: -CR[r['pos']][c])[:11]
    out = sorted([c for c in range(1,50) if c not in pool], key=lambda c: -CR[r['pos']][c])
    return sorted(cd + out[:2])

def calc(v):
    out = []; cur_s = 0
    force = v if isinstance(v, set) else set()
    for r in recs:
        cd = rescue_v(r, base13_f(r, force), 3 + cur_s) if cur_s >= 2 else out13_f(r, force)
        hit = r['a'] in cd
        out.append((r, cd, hit, len(cd) <= 13))
        cur_s = 0 if hit else cur_s + 1
    return out


def stats(res, yfilter=None):
    xs = [x for x in res if (not yfilter or x[0]['d'].startswith(yfilter))]
    hit = sum(x[2] for x in xs); n = len(xs)
    n13 = sum(1 for x in xs if x[3]); h13 = sum(1 for x in xs if x[3] and x[2])
    nr = n - n13; hr = hit - h13
    return dict(n=n, hit=hit, miss=n - hit, rate=100 * hit / n,
                n13=n13, h13=h13, nr=nr, hr=hr)



for f in [set(), {1}, {1,2}, {1,2,3}, {1,2,3,4}]:
    r=calc(f); s=stats(r); s26=stats(r,'2026')
    net=sum((47-len(cd)) if h else -len(cd) for _,cd,h,_ in r)
    print(('p%s'%(sorted(f) or '原版')).ljust(12), '全 %.2f%% 均%.2f 净%+d | 2026 %.2f%% 中%d/未中%d 13档%d/%d 救援%d/%d'%(
        s['rate'], sum(len(cd) for _,cd,_,_ in r)/len(r), net,
        s26['rate'], s26['hit'], s26['miss'], s26['h13'], s26['n13'], s26['hr'], s26['nr']))
