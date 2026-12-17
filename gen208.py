import json,re
d=json.load(open('mat_99900.json'));L=json.load(open('mat_99900_list.json'));AO=json.load(open('ao_draws.json'))
PER={str(x['period']):x['sp'] for x in AO if x['date'].startswith('2026')}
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
        m=re.search(r'【(家禽|野兽|家畜)\+([^】]+)】',l)
        if not m: return None
        b=JQ if m.group(1)!='野兽' else YS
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
    if kind=='3x':
        m=re.search(r'③肖:([\u4e00-\u9fa5]{3})(?:➠防([\u4e00-\u9fa5]{3}))?',l)
        if not m: return None
        return S(list(m.group(1))), set()
    if kind=='2x':
        m=re.search(r'([\u4e00-\u9fa5])\s*\+\s*([\u4e00-\u9fa5])',l)
        return None
    return None
MAP=[('37259261','sd','单双必中'),('37259262','jy','家野'),('37259263','bb','双波'),
     ('37259264','bs','杀半单双'),('37259378','lx','六肖'),('37259268','td','天地肖'),
     ('37259269','jg','九宫禁一肖'),('37259270','qw','⑦尾')]
REC={}
for aid,kind,name in MAP:
    lines=txt(d[aid]['c'])
    for i,l in enumerate(lines):
        m=re.match(r'(\d{3})期',l)
        if not m: continue
        p=m.group(1);nxt=lines[i+1] if i+1<len(lines) else ''
        r=parse(kind,l,nxt)
        if not r: continue
        res='准' if l.endswith('准') else ('错' if '错' in l else '?')
        REC.setdefault(p,{})[name]=r
print("期数",len(REC),"范围",min(REC),max(REC))
# 单栏目命中率（杀型正向化：准=杀对）
PUSH=['单双必中','家野','双波','六肖','天地肖','⑦尾']
KILL=['杀半单双','九宫禁一肖']
print(f"\n{'栏目':<12}{'期数':>5}{'准':>5}{'命中%':>8}{'均码':>7}{'保本%':>8}{'每期':>8}{'净':>7}")
for name in PUSH+KILL:
    h=t=0;sz=0;net=0
    for p,dd in REC.items():
        if name not in dd or p not in PER: continue
        pu,ki=dd[name];sp=PER[p]
        if name in PUSH:
            hit=sp in pu; n=len(pu); sz+=n
            net += (47-n) if hit else -n
        else:
            hit=sp not in ki; n=49-len(ki); sz+=n
            net += (47-n) if hit else -n
        t+=1;h+=hit
    print(f"{name:<12}{t:>5}{h:>5}{100*h/t:>8.2f}{sz/t:>7.1f}{100*(sz/t)/47:>8.2f}{net/t:>+8.2f}{net:>+7d}")
# 多栏目交集
print(f"\n{'交集组合':<34}{'期数':>5}{'均码':>7}{'命中%':>8}{'保本%':>8}{'每期':>8}{'净':>7}{'连错':>5}")
def run(names,use_kill=True,minn=1):
    t=h=0;sz=0;net=0;cur=mx=0
    for p,dd in REC.items():
        if p not in PER: continue
        if not all(n in dd for n in names): continue
        pu=set(range(1,50));ki=set()
        for n in names:
            a,b=dd[n]
            if n in KILL: ki|=b
            else: pu&=a
        if use_kill: pu-=ki
        n=len(pu)
        if n<minn: continue
        sp=PER[p];hit=sp in pu
        sz+=n;net+=(47-n) if hit else -n;t+=1;h+=hit
        if hit: cur=0
        else: cur+=1;mx=max(mx,cur)
    if t==0: return
    print(f"{'+'.join(names):<34}{t:>5}{sz/t:>7.1f}{100*h/t:>8.2f}{100*(sz/t)/47:>8.2f}{net/t:>+8.2f}{net:>+7d}{mx:>5}")
run(PUSH)
run(['单双必中','家野','双波','天地肖','⑦尾'])
run(['单双必中','家野','双波','六肖','⑦尾'])
run(['家野','双波','⑦尾'])
run(['双波','⑦尾'])
run(['家野','⑦尾'])
run(['单双必中','⑦尾'])
run(PUSH+['九宫禁一肖'])
json.dump({p:{k:[sorted(v[0]),sorted(v[1])] for k,v in dd.items()} for p,dd in REC.items()},open('mat_six.json','w'),ensure_ascii=False)
