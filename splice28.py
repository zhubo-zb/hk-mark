import json

tpl = open('page28_tpl.html', encoding='utf-8').read()
d = json.load(open('m28_auto.json', encoding='utf-8'))
d24 = json.load(open('m24_auto.json', encoding='utf-8'))
d38 = json.load(open('m38_auto.json', encoding='utf-8'))
ao = json.load(open('ao_draws.json', encoding='utf-8'))
hk = json.load(open('hk_draws.json', encoding='utf-8'))

js = ('var M28H=' + json.dumps(d['hist'], ensure_ascii=False, separators=(',', ':')) + ';\n'
      'var M28_NEXT=' + json.dumps(d['next'], ensure_ascii=False, separators=(',', ':')) + ';\n'
      'var M28_META=' + json.dumps(d['meta'], ensure_ascii=False, separators=(',', ':')) + ';\n'
      'var M24H=' + json.dumps(d24['hist'][-400:], ensure_ascii=False, separators=(',', ':')) + ';\n'
      'var M24_NEXT=' + json.dumps(d24['next'], ensure_ascii=False, separators=(',', ':')) + ';\n'
      'var M24_META=' + json.dumps(d24['meta'], ensure_ascii=False, separators=(',', ':')) + ';\n'
      'var M38H=' + json.dumps(d38['hist'][-400:], ensure_ascii=False, separators=(',', ':')) + ';\n'
      'var M38_NEXT=' + json.dumps(d38['next'], ensure_ascii=False, separators=(',', ':')) + ';\n'
      'var M38_META=' + json.dumps(d38['meta'], ensure_ascii=False, separators=(',', ':')) + ';')
try:
    tailpick = json.load(open('tail_pick.json', encoding='utf-8'))
    js += '\nvar TAILPICK=' + json.dumps(tailpick, ensure_ascii=False, separators=(',', ':')) + ';'
    print('TAILPICK 注入: 第%d期 尾%s' % (tailpick['p'], tailpick['tails']))
except FileNotFoundError:
    js += '\nvar TAILPICK=null;'
    print('TAILPICK 缺失，页面回退锚尾规则')

# 逐期 7 尾真实记录 → 历史记录里的「推荐尾数」用新版口径
try:
    th = json.load(open('tail_hist.json', encoding='utf-8'))
    js += '\nvar TAIL_HIST=' + json.dumps(th['p'], ensure_ascii=False, separators=(',', ':')) + ';'
    js += ('\nvar TAIL_HIST_META=' + json.dumps(
        {'n': th['n'], 'rate': th['rate'], 'label': th['label']},
        ensure_ascii=False, separators=(',', ':')) + ';')
    print('TAIL_HIST 注入: %d 期 %s%%' % (th['n'], th['rate']))
except FileNotFoundError:
    js += '\nvar TAIL_HIST=null;'
    print('TAIL_HIST 缺失，历史记录暂不显示推荐尾数')

# 逐期港彩方法（M8/M10/M12）：供「杀肖」四条法的往期回放使用
try:
    _hm = json.load(open('hk_meth.json', encoding='utf-8'))
    js += '\nvar HK_METH=' + json.dumps(_hm, ensure_ascii=False, separators=(',', ':')) + ';'
    print('HK_METH 注入: %d 期' % len(_hm))
except FileNotFoundError:
    js += '\nvar HK_METH=null;'
    print('HK_METH 缺失，往期回放的港彩法将用澳门同期代用')

# 9 肖（号码级模型→生肖聚合，独立于 38 池）
try:
    _n9 = json.load(open('9x.json', encoding='utf-8'))
    js += '\nvar NINE_HIST=' + json.dumps({h[0]: h[4] for h in _n9['hist']},
                                         ensure_ascii=False, separators=(',', ':')) + ';'
    js += ('\nvar NINE_META=' + json.dumps(
        {'n': _n9['meta']['n'], 'hit': _n9['meta']['hit'], 'rate': _n9['meta']['rate'],
         'codes': len(_n9['next']['nums']), 'asof': _n9['meta']['asof']},
        ensure_ascii=False, separators=(',', ':')) + ';')
    js += ('\nvar NINE_NEXT=' + json.dumps(
        {'p': _n9['next']['p'], 'list': _n9['next']['list'], 'byz': _n9['next']['byz']},
        ensure_ascii=False, separators=(',', ':')) + ';')
    js += ('\nvar NINE_HTML=(function(){var o="",b=NINE_NEXT.byz||{},l=NINE_NEXT.list||[];'
           'for(var i=0;i<l.length;i++){var z=l[i],n=(b[z]||[]).length;'
           'o+=\'<span class="zz-num" style="margin:0 3px 3px 0;text-align:center">\''
           '+\'<b style="font-size:16px">\'+z+\'</b>\''
           '+\'<i style="display:block;font-size:9px;font-style:normal;color:#8a7fa8">\'+n+\'码</i>\''
           '+\'</span>\';}return o;})();')
    print('NINE 注入: %d 期 %s%% 当期 %s' % (_n9['meta']['n'], _n9['meta']['rate'],
                                       '、'.join(_n9['next']['list'])))
except FileNotFoundError:
    js += '\nvar NINE_HIST=null,NINE_META={},NINE_NEXT={},NINE_HTML="";'
    print('9x.json 缺失，9 肖档为空')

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

# 用模型历史替换模板里旧的 HIST（旧 HIST 只到第 331 期且是老算法池）
# 注意：hist 的年份标签不可靠，必须按索引与当年开奖对齐（尾部 len(ao26) 条 ↔ 2026 全年）
_ao26 = sorted([r for r in ao if str(r.get('date', '')).startswith('2026')], key=lambda r: r['date'])
_tail = d38['hist'][-len(_ao26):]
_pend = d38['meta']['pend_p']
HIST = {
    'y': '2026',
    'p': [[int(r['period']), str(r['date'])[5:], int(x[2]), [int(v) for v in str(x[3]).split()]]
          for x, r in zip(_tail, _ao26)],
    'n': {'p': _pend, 'pool': [int(x) for x in d38['next'][str(_pend)].split()], 't7': []},
}
_mm = sum(1 for x, r in zip(_tail, _ao26) if int(x[2]) != int(r['sp']))
_hit = sum(1 for it in HIST['p'] if it[2] in it[3])
_hj = json.dumps(HIST, ensure_ascii=False, separators=(',', ':'))
_lines = out.split('\n')
for _i, _ln in enumerate(_lines):
    if _ln.startswith('var HIST = ') or _ln.startswith('var HIST='):
        _lines[_i] = 'var HIST = ' + _hj + ';'
        break
else:
    raise SystemExit('HIST 行未找到，模板结构变了')
out = '\n'.join(_lines)
# 构建号：每次拼页都不同，页面 autoFresh 靠它判断线上是否已换版（asof 只在开奖后变，不够用）
import datetime
_bstamp = datetime.datetime.now().strftime('%Y%m%d-%H%M')
if out.count('__PBUILD__') != 1:
    raise SystemExit('PBUILD 占位不是 1 个：%d' % out.count('__PBUILD__'))
out = out.replace('__PBUILD__', _bstamp)
print('HIST 期数 %d · 待开 %d 期 %d 码 · 2026 命中 %d/%d = %.2f%%（special 对不上 %d 期）' % (
    len(HIST['p']), _pend, len(HIST['n']['pool']), _hit, len(HIST['p']),
    _hit * 100.0 / max(1, len(HIST['p'])), _mm))
open('港彩澳彩预测.html', 'w', encoding='utf-8').write(out)
meta = d['meta']
print('页面 %d 字节；数据 %d 字节；快照 ao %d 条(%s) hk %d 条(%s)；待开 %d 期 %d 码' % (
    len(out), len(js), len(snap_ao), snap_ao[-1]['date'], len(snap_hk), snap_hk[-1]['date'],
    meta['pend_p'], len(d['next'][str(meta['pend_p'])].split())))

print('24codes', d24['meta']['pend_p'], len(d24['next'][str(d24['meta']['pend_p'])].split()))