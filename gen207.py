import json,re
d=json.load(open('mat_99900.json'));AO=json.load(open('ao_draws.json'))
PER={str(x['period']):x['sp'] for x in AO}
ZX={'马':[1,13,25,37,49],'蛇':[2,14,26,38],'龙':[3,15,27,39],'兔':[4,16,28,40],
 '虎':[5,17,29,41],'牛':[6,18,30,42],'鼠':[7,19,31,43],'猪':[8,20,32,44],
 '狗':[9,21,33,45],'鸡':[10,22,34,46],'猴':[11,23,35,47],'羊':[12,24,36,48]}
ODD=['鼠','虎','龙','马','猴','狗'];EVEN=['牛','兔','蛇','羊','鸡','猪']
JQ=['羊','马','牛','猪','狗','鸡'];YS=['猴','蛇','龙','兔','虎','鼠']
TIAN=['兔','马','猴','猪','牛','龙'];DI=['蛇','羊','鸡','狗','鼠','虎']
BO={'红':{1,2,7,8,12,13,18,19,23,24,29,30,34,35,40,45,46},
    '蓝':{3,4,9,10,14,15,20,25,26,31,36,37,41,42,47,48},
    '绿':{5,6,11,16,17,21,22,27,28,32,33,38,39,43,44,49}}
def S(ns):
    r=set()
    for n in ns: r|=set(ZX.get(n,[]))
    return r
def txt(h):
    h=re.sub(r'<br\s*/?>','\n',h or '');h=re.sub(r'</p>|</tr>|</div>','\n',h)
    h=re.sub(r'<[^>]+>','',h).replace('&nbsp;',' ')
    return [l.strip() for l in h.split('\n') if l.strip()]
def parse(kind,l,nxt=''):
    if kind=='sd':
        m=re.search(r'【(单数|双数)\+([^】]+)】',l)
        if not m: return None
        b=ODD if m.group(1)=='单数' else EVEN
        return S(b)|S([c for c in m.group(2) if c in ZX]), set()
    if kind=='jy':
        m=re.search(r'【(家禽|野兽)\+([^】]+)】',l)
        if not m: return None
        b=JQ if m.group(1)=='家禽' else YS
        return S(b)|S([c for c in m.group(2) if c in ZX]), set()
    if kind=='bb':
        m=re.search(r'【([^】]+)】',l)
        bo=re.findall(r'(红|蓝|绿)波',m.group(1)) if m else []
        return (set().union(*[BO[x] for x in bo]) if bo else None), set()
    if kind=='lx':
        m=re.search(r'主\s*([\u4e00-\u9fa5]{6})\s*防\s*([\u4e00-\u9fa5]{3})',l+" "+nxt)
        if not m: return None
        return S(list(m.group(1)))|S(list(m.group(2))), set()
    if kind=='td':
        m=re.search(r'【(天肖|地肖)\+([^】]+)】',l)
        if not m: return None
        b=TIAN if m.group(1)=='天肖' else DI
        return S(b)|S([c for c in m.group(2) if c in ZX]), set()
    if kind=='jg':
        m=re.search(r'【([\u4e00-\u9fa5])】',l)
        if not m or m.group(1) not in ZX: return None
        return set(), S([m.group(1)])
    if kind=='qw':
        m=re.search(r'【([0-9.]+)】',l)
        if not m: return None
        ws=[int(x) for x in m.group(1).split('.') if x]
        return {n for n in range(1,50) if n%10 in ws}, set()
    if kind=='bs':
        m=re.search(r'【(大|小)(单|双)】',l)
        if not m: return None
        da=m.group(1)=='大';dan=m.group(2)=='单'
        return set(), {n for n in range(1,50) if (n>=25)==da and ((n%2==1)==dan)}
    return None
MAP=[('37259261','sd','单双'),('37259262','jy','家野'),('37259263','bb','双波'),
     ('37259264','bs','杀半单双'),('37259378','lx','六肖'),('37259268','td','天地肖'),
     ('37259269','jg','九宫禁一肖'),('37259270','qw','⑦尾')]
REC={}
for aid,kind,name in MAP:
    lines=txt(d[aid]['c'])
    for i,l in enumerate(lines):
        m=re.match(r'(\d{3})期',l)
        if not m: continue
        p=m.group(1); nxt=lines[i+1] if i+1<len(lines) else ''
        r=parse(kind,l,nxt)
        if not r: continue
        res='准' if l.endswith('准') else ('错' if '错' in l else '?')
        REC.setdefault(p,{})[name]=(r,res,l)
print("期数",len(REC),min(REC),max(REC))
ok=bad=0;mism=[]
for p,dd in sorted(REC.items()):
    if p not in PER: continue
    t=PER[p]
    for name,(rec,res,l) in dd.items():
        if res=='?': continue
        pu,ki=rec
        hit=(t in pu) and (t not in ki)
        if hit==(res=='准'): ok+=1
        else:
            bad+=1;mism.append(f"{p} {name} 开{t} 标{res} 我算{'中' if hit else '不中'} :: {l[:60]}")
print(f"自洽 {ok} 对 / {bad} 不符")
for x in mism: print("  ",x)
import json as J
J.dump({p:{k:[sorted(v[0][0]) if v[0] else [],sorted(v[0][1]) if v[0] else [],v[1],v[2]] for k,v in dd.items()} for p,dd in REC.items()},
       open('mat_rules.json','w'),ensure_ascii=False)
