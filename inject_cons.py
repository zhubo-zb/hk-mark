# -*- coding: utf-8 -*-
"""把「共识分层标注」注入页面：38 码档每个号按三池共识度上色 + 图例。

改动四处（全部 assert 命中，失败不改文件）：
 1) CSS 追加 .lv3/.lv2/.lv1/.zz-lg 样式
 2) zzHtml 增加第 4 参数 cmap，号码 span 带 lv 类
 3) M38/M28/M24 生成后，计算 CONS[code]=1|2|3
 4) 38 码档渲染传 CONS，并在号码下方追加图例（含历史纯度）
"""
import re
import shutil
import json

P = '港彩澳彩预测.html'
shutil.copyfile(P, P + '.bak_cons')

s = open(P, encoding='utf-8').read()
orig_len = len(s)

# 1) CSS
old_css = '.zz-num{display:inline-block;text-align:center}'
new_css = ('.zz-num{display:inline-block;text-align:center}'
           '.zz-num.lv3{color:#ffcf5c;font-weight:800;text-shadow:0 0 6px rgba(255,207,92,.45)}'
           '.zz-num.lv2{color:#7fd8ff;font-weight:600}'
           '.zz-num.lv1{color:#75758a}'
           '.zz-lg{display:block;margin:3px 0 0;font-size:12px;line-height:1.55;white-space:normal}'
           '.zz-lg i{font-style:normal;margin-right:8px;white-space:nowrap}')
assert s.count(old_css) == 1, 'css site'
s = s.replace(old_css, new_css, 1)

# 2) zzHtml 支持 cmap
old_fn = ("function zzHtml(pool,y,sp){var g=zzGroups(pool,y);if(!g.length)return '';var h='<div class=\"zz-line\">';"
          "for(var i=0;i<g.length;i++){h+='<span class=\"zz-g\"><i class=\"zz\">'+g[i][0]+'</i><span class=\"zz-n\">';"
          "h+=g[i][1].map(function(n){var t=('0'+n).slice(-2);return '<span class=\"zz-num\">'+((sp&&n===sp)?('<b>'+t+'</b>'):t)+'</span>';}).join('');"
          "h+='</span></span>';}return h+'</div>';}")
assert s.count(old_fn) == 1, 'fn site'
new_fn = ("function zzHtml(pool,y,sp,cmap){var g=zzGroups(pool,y);if(!g.length)return '';var h='<div class=\"zz-line\">';"
          "for(var i=0;i<g.length;i++){h+='<span class=\"zz-g\"><i class=\"zz\">'+g[i][0]+'</i><span class=\"zz-n\">';"
          "h+=g[i][1].map(function(n){var t=('0'+n).slice(-2);var lc=(cmap&&cmap[n])?(' lv'+cmap[n]):'';"
          "return '<span class=\"zz-num'+lc+'\">'+((sp&&n===sp)?('<b>'+t+'</b>'):t)+'</span>';}).join('');"
          "h+='</span></span>';}return h+'</div>';}")
s = s.replace(old_fn, new_fn, 1)

# 3) CONS 计算 + 图例函数（插在 _toNums 之后、M38 定义之后）
anchor = "var M28=_toNums(_n28.v),M24=_toNums(_n24.v),M38=_toNums(_n38.v);"
assert s.count(anchor) == 1, 'anchor site'
cons_js = anchor + (
"\nvar CONS={};(function(){try{var a={},b={};M28.forEach(function(n){a[n]=1;});M24.forEach(function(n){b[n]=1;});"
"M38.forEach(function(n){CONS[n]=1+(a[n]?1:0)+(b[n]?1:0);});}catch(e){}})();"
"\nfunction consLegend(){try{if(!M38||!M38.length)return '';var c3=0,c2=0,c1=0;M38.forEach(function(n){"
"var v=CONS[n]||1;if(v===3)c3++;else if(v===2)c2++;else c1++;});"
"return '<span class=\"zz-lg\"><i style=\"color:#ffcf5c\">★三池共识 '+c3+' 个 · 开出率 3.00%（1510/50353）</i>"
"<i style=\"color:#7fd8ff\">○两池 '+c2+' 个 · 1.54%（167/10816）</i>"
"<i style=\"color:#75758a\">· 仅38池 '+c1+' 个 · 1.27%（267/21063）</i></span>"
"<span class=\"zz-lg\" style=\"color:#8a7fa8\">按「该号同时出现在几个池」分层统计的每码真实开出率；越亮越优先。近30期：★3.58% / ○0.64% / ·1.41%</span>';"
"}catch(e){return '';}}"
)
s = s.replace(anchor, cons_js, 1)

# 4) 38 码档渲染传入 CONS + 图例
old_r = "{n:'38 码',h:zzHtml(M38,YEAR),s:'"
assert s.count(old_r) == 1, 'render site'
new_r = "{n:'38 码',h:zzHtml(M38,YEAR,null,CONS)+consLegend(),s:'"
s = s.replace(old_r, new_r, 1)

open(P, 'w', encoding='utf-8').write(s)
print('改写完成，长度 %d -> %d' % (orig_len, len(s)))
