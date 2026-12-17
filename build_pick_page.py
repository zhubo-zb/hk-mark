import json, time
d = json.load(open('p_pick.json'))
ao = d['ao_last']; hk = d['hk_last']; g = d['g']; nxt = d['pos']; rows = d['rows']; B = d['back']
npid = sum(1 for r in B if r['hit']); cur = rows[0]
rep = cur['rep'][0] if cur['rep'] else None
now = time.strftime('%Y-%m-%d %H:%M', time.localtime())
R = {'0': {'15-19': 12.8}, '1': {'01-05': 11.8, '40-44': 6.2}, '2': {'45-49': 12.4},
     '3': {'45-49': 12.7}, '4': {'01-05': 13.3}}
if rep == 'SPECIAL':
    rem = '港彩开小尾（0-4）+ 大头（3/4头）→ 特例：直接买 01-09 + 40-49'
elif rep == 'POOL':
    rem = '该位置（第 %d 期）样本不足 20 期，不按港头过滤，直接买位置训练段最强的 4 段' % nxt
elif rep:
    wv = R.get(str(g), {}).get(rep[1])
    rem = '港%d头下 %s 最弱%s，用该港头最热段 %s 替掉' % (g, rep[1], ('（%.1f%%）' % wv if wv else ''), rep[0])
else:
    rem = '该港头最热段已在底座内，不替换'
if cur.get('rescue'):
    rem += '　｜　当前已连错 %s 期，本期启用连错救援，码数扩到 %d 码' % (d['stat']['streak'], cur['k'])


def big(cs):
    return ' '.join('<b>%s</b>' % x for x in cs.split())


trs = ''
for r in B:
    cls = 'ok' if r['hit'] else 'no'
    trs += ('<tr><td class="sm">%s</td><td>%d</td><td>%d</td><td>%d头</td>'
            '<td class="sm">%s</td><td>%d</td><td>%02d</td>'
            '<td><span class="tag %s">%s</span></td></tr>') % (
        r['d'], r['p'], r['pos'], r['g'], '+'.join(r['sel']), r['k'], r['a'], cls, '中' if r['hit'] else '未中')

nx = ''
for r in rows[1:]:
    rp = r['rep'][0] if r['rep'] else None
    tag = '　小尾+大头特例' if rp == 'SPECIAL' else ('　位置池' if rp == 'POOL' else ('　插%s换%s' % (rp[0], rp[1]) if rp else ''))
    nx += '<div class="nx"><span class="lb">第 %d 期</span><span class="cd">%s</span><div class="sm">%d 码%s</div></div>' % (
        r['pos'], r['codes'], r['k'], tag)

html = open('pick_base.html').read()
mp = {'<<NOW>>': now, '<<AOP>>': str(ao['period']), '<<AOD>>': ao['date'],
      '<<AOS>>': '%02d' % ao['sp'], '<<HKP>>': str(hk['period']), '<<HKD>>': hk['date'],
      '<<HKS>>': '%02d' % hk['sp'], '<<NPID>>': str(ao['period'] + 1), '<<GT>>': str(g),
      '<<NXT>>': str(nxt), '<<CODES>>': big(cur['codes']), '<<KN>>': str(cur['k']),
      '<<SELBASE>>': '+'.join(cur['base']), '<<REM>>': rem, '<<NHIT>>': str(npid),
      '<<NB>>': str(len(B)), '<<RATE>>': str(round(100.0 * npid / len(B))),
      '<<NEXTLIST>>': nx, '<<TRS>>': trs}
for k, v in mp.items():
    html = html.replace(k, v)
open('自动买号.html', 'w').write(html)
print('ok', len(html))
