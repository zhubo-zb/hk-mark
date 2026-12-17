import json, re
D=json.load(open('roll_final28.json'))
rows=[]
for x in reversed(D):
    nums=' '.join('%02d'%c for c in x['cd'])
    tag="<span class='tag'>14码</span>" if len(x['cd'])<=14 else "<span class='tag r'>救援</span>"
    cls='ok' if x['hit'] else 'no'
    rows.append("<tr><td>%s</td><td>%d</td><td>%d</td><td>%d头/%02d</td><td>%d</td><td>%s</td><td>%02d</td><td class='%s'>%s</td><td>%s</td></tr>"%(
        x['d'],x['p'],x['pos'],x['hs']//10,x['hs'],len(x['cd']),nums,x['a'],cls,'中' if x['hit'] else '未中',tag))
tbl=('<table id="det"><tr><th>日期</th><th>期</th><th>pos</th><th>港头/特</th><th>码数</th>'
     '<th>买号</th><th>实开</th><th>结果</th><th>档</th></tr>'+''.join(rows)+'</table>')
h=open('救援版统计_静态44%.bak.html').read()
h=h.replace(h[h.find('<table id="det">'):h.find('</table>')+8], tbl)
n=len(D);hit=sum(x['hit'] for x in D);net=sum((47-len(x['cd'])) if x['hit'] else -len(x['cd']) for x in D)
r26=[x for x in D if x['d'].startswith('2026')]
h26=sum(x['hit'] for x in r26);n13=sum(1 for x in r26 if len(x['cd'])<=14);h13=sum(1 for x in r26 if len(x['cd'])<=14 and x['hit'])
h=re.sub(r'2026 年 \d+ 期：.*?救援档 \d+/\d+',
  "2026 年 %d 期：<b>中 %d 期 · 未中 %d 期</b> · 命中率 %.2f%%　｜　14 码档 %d/%d　｜　救援档 %d/%d"%(
    len(r26),h26,len(r26)-h26,100*h26/len(r26),h13,n13,h26-h13,len(r26)-n13), h, count=1)
h=re.sub(r'<div class="sub">.*?</div>',
  '<div class="sub">严格滚动实测（每期只用开奖前已知数据）· 样本 %d 期 · 命中 %d 期 · <b>%.2f%%</b> · 净 %+d · 14 码全留池 · 全局秩和三尺度：全历史CR(0.4)+近1600期(0.3)+近800期(0.3)+平码频率+上期第2平码及其邻码加权−上期平码降权−滞后降权（4期前0.8/3期前0.4/5期前0.2）+近10期冷热分层（未出+0.09／出3次以上−0.09）+pos3段型20-24・25-29・35-39・15-19且pos3不再换段+第14码边界改判+上期特码±1降权0.2+港特±1降权0.2+新增pos5段型10-14・20-24・35-39・45-49、pos6段型20-24・30-34・35-39・40-44；pos4段型改20-24・25-29・30-34・40-44（单段邻域全扫24组最优）+pos≥4时CR三尺度权重改0.7/0.1/0.2（样本少更靠全历史CR）（按pos5/pos6分段覆盖率反推）+第1及第5平码+0.2权重+连错2期起把CR均值最高那段换成25-29段、并把该段CR最高的2码强制排进前2名、对该段号码+0.3（连错串内该段占比16.7个百分点、全样本9.1个百分点）</div>'%(
    n,hit,100*hit/n,net), h, count=1, flags=re.S)
h=re.sub(r'本期 13 码</span><div class="cd">.*?</div>',
  '本期 14 码</span><div class="cd">02 03 04 05 06 07 08 09 36 38 39 45 46 49</div>', h, count=1, flags=re.S)
h=h.replace('第 349 期','第 350 期')
open('救援版统计.html','w').write(h)
print('行',h.count('<tr><td>'))
print(re.search(r'2026 年 \d+ 期：.*?救援档 \d+/\d+',h).group(0))
print(re.search(r'命中 \d+ 期 · <b>[\d.]+%</b>',h).group(0))
