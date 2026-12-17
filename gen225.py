import re
exec(open('gen224.py').read().split("for f in [set()")[0])

sw = calc({1, 2, 3})
rows_html = []
for r, cd, hit, f13 in reversed(sw):
    nums = ' '.join('%02d' % c for c in cd)
    tag = "<span class='tag'>13码</span>" if len(cd) <= 13 else "<span class='tag r'>救援</span>"
    rows_html.append(
        "<tr><td>%s</td><td>%d</td><td>%d</td><td>%d头/%02d</td><td>%d</td><td>%s</td>"
        "<td>%02d</td><td class='%s'>%s</td><td>%s</td></tr>" % (
            r['d'], r['p'], r['pos'], r['hs']//10, r['hs'], len(cd), nums,
            r['a'], 'ok' if hit else 'no', '中' if hit else '未中', tag))
tbl = ('<table id="det"><tr><th>日期</th><th>期</th><th>pos</th><th>港头/特</th><th>码数</th>'
       '<th>买号</th><th>实开</th><th>结果</th><th>档</th></tr>' + ''.join(rows_html) + '</table>')

h = open('救援版统计.html').read()
h = h.replace(h[h.find('<table id="det">'):h.find('</table>')+8], tbl)
s26 = stats(sw, '2026')
h = h.replace(re.search(r'2026 年 \d+ 期：.*?救援档 \d+/\d+', h).group(0),
              '2026 年 %d 期：<b>中 %d 期 · 未中 %d 期</b> · 命中率 %.2f%%　｜　13 码档 %d/%d　｜　救援档 %d/%d'
              % (s26['n'], s26['hit'], s26['miss'], s26['rate'], s26['h13'], s26['n13'], s26['hr'], s26['nr']))
h = h.replace('pos1 已改强制换段', 'pos1-3 已改强制换段')
open('救援版统计.html','w').write(h)
print('行', h.count('<tr><td>'), '|', re.search(r'2026 年 348 期：.*?救援档 \d+/\d+', h).group(0))
print('349:', re.search(r'本期 13 码</span><div class="cd">(.*?)</div>', h).group(1))
