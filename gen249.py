import json, re
D=json.load(open('roll_final.json'))
rows=[]
for x in reversed(D):
    nums=' '.join('%02d'%c for c in x['cd'])
    tag="<span class='tag'>13码</span>" if len(x['cd'])<=13 else "<span class='tag r'>救援</span>"
    cls='ok' if x['hit'] else 'no'
    rows.append("<tr><td>%s</td><td>%d</td><td>%d</td><td>%d头/%02d</td><td>%d</td><td>%s</td><td>%02d</td><td class='%s'>%s</td><td>%s</td></tr>"%(
        x['d'],x['p'],x['pos'],x['hs']//10,x['hs'],len(x['cd']),nums,x['a'],cls,'中' if x['hit'] else '未中',tag))
tbl=('<table id="det"><tr><th>日期</th><th>期</th><th>pos</th><th>港头/特</th><th>码数</th>'
     '<th>买号</th><th>实开</th><th>结果</th><th>档</th></tr>'+''.join(rows)+'</table>')
h=open('救援版统计_静态44%.bak.html').read()
h=h.replace(h[h.find('<table id="det">'):h.find('</table>')+8], tbl)
n=len(D);hit=sum(x['hit'] for x in D);net=sum((47-len(x['cd'])) if x['hit'] else -len(x['cd']) for x in D)
r26=[x for x in D if x['d'].startswith('2026')]
h26=sum(x['hit'] for x in r26);n13=sum(1 for x in r26 if len(x['cd'])<=13);h13=sum(1 for x in r26 if len(x['cd'])<=13 and x['hit'])
h=re.sub(r'2026 年 \d+ 期：.*?救援档 \d+/\d+',
  "2026 年 %d 期：<b>中 %d 期 · 未中 %d 期</b> · 命中率 %.2f%%　｜　13 码档 %d/%d　｜　救援档 %d/%d"%(
    len(r26),h26,len(r26)-h26,100*h26/len(r26),h13,n13,h26-h13,len(r26)-n13), h, count=1)
h=re.sub(r'<div class="sub">.*?</div>',
  '<div class="sub">严格滚动实测（每期只用开奖前已知数据，无未来信息）· 样本 %d 期 · 命中 %d 期 · <b>%.2f%%</b> · 净 %+d · 13 码全留池 · CR 收缩 k=50 · 平码频率 a=4</div>'%(
    n,hit,100*hit/n,net), h, count=1, flags=re.S)
h=re.sub(r'本期 13 码</span><div class="cd">.*?</div>',
  '本期 13 码</span><div class="cd">01 02 03 06 07 08 09 15 17 19 40 41 44</div>', h, count=1, flags=re.S)
open('救援版统计.html','w').write(h)
print('行',h.count('<tr><td>'))
print(re.search(r'2026 年 \d+ 期：.*?救援档 \d+/\d+',h).group(0))
print(re.search(r'349|本期 13 码</span><div class="cd">(.*?)</div>',h).group(0) if 0 else re.search(r'本期 13 码</span><div class="cd">(.*?)</div>',h).group(1))
