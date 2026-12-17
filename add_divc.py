import io
P = 'genN.py'
s = io.open(P, encoding='utf-8').read()
old = """            for _c in _pool:
                _pen=_dl*sum(1 for x in _got if x%10==_c%10)+_dz*sum(1 for x in _got if zhi(x,r['d'])==zhi(_c,r['d']))"""
new = """            _core=int(os.environ.get('DIVC','0'))
            for _c in _pool:
                if _core and len(_got) < _core:
                    _pen=0.0
                else:
                    _pen=_dl*sum(1 for x in _got if x%10==_c%10)+_dz*sum(1 for x in _got if zhi(x,r['d'])==zhi(_c,r['d']))"""
assert s.count(old) == 1
s = s.replace(old, new, 1)
io.open(P, 'w', encoding='utf-8').write(s)
print('ok')
