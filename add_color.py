import io
P = 'genN.py'
s = io.open(P, encoding='utf-8').read()

if 'def colorof' not in s:
    red = [1, 2, 7, 8, 12, 13, 18, 19, 23, 24, 29, 30, 34, 35, 40, 45, 46]
    blue = [3, 4, 9, 10, 14, 15, 20, 25, 26, 31, 36, 37, 41, 42, 47, 48]
    body = ('def colorof(c):\n'
            '    if c in ' + repr(set(red)) + ': return 0\n'
            '    if c in ' + repr(set(blue)) + ': return 1\n'
            '    return 2\n')
    anchor = 'def seg_of2(c):'
    s = s.replace(anchor, body + anchor, 1)

blk = ("    _wcl=float(os.environ.get('WCL','0')); _ctop=int(os.environ.get('CTOP','0')); _cw=int(os.environ.get('CWIN','300'))\n"
       "    _hc=set()\n"
       "    if _wcl and _ctop:\n"
       "        _cc=[0,0,0]\n"
       "        for _rr in recs[max(0,i-_cw):i]: _cc[colorof(_rr['a'])]+=1\n"
       "        _hc=set(sorted(range(3),key=lambda t:-_cc[t])[:_ctop])\n")
anchor2 = "    _dl=float(os.environ.get('DIVL','0'))"
assert s.count(anchor2) == 1
s = s.replace(anchor2, blk + anchor2, 1)

s = s.replace("BZ*(1.0 if zhi(c,r['d']) in _zodis else 0)-BT*(1.0 if (c%10) in _tops_tails else 0.0))[:_cap]",
              "BZ*(1.0 if zhi(c,r['d']) in _zodis else 0)-BT*(1.0 if (c%10) in _tops_tails else 0.0)-_wcl*(1.0 if colorof(c) in _hc else 0))[:_cap]", 1)
s = s.replace("RZ1*(1.0 if zhi(c,r['d']) in _zodis else 0)-RT1*(1.0 if (c%10) in _tops_tails else 0.0))[:_cap]",
              "RZ1*(1.0 if zhi(c,r['d']) in _zodis else 0)-RT1*(1.0 if (c%10) in _tops_tails else 0.0)-_wcl*(1.0 if colorof(c) in _hc else 0))[:_cap]", 1)
s = s.replace("RZ2*(1.0 if zhi(c,r['d']) in _zodis else 0)-RT2*(1.0 if (c%10) in _tops_tails else 0.0))[:_cap]",
              "RZ2*(1.0 if zhi(c,r['d']) in _zodis else 0)-RT2*(1.0 if (c%10) in _tops_tails else 0.0)-_wcl*(1.0 if colorof(c) in _hc else 0))[:_cap]", 1)
io.open(P, 'w', encoding='utf-8').write(s)
print('ok', s.count('colorof('))
