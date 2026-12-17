import json

tpl = open('page28_tpl.html', encoding='utf-8').read()
d = json.load(open('m28_auto.json', encoding='utf-8'))
d24 = json.load(open('m24_auto.json', encoding='utf-8'))
ao = json.load(open('ao_draws.json', encoding='utf-8'))
hk = json.load(open('hk_draws.json', encoding='utf-8'))

js = ('var M28H=' + json.dumps(d['hist'], ensure_ascii=False, separators=(',', ':')) + ';\n'
      'var M28_NEXT=' + json.dumps(d['next'], ensure_ascii=False, separators=(',', ':')) + ';\n'
      'var M28_META=' + json.dumps(d['meta'], ensure_ascii=False, separators=(',', ':')) + ';\n'
      'var M24H=' + json.dumps(d24['hist'][-400:], ensure_ascii=False, separators=(',', ':')) + ';\n'
      'var M24_NEXT=' + json.dumps(d24['next'], ensure_ascii=False, separators=(',', ':')) + ';\n'
      'var M24_META=' + json.dumps(d24['meta'], ensure_ascii=False, separators=(',', ':')) + ';')

ao_sorted = sorted(ao, key=lambda r: (r['date'], int(r['period'])))
hk_sorted = sorted(hk, key=lambda r: (r['date'], int(r['period'])))
snap_ao = [{'date': r['date'], 'period': int(r['period']), 'loSn': str(r['period']),
            'pingmas': r['nums'], 'special': int(r['sp'])} for r in ao_sorted[-150:]]
snap_hk = [{'date': r['date'], 'period': int(r['period']), 'loSn': str(r['period']),
            'pingmas': r['nums'], 'special': int(r['sp'])} for r in hk_sorted[-150:]]
prune = ("try{var _lg=JSON.parse(localStorage.getItem('last_good_data')||'null');"
         "if(_lg&&_lg.hk&&_lg.hk.length&&STATIC_HK.length)"
         "{var _lh=_lg.hk[_lg.hk.length-1].date,_sh=STATIC_HK[STATIC_HK.length-1].date;"
         "if(String(_lh)<String(_sh)){localStorage.removeItem('last_good_data');}}}catch(_e){}")
snap = ('STATIC_AO=' + json.dumps(snap_ao, separators=(',', ':')) + ';'
        'STATIC_HK=' + json.dumps(snap_hk, separators=(',', ':')) + ';' + prune)

out = tpl.replace('/*__M28DAT__*/', js).replace('/*__SNAP__*/', snap)
open('港彩澳彩预测.html', 'w', encoding='utf-8').write(out)
meta = d['meta']
print('页面 %d 字节；数据 %d 字节；快照 ao %d 条(%s) hk %d 条(%s)；待开 %d 期 %d 码' % (
    len(out), len(js), len(snap_ao), snap_ao[-1]['date'], len(snap_hk), snap_hk[-1]['date'],
    meta['pend_p'], len(d['next'][str(meta['pend_p'])].split())))

print('24codes', d24['meta']['pend_p'], len(d24['next'][str(d24['meta']['pend_p'])].split()))