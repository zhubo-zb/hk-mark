import io, json, bisect, datetime

P = 'genN.py'
s = io.open(P, encoding='utf-8').read()

anchor = "TOPS={'Z':_a,'HK':_b}"
if 'TABHK' not in s:
    blk = """
# ---- 港彩主表（TABHK=1）：用港彩自身序列建先验表，条件量同步换成港彩值 ----
_TABHK = os.environ.get('TABHK','0') == '1'
_hk_s = sorted(_hk, key=lambda r: (r['date'], int(r['period'])))
_hk_sp = {r['date']: int(r['sp']) for r in _hk_s}
_aodates = sorted(set(rr['d'] for rr in recs))
def _prev_hk(date):
    i = bisect.bisect_right([r['date'] for r in _hk_s], date) - 1
    return int(_hk_s[i-1]['sp']) if i >= 1 else 0
def _ao_pos(date):
    j = bisect.bisect_left(_aodates, date)
    return min(j + 1, 6)
_rowsHK = []
for _r in _hk_s:
    _sp = int(_r['sp'])
    _rowsHK.append({'d': _r['date'], 'hs': _sp, 'pa': _prev_hk(_r['date']) if _r['date'] != _hk_s[0]['date'] else 0,
                    'sg': seg_of2(_sp), 'pos': _ao_pos(_r['date'])})
rows_tab = _rowsHK if _TABHK else rows
"""
    s = s.replace(anchor, blk + anchor, 1)

s = s.replace("_a,_b,_h,_a4,_a5,_a6,_q1,_q2,_q3,_q4,_d1,_d2,_d3,_d4=_bk(0.6)",
              "_a,_b,_h,_a4,_a5,_a6,_q1,_q2,_q3,_q4,_d1,_d2,_d3,_d4=_bk(0.6) if not _TABHK else _bk_alt(0.6)", 1)
s = s.replace("_t1,_t2,_t3,_t4,_t5,_t6,_q1,_q2,_q3,_q4,_d1,_d2,_d3,_d4=_bk((i+BURN)/len(rows))",
              "_t1,_t2,_t3,_t4,_t5,_t6,_q1,_q2,_q3,_q4,_d1,_d2,_d3,_d4=(_bk_alt((i+BURN)/len(rows)) if _TABHK else _bk((i+BURN)/len(rows)))", 1)

# _bk_alt: 与 _bk 同算法，但用 rows_tab
old_bk_def = "def _bk(frac):"
if '_bk_alt' not in s:
    s = s.replace(old_bk_def, "_def_bk_placeholder = 1\ndef _bk_alt(frac):\n    return _bk(frac, _rows_tab)\n\ndef _bk(frac):", 1)
    s = s.replace("def _bk(frac):\n    import collections as _c2\n    n=max(1,int(len(rows)*frac))",
                  "def _bk(frac, src=None):\n    import collections as _c2\n    _src = src if src is not None else rows_tab\n    n=max(1,int(len(_src)*frac))", 1)
    s = s.replace("    for _r in rows[:n]:\n        _ps=_r['pa']", "    for _r in _src[:n]:\n        _ps=_r['pa']", 1)
    s = s.replace("    for _r in rows[:n]:\n        tQ1", "    for _r in _src[:n]:\n        tQ1", 1)

# 推断侧：TABHK 时把 r 的前一特码换成港彩上一期特码
body_anchor = "for i,r in enumerate(recs):"
if '_TABHK' in s and "r['pa']=_prev_hk" not in s:
    s = s.replace(body_anchor, body_anchor + "\n    if _TABHK:\n        r = dict(r); r['pa'] = _prev_hk(r['d'])", 1)

io.open(P, 'w', encoding='utf-8').write(s)
print('patched')
