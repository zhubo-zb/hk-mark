import io

P = 'page28_tpl.html'
t = io.open(P, encoding='utf-8').read()
start = t.index('window.POOL_DEF=[')
end = t.index('];html+=\'<div class="p-row" id="modRow">')

E38 = r'''{n:'38 码',h:zzHtml(ml_buy,YEAR),s:'全 38 码 · 330 期实测 82.12\u0025 · 平衡赔率 46.3（基准）<button type="button" class="tri" style="font-size:13px;padding:0 0 0 3px" onclick="modShow(this,0)">▸</button>'}'''

E28 = r'''{n:'28 码',h:zzHtml(M28,YEAR),s:'<span style="display:block;white-space:normal">28 码模型 · 自动更新（'+(M28_META.n||0)+' 期回测）</span><span style="display:block;white-space:nowrap">→ '+M28.length+' 码<button type="button" class="tri" style="font-size:13px;padding:0 0 0 3px" onclick="modShow(this,4)">▸</button> · 命中 '+(M28_META.hit||0)+' 期 · '+(M28_META.rate||0).toFixed(2)+'\u0025 · 均 '+(M28_META.avg||0).toFixed(1)+' 码</span><span style="display:block;white-space:nowrap;color:#8a7fa8">2026 年 '+(M28_META.n26||0)+' 期 '+(M28_META.rate26||0).toFixed(2)+'\u0025（'+(M28_META.hit26||0)+' 中 / '+((M28_META.n26||0)-(M28_META.hit26||0))+' 未）</span><span style="display:block;white-space:nowrap;color:#7fd8a0">码表更新 '+(M28_META.asof||'')+' · 待开 '+(M28_META.pend_p||0)+' 期（pos'+(M28_META.pend_pos||0)+' · 港特'+(M28_META.pend_hs||0)+' · 上期'+(M28_META.pend_pa||0)+'）</span>'+(M28.length?'':'<span style="display:block;white-space:nowrap;color:#ff8a65">本期码表未更新，请补数据</span>')}'''

E24 = r'''{n:'24 码',h:zzHtml(M24,YEAR),s:'<span style="display:block;white-space:normal">24 码模型 · 自动更新（'+(M24_META.n||0)+' 期回测）</span><span style="display:block;white-space:nowrap">→ '+M24.length+' 码<button type="button" class="tri" style="font-size:13px;padding:0 0 0 3px" onclick="modShow(this,5)">▸</button> · 命中 '+(M24_META.hit||0)+' 期 · '+(M24_META.rate||0).toFixed(2)+'\u0025 · 均 '+(M24_META.avg||0).toFixed(1)+' 码</span><span style="display:block;white-space:nowrap;color:#8a7fa8">2026 年 '+(M24_META.n26||0)+' 期 '+(M24_META.rate26||0).toFixed(2)+'\u0025（'+(M24_META.hit26||0)+' 中 / '+((M24_META.n26||0)-(M24_META.hit26||0))+' 未）</span><span style="display:block;white-space:nowrap;color:#7fd8a0">码表更新 '+(M24_META.asof||'')+' · 待开 '+(M24_META.pend_p||0)+' 期</span>'+(M24.length?'':'<span style="display:block;white-space:nowrap;color:#ff8a65">本期码表未更新，请补数据</span>')}'''

block = 'window.POOL_DEF=[\n' + E38 + ',\n' + E28 + ',\n' + E24
t = t[:start] + block + t[end:]
io.open(P, 'w', encoding='utf-8').write(t)
print('ok rebuilt', len(block), 'corrupt left', t.count('%!'))
