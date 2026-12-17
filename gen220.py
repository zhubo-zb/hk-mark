import re, json
exec(open('gen219.py').read().split("chk = calc('base')")[0])

sw = calc('swap')
net = 0
for r, cd, hit, f in sw:
    net += (47 - len(cd)) if hit else -len(cd)
print('swap 净 %+d 均码 %.2f' % (net, sum(len(x[1]) for x in sw) / len(sw)))

rows_html = []
for r, cd, hit, f in reversed(sw):           # 页面倒序
    nums = ' '.join('%02d' % c for c in cd)
    tag = "<span class='tag'>13码</span>" if f else "<span class='tag r'>救援</span>"
    rows_html.append(
        "<tr><td>%s</td><td>%d</td><td>%d</td><td>%d头/%02d</td><td>%d</td><td>%s</td>"
        "<td>%02d</td><td class='%s'>%s</td><td>%s</td></tr>" % (
            r['d'], r['p'], r['pos'], r['hs'] // 10, r['hs'], len(cd), nums,
            r['a'], 'ok' if hit else 'no', '中' if hit else '未中', tag))
tbl = '<table id="det"><tr><th>日期</th><th>期</th><th>pos</th><th>港头/特</th><th>码数</th><th>买号</th><th>实开</th><th>结果</th><th>档</th></tr>' + ''.join(rows_html) + '</table>'

h = open('救援版统计.html').read()
old_tbl = h[h.find('<table id="det">'):h.find('</table>') + 8]
h2 = h.replace(old_tbl, tbl)

s26 = stats(sw, '2026')
line_new = ('2026 年 %d 期：<b>中 %d 期 · 未中 %d 期</b> · 命中率 %.2f%%　｜　13 码档 %d/%d　｜　救援档 %d/%d'
            % (s26['n'], s26['hit'], s26['miss'], s26['rate'], s26['h13'], s26['n13'], s26['hr'], s26['nr']))
line_old = re.search(r'2026 年 \d+ 期：.*?救援档 \d+/\d+', h2).group(0)
h2 = h2.replace(line_old, line_new)

h2 = h2.replace('全量 2463 期回测 · 平时 13 码，连错到 3 期自动补段救援 · 每期出手',
                '全量 2463 期回测 · 平时 13 码，连错到 3 期自动补段救援 · pos1 已改强制换段 · 每期出手')
open('救援版统计.html', 'w').write(h2)
print('新行数', h2.count('<tr><td>'), '战绩:', line_new)
