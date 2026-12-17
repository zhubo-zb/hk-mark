import io, sys

p = 'page28_tpl.html'
s = io.open(p, encoding='utf-8').read()
orig = len(s)

# 1) 不再让页面自算的投票杀号池覆盖模型 HIST
old_apply = """  var res=computePools(draws);
  if(!res||!res.periods.length||!res.next)return false;
  var p=[],i;
  for(i=0;i<res.periods.length;i++){var r=res.periods[i];p.push([r.p,r.d,r.sp,r.pool]);}
  HIST.y=res.year; HIST.p=p;
  var lastP=res.periods.length?res.periods[res.periods.length-1].p:0;
  HIST.n={p:lastP+1, pool:res.next.pool, t7:(HIST.n&&HIST.n.t7)?HIST.n.t7:[]};"""
new_apply = """  var res=computePools(draws);
  if(!res||!res.periods.length||!res.next)return false;
  /* 历史码池以模型 38 码为准（页面自算的投票杀号池只有 82%，不再覆盖 HIST） */
  var __keepModel=!(window.__KEEP_MODEL_HIST===false)&&HIST&&HIST.p&&HIST.p.length>60;
  if(!__keepModel){
    var p=[],i;
    for(i=0;i<res.periods.length;i++){var r=res.periods[i];p.push([r.p,r.d,r.sp,r.pool]);}
    HIST.y=res.year; HIST.p=p;
    var lastP=res.periods.length?res.periods[res.periods.length-1].p:0;
    HIST.n={p:lastP+1, pool:res.next.pool, t7:(HIST.n&&HIST.n.t7)?HIST.n.t7:[]};
  }"""
assert s.count(old_apply) == 1, 'apply 段落未唯一命中 %d' % s.count(old_apply)
s = s.replace(old_apply, new_apply)

# 2) autoFresh 改成比对构建号（asof 只随开奖变，换版不触发）
old_af = """function autoFresh(){try{var _k='dv_chk_v1';var _t=parseInt(localStorage.getItem(_k)||'0',10)||0;if(Date.now()-_t<10800000)return;localStorage.setItem(_k,String(Date.now()));var _self=location.href.split('#')[0].split('?')[0];if(!/^https?:/.test(_self))return;var _u=_self+'?dv='+Date.now()+Math.floor(Math.random()*1000);fetch(_u,{cache:'no-store'}).then(function(r){return r.ok?r.text():null;}).then(function(t){if(!t)return;var _m=/M38_META=\\{"asof":"([^"]+)"/.exec(t);if(_m&&_m[1]&&_m[1]!==(M38_META.asof||'')){location.replace(_self+'?rv='+Date.now());}}).catch(function(){});}catch(e){}}"""
new_af = """var PBUILD='__PBUILD__';
function autoFresh(){try{var _k='dv_chk_v2';var _t=parseInt(localStorage.getItem(_k)||'0',10)||0;if(Date.now()-_t<900000)return;localStorage.setItem(_k,String(Date.now()));var _self=location.href.split('#')[0].split('?')[0];if(!/^https?:/.test(_self))return;var _u=_self+'?dv='+Date.now()+Math.floor(Math.random()*1000);fetch(_u,{cache:'no-store'}).then(function(r){return r.ok?r.text():null;}).then(function(t){if(!t)return;var _mb=/PBUILD='([^']+)'/.exec(t);if(_mb&&_mb[1]&&_mb[1]!==PBUILD){location.replace(_self+'?rv='+Date.now());}else{var _m=/M38_META=\\{"asof":"([^"]+)"/.exec(t);if(_m&&_m[1]&&_m[1]!==(M38_META.asof||'')){location.replace(_self+'?rv='+Date.now());}}}).catch(function(){});}catch(e){}}"""
assert s.count(old_af) == 1, 'autoFresh 段未唯一命中 %d' % s.count(old_af)
s = s.replace(old_af, new_af)

# 3) 版本行显示构建时间
old_v = """_vt.textContent='数据版本 '+(M38_META.asof||'—')+'｜第'+(window.POOL_PERIOD||'?')+'期码表'+(_fbw?'（期号回退显示）':'');"""
new_v = """_vt.textContent='数据版本 '+(M38_META.asof||'—')+'｜第'+(window.POOL_PERIOD||'?')+'期码表｜版'+PBUILD+(_fbw?'（期号回退显示）':'');"""
assert s.count(old_v) == 1, '版本行未唯一命中 %d' % s.count(old_v)
s = s.replace(old_v, new_v)

io.open(p, 'w', encoding='utf-8').write(s)
print('模板已改：%d -> %d 字符，PBUILD 占位 %d 个' % (orig, len(s), s.count('__PBUILD__')))
