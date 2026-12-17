import io

p = 'page28_tpl.html'
s = io.open(p, encoding='utf-8').read()

start = s.index("{n:'28 码',h:zzHtml(M28,YEAR)")
end = s.index("html+='<div class=\"p-row\" id=\"modRow\">", start)
new = (
    "{n:'28 码',h:zzHtml(M28,YEAR),s:'"
    "<span style=\"display:block;white-space:normal\">28 码模型 · 自动更新（'+(M28_META.n||0)+' 期回测）</span>"
    "<span style=\"display:block;white-space:nowrap\">→ '+M28.length+' 码"
    "<button type=\"button\" class=\"tri\" style=\"font-size:13px;padding:0 0 0 3px\" onclick=\"modShow(this,4)\">▸</button>"
    " · 命中 '+(M28_META.hit||0)+' 期 · '+(M28_META.rate||0).toFixed(2)+'% · 均 '+(M28_META.avg||0).toFixed(1)+' 码</span>"
    "<span style=\"display:block;white-space:nowrap;color:#8a7fa8\">2026 年 '+(M28_META.n26||0)+' 期 '+(M28_META.rate26||0).toFixed(2)+'%"
    "（'+(M28_META.hit26||0)+' 中 / '+((M28_META.n26||0)-(M28_META.hit26||0))+' 未）</span>"
    "<span style=\"display:block;white-space:nowrap;color:#7fd8a0\">码表更新 '+(M28_META.asof||'')+'"
    " · 待开 '+(M28_META.pend_p||0)+' 期（pos'+(M28_META.pend_pos||0)+' · 港特'+(M28_META.pend_hs||0)+' · 上期'+(M28_META.pend_pa||0)+'）</span>'"
    "+(M28.length?'':'<span style=\"display:block;white-space:nowrap;color:#ff8a65\">本期码表未更新，请补数据</span>')}];"
)

s = s[:start] + new + s[end:]
io.open(p, 'w', encoding='utf-8').write(s)
print('ok', len(s))
i = s.index("{n:'28 码'")
print(s[i:i + 90])
print('bad markers:', s.count('MISSING'), s.count('__M28DAT__'))
