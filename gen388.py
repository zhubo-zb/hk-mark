import json, re
D=json.load(open('roll_final73.json'))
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
  '<div class="sub">严格滚动实测（每期只用开奖前已知数据）· 样本 %d 期 · 命中 %d 期 · <b>%.2f%%</b> · 净 %+d · 基础档按位置定码数（pos1 31 / pos2 28 / pos3 22 / pos4 23 / pos5 21 / pos6 17（先取宽池、再统一修剪））；三张段表（生肖×pos、港头十位、港特）改为每50期用当时已知数据重算（原先是一次性用前六成数据建成、之后不再更新），段权重改为生肖1.2／港头0.5／港特2.6；pos1 直接用全49码评分排序取前N，其余位按5段池取前N再补池外5码，之后补池外码（排序时对模型最看好的段扣 0.60、对已选中的 4 尾扣 1.00，即故意往模型不爱看的方向补；尾闸只剩不到 13 个码时补 8 码，否则补 5 码），再按综合分做末尾修剪（任何一期超过 27 码即收回 27 码，修剪时同尾票在综合分里加 0.20×秩分、生肖命中扣 0.25、尾闸内的码再加 0.60 偏好，即优先留尾闸内的码；因先取宽池，实际每期都由全局评分在同一把尺子上挑前 27 码）；尾数四表投票前置改为 pos≤4 也生效（原先只到 pos3），重扫后 pos2 码数由 19 提到 21｜全局秩和三尺度：全历史CR(0.4)+近1600期(0.3)+近800期(0.3)+平码频率+上期第2平码及其邻码加权−上期平码降权−滞后降权+近10期冷热分层+上期特码同尾加权+生肖段先验加权+连错即启用救援（按生肖+pos、港头十位、港特三张段表补段，三表投票排序、封顶 38 码 + 半分位补 2 码（封顶只是修剪前的候选上限，每期最终仍只买 27 码）；救援期（上一期未中）的修剪把尾闸偏好从 0.60 加到 1.60、连错 2 期及以上加到 2.00（生肖惩罚相应由 0.25 降到 0.10），即救援时更集中地留在尾闸内，码数不比平时多）</div>'%(
    n,hit,100*hit/n,net), h, count=1, flags=re.S)
h=re.sub(r'本期 13 码</span><div class="cd">.*?</div>',
  '本期 27 码</span><div class="cd">01 02 03 04 05 06 15 16 17 18 19 20 21 24 25 26 27 28 29 35 37 38 39 44 45 47 49</div>', h, count=1, flags=re.S)
h=h.replace('第 349 期','第 350 期')
open('救援版统计.html','w').write(h)
print('行',h.count('<tr><td>'))
print(re.search(r'2026 年 \d+ 期：.*?救援档 \d+/\d+',h).group(0))
print(re.search(r'命中 \d+ 期 · <b>[\d.]+%</b>',h).group(0))
print('num', '本期 23 码' in h)
