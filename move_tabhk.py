import io
P = 'genN.py'
s = io.open(P, encoding='utf-8').read()
start = s.index("# ---- 港彩主表（TABHK=1）")
end = s.index("rows_tab = _rowsHK if _TABHK else rows") + len("rows_tab = _rowsHK if _TABHK else rows")
blk = s[start:end]
s = s[:start] + s[end:]
anchor = "def _bk(frac, src=None):"
assert s.count(anchor) == 1
s = s.replace(anchor, blk + "\n\n" + anchor, 1)
io.open(P, 'w', encoding='utf-8').write(s)
print('moved')
