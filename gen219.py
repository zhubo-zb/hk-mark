import re, json
exec(open('gen218.py').read().split("VS = ['base'")[0])
ao = json.load(open('ao_draws.json'))
per = {x['date']: x['period'] for x in ao}
meta = {r['d']: r for r in rows}
h = open('救援版统计.html').read()
body = h[h.find('<table id="det">'):h.find('</table>')]
TR = re.compile(r"<tr><td>(.*?)</td><td>(\d+)</td><td>(\d+)</td><td>(.*?)</td><td>(\d+)</td><td>(.*?)</td><td>(.*?)</td><td class='(\w+)'>(.*?)</td><td>(.*?)</td></tr>")
trs = TR.findall(body)
recs = []
for t in trs:
    d = t[0]; pos = int(t[2]); hs = int(t[3].split('/')[1]); a = int(t[6])
    m = meta[d]
    recs.append(dict(d=d, p=int(t[1]), pos=pos, hs=hs, a=a, pa=m['pa'], sg=m['sg']))


recs.reverse()


def calc(v):
    out = []; cur_s = 0
    for r in recs:
        cd = rescue_v(r, base13_v(r, v), 3 + cur_s) if cur_s >= 2 else out13_v(r, v)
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


chk = calc('base')
page_nums = {t[0]: t[5].strip() for t in trs}
bad = sum(1 for r, cd, hit, f in chk if ' '.join('%02d' % c for c in cd) != page_nums[r['d']])
print('base 复核不符 %d / %d' % (bad, len(recs)))
sw = calc('swap')
print('全量 base', stats(chk)); print('全量 swap', stats(sw))
print('2026 base', stats(chk, '2026')); print('2026 swap', stats(sw, '2026'))
json.dump({'base': {k: v for k, v in stats(chk).items()}, 'swap': {k: v for k, v in stats(sw).items()}},
          open('swap_stats.json', 'w'), ensure_ascii=False)
