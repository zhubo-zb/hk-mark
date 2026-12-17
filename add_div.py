import io
P = 'genN.py'
s = io.open(P, encoding='utf-8').read()
blk = '''    _dl=float(os.environ.get('DIVL','0')); _dz=float(os.environ.get('DIVZ','0'))
    if _dl or _dz:
        _n24=int(os.environ.get('CAP','24')); _pool=list(cd); _got=[]
        while len(_got)<_n24 and _pool:
            _best=None; _bs=1e9
            for _c in _pool:
                _pen=_dl*sum(1 for x in _got if x%10==_c%10)+_dz*sum(1 for x in _got if zhi(x,r['d'])==zhi(_c,r['d']))
                _v=sc(_c)+_pen
                if _v<_bs: _bs=_v; _best=_c
            _got.append(_best); _pool.remove(_best)
        cd=sorted(_got)
'''
anchor = "    _twin=int(os.environ.get('TAILR','0'))"
assert s.count(anchor) == 1
s = s.replace(anchor, blk + anchor, 1)
io.open(P, 'w', encoding='utf-8').write(s)
print('ok')
