import io

# ---------- 1. 模板：定义 M38、替换 38 码档、加 m===0 明细 ----------
P = 'page28_tpl.html'
t = io.open(P, encoding='utf-8').read()

if 'var M38=' not in t:
    a = "var M24=_m24src?(_m24src.split(' ').filter(function(x){return x;}).map(Number)):[];"
    assert t.count(a) == 1
    t = t.replace(a, a + "\nvar _m38src=(typeof M38_NEXT!=='undefined'&&M38_NEXT[(_p28||'')])||'';\nvar M38=_m38src?(_m38src.split(' ').filter(function(x){return x;}).map(Number)):[];", 1)

if 'M38_META' not in t:
    i = t.index("{n:'38 码'")
    j = t.index("{n:'28 码'")
    head = t[:i]
    tail = t[j:]
    entry = ("{n:'38 码',h:zzHtml(M38,YEAR),s:'<span style=\"display:block;white-space:normal\">38 码模型 · 自动更新（'+(M38_META.n||0)+' 期回测）</span>"
             "<span style=\"display:block;white-space:nowrap\">→ '+M38.length+' 码"
             "<button type=\"button\" class=\"tri\" style=\"font-size:13px;padding:0 0 0 3px\" onclick=\"modShow(this,0)\">▸</button> · 命中 '+(M38_META.hit||0)+' 期 · '+(M38_META.rate||0).toFixed(2)+'\\u0025 · 均 '+(M38_META.avg||0).toFixed(1)+' 码</span>"
             "<span style=\"display:block;white-space:nowrap;color:#8a7fa8\">2026 年 '+(M38_META.n26||0)+' 期 '+(M38_META.rate26||0).toFixed(2)+'\\u0025（'+(M38_META.hit26||0)+' 中 / '+((M38_META.n26||0)-(M38_META.hit26||0))+' 未）</span>"
             "<span style=\"display:block;white-space:nowrap;color:#7fd8a0\">码表更新 '+(M38_META.asof||'')+' · 待开 '+(M38_META.pend_p||0)+' 期</span>"
             "+((M38.length?'':'<span style=\"display:block;white-space:nowrap;color:#ff8a65\">本期码表未更新，请补数据</span>'))},\n")
    t = head + entry + tail

if 'MD_CACHE[0]' not in t:
    a = " if(MD_CACHE[m])return MD_CACHE[m];"
    assert t.count(a) == 1
    blk = ("\n if(m===0&&typeof M38H!=='undefined'){var rows0=[],hit0=0,cd0=0;\n"
           "  for(var i0=0;i0<M38H.length;i0++){var y0=M38H[i0][0],p0=M38H[i0][1],s0=M38H[i0][2],c0=M38H[i0][3];\n"
           "   var l0=c0.split(' ');var ok0=l0.indexOf(('0'+s0).slice(-2))>=0;if(ok0)hit0++;cd0+=l0.length;\n"
           "   rows0.unshift({p:p0,d:String(y0),sp:s0,n:l0.length,ok:ok0});}\n"
           "  MD_CACHE[0]={rows:rows0,n:rows0.length,hit:hit0,rate:rows0.length?hit0*100/rows0.length:0,avg:rows0.length?cd0/rows0.length:0};\n"
           "  return MD_CACHE[0];}")
    t = t.replace(a, a + blk, 1)

io.open(P, 'w', encoding='utf-8').write(t)
print('template ok', 'M38=' in t, 'MD_CACHE[0]' in t)

# ---------- 2. 拼装脚本：注入 M38 三件套 ----------
S = 'splice28.py'
s = io.open(S, encoding='utf-8').read()
if 'M38H' not in s:
    old = "      'var M24_META=' + json.dumps(d24['meta'], ensure_ascii=False, separators=(',', ':')) + ';')"
    assert s.count(old) == 1
    new = ("      'var M24_META=' + json.dumps(d24['meta'], ensure_ascii=False, separators=(',', ':')) + ';\\n'\n"
           "      'var M38H=' + json.dumps(d38['hist'][-400:], ensure_ascii=False, separators=(',', ':')) + ';\\n'\n"
           "      'var M38_NEXT=' + json.dumps(d38['next'], ensure_ascii=False, separators=(',', ':')) + ';\\n'\n"
           "      'var M38_META=' + json.dumps(d38['meta'], ensure_ascii=False, separators=(',', ':')) + ';')")
    s = s.replace(old, new, 1)
    s = s.replace("d24 = json.load(open('m24_auto.json', encoding='utf-8'))",
                  "d24 = json.load(open('m24_auto.json', encoding='utf-8'))\nd38 = json.load(open('m38_auto.json', encoding='utf-8'))", 1)
    io.open(S, 'w', encoding='utf-8').write(s)
print('splice ok')
