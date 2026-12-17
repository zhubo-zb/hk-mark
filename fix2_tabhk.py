import io
P = 'genN.py'
s = io.open(P, encoding='utf-8').read()

# 1) 取出已有港彩主表块（第 112 行到 rows_tab 行）
start = s.index("# ---- 港彩主表（TABHK=1）")
end = s.index("rows_tab = _rowsHK if _TABHK else rows") + len("rows_tab = _rowsHK if _TABHK else rows")
blk = s[start:end]
s = s[:start] + s[end:]
# 删掉倒数的 if _TABHK 缩进块（现在在 for 循环内、位置不对）
if "        r = dict(r); r['pa'] = _prev_hk(r['d'])" in s:
    s = s.replace("    if _TABHK:\n        r = dict(r); r['pa'] = _prev_hk(r['d'])\n", "", 1)

# 2) _bk 支持 src
old_def = "def _bk(frac):\n    import collections as _c2\n    n=max(1,int(len(rows)*frac))"
assert s.count(old_def) == 1, s.count(old_def)
s = s.replace(old_def, "def _bk(frac, src=None):\n    import collections as _c2\n    _src = rows if src is None else src\n    n=max(1,int(len(_src)*frac))", 1)
s = s.replace("    for _r in rows[:n]:", "    for _r in _src[:n]:")

# 3) 把港彩主表块插到 _bk 定义之前
s = s.replace("def _bk(frac, src=None):", blk + "\n\n_DUMMY_DEF = 0\ndef _bk(frac, src=None):", 1)

# 4) 基线调用与周期调用带 src
s = s.replace("_d1,_d2,_d3,_d4=_bk(0.6) if not _TABHK else _bk_alt(0.6)",
              "_d1,_d2,_d3,_d4=_bk(0.6, rows_tab)", 1)
s = s.replace("(_bk_alt((i+BURN)/len(rows)) if _TABHK else _bk((i+BURN)/len(rows)))",
              "_bk((i+BURN)/max(1,len(rows_tab)), rows_tab)", 1)

# 5) 推断侧换条件量
s = s.replace("for i,r in enumerate(recs):", "for i,r in enumerate(recs):\n    if _TABHK:\n        r = dict(r); r['pa'] = _prev_hk(r['d'])", 1)

io.open(P, 'w', encoding='utf-8').write(s)
print('ok', s.count('rows_tab'), s.count('_src'))
