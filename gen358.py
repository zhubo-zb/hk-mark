import json, re
D=json.load(open('roll_final57.json'))
BASE=24
rows=[]
for x in reversed(D):
    nums=' '.join('%02d'%c for c in x['cd'])
    tag="<span class='tag r'>救援</span>" if x.get('rs') else "<span class='tag'>基础码</span>"
    cls='ok' if x['hit'] else 'no'
    rows.append("<tr><td>%s</td><td>%d</td><td>%d</td><td>%d头/%02d</td><td>%d</td><td>%s</td><td>%02d</td><td class='%s'>%s</td><td>%s</td></tr>"%(
        x['d'],x['p'],x['pos'],x['hs']//10,x['hs'],len(x['cd']),nums,x['a'],cls,'中' if x['hit'] else '未中',tag))
tbl=('<table id="det"><tr><th>日期</th><th>期</th><th>pos</th><th>港头/特</th><th>码数</th>'
     '<th>买号</th><th>实开</th><th>结果</th><th>档</th></tr>'+''.join(rows)+'</table>')
h=open('救援版统计_静态44%.bak.html').read()
h=h.replace(h[h.find('<table id="det">'):h.find('</table>')+8], tbl)
n=len(D);hit=sum(x['hit'] for x in D);net=sum((47-len(x['cd'])) if x['hit'] else -len(x['cd']) for x in D)
r26=[x for x in D if x['d'].startswith('2026')]
h26=sum(x['hit'] for x in r26);n13=sum(1 for x in r26 if not x.get('rs'));h13=sum(1 for x in r26 if not x.get('rs') and x['hit'])
h=re.sub(r'2026 年 \d+ 期：.*?救援档 \d+/\d+',
  "2026 年 %d 期：<b>中 %d 期 · 未中 %d 期</b> · 命中率 %.2f%%　｜　基础档 %d/%d　｜　救援档 %d/%d"%(
    len(r26),h26,len(r26)-h26,100*h26/len(r26),h13,n13,h26-h13,len(r26)-n13), h, count=1)
h=re.sub(r'<div class="sub">.*?</div>',
  '<div class="sub">严格滚动实测（每期只用开奖前已知数据）· 样本 %d 期 · 命中 %d 期 · <b>%.2f%%</b> · 净 %+d · 基础档按位置定码数（pos1 26 / pos2 24 / pos3 23 / pos4 19 / pos5 14 / pos6 17）；四张段表（生肖×pos、港头十位×pos、上期特码段×pos、上期特码段×港头十位）改为每50期用当时已知数据重算（原先是一次性用前六成数据建成、之后不再更新），段权重改为生肖1.2／港头0.5／港特2.6；pos1/pos2 段选用四张段表投票（各取前6名按 1/(1+名次) 加权，取票数前5段）直接定池，pos3 及以下沿用原段型逻辑；池内按全49码评分取前N，再补池外4码｜全局秩和三尺度：全历史CR(0.4)+近1600期(0.3)+近800期(0.3)+平码频率+上期第2平码及其邻码加权−上期平码降权−滞后降权+近10期冷热分层+上期特码同尾加权+生肖段先验+港头×pos段先验+上期特码段×pos先验+上期特码段×港头先验+连错即启用救援（按生肖+pos、港头十位、港特三张段表补段，三表投票排序、封顶 34 码 + 半分位补 2 码）</div>'%(
    n,hit,100*hit/n,net), h, count=1, flags=re.S)
h=re.sub(r'本期 13 码</span><div class="cd">.*?</div>',
  '本期 28 码</span><div class="cd">01 02 03 04 05 06 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 37 38 39 45 46 47 49</div>', h, count=1, flags=re.S)
h=h.replace('第 349 期','第 350 期')
open('救援版统计.html','w').write(h)
print('行',h.count('<tr><td>'))
print(re.search(r'2026 年 \d+ 期：.*?救援档 \d+/\d+',h).group(0))
print(re.search(r'命中 \d+ 期 · <b>[\d.]+%</b>',h).group(0))
print('num', '本期 28 码' in h)
