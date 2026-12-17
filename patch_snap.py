import io

p = 'page28_tpl.html'
s = io.open(p, encoding='utf-8').read()

old = ("var attempt=function(){return Promise.all([fetch_lottery(2,100),fetch_hk_latest()]);};\n"
       "return attempt().catch(function(e){return new Promise(function(res){setTimeout(function(){res(attempt());},1200);});})")
assert s.count(old) == 1, s.count(old)
new = (old +
       ".catch(function(e){try{setSync('直连失败 · 用内置开奖数据（更新至 '"
       "+((STATIC_AO[STATIC_AO.length-1]||{}).date||'')+'）',true);}catch(_x){}"
       "return [STATIC_AO.slice(),STATIC_HK.slice()];})")
s = s.replace(old, new, 1)

mark = "function loadAll(){"
assert s.count(mark) == 1
s = s.replace(mark, "function loadAll(){/*__SNAP__*/", 1)

io.open(p, 'w', encoding='utf-8').write(s)
print('patched', len(s), 'snap marker', s.count('/*__SNAP__*/'), 'fallback', s.count('直连失败'))
