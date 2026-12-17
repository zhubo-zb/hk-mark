import json,re
d=json.load(open('mat_99900.json'))
AO=json.load(open('ao_draws.json'))
PER={x['period']:x for x in AO}
ZX={  # 2026马年
 '马':[1,13,25,37,49],'蛇':[2,14,26,38],'龙':[3,15,27,39],'兔':[4,16,28,40],
 '虎':[5,17,29,41],'牛':[6,18,30,42],'鼠':[7,19,31,43],'猪':[8,20,32,44],
 '狗':[9,21,33,45],'鸡':[10,22,34,46],'猴':[11,23,35,47],'羊':[12,24,36,48]}
def zx(d): return set(d)
ODD=['鼠','虎','龙','马','猴','狗']   # 单生肖
EVEN=['牛','兔','蛇','羊','鸡','猪']
JQ=['羊','马','牛','猪','狗','鸡']     # 家禽
YS=['猴','蛇','龙','兔','虎','鼠']     # 野兽
TIAN=['兔','马','猴','猪','牛','龙']
DI=['蛇','羊','鸡','狗','鼠','虎']
BO={'红':{1,2,7,8,12,13,18,19,23,24,29,30,34,35,40,45,46},
    '蓝':{3,4,9,10,14,15,20,25,26,31,36,37,41,42,47,48},
    '绿':{5,6,11,16,17,21,22,27,28,32,33,38,39,43,44,49}}
def S(names): 
    r=set()
    for n in names: r|=set(ZX[n])
    return r
def parse_line(kind,txt):
    """返回 (押集合, 杀集合, 是否押型)"""
    if kind=='shuangdan':
        m=re.search(r'【(单数|双数)\+([^】]+)】',txt)
        if not m: return None
        base=ODD if m.group(1)=='单数' else EVEN
        extra=[c for c in m.group(2) if c in ZX]
        return S(base)|S(extra), set()
    if kind=='jiaye':
        m=re.search(r'【(家禽|野兽)\+([^】]+)】',txt)
        if not m: return None
        base=JQ if m.group(1)=='家禽' else YS
        extra=[c for c in m.group(2) if c in ZX]
        return S(base)|S(extra), set()
    if kind=='shuangbo':
        m=re.search(r'【([^】]+)】',txt)
        if not m: return None
        bo=re.findall(r'(红|蓝|绿)波',m.group(1))
        return set().union(*[BO[b] for b in bo]) if bo else None, set()
    if kind=='liuxiao':
        m=re.search(r'主\s*([\u4e00-\u9fa5]{6})\s*防\s*([\u4e00-\u9fa5]{3})',txt)
        if not m: return None
        return S(list(m.group(1)))|S(list(m.group(2))), set()
    if kind=='tiandi':
        m=re.search(r'【(天肖|地肖)\+([^】]+)】',txt)
        if not m: return None
        base=TIAN if m.group(1)=='天肖' else DI
        extra=[c for c in m.group(2) if c in ZX]
        return S(base)|S(extra), set()
    if kind=='jiugong':
        m=re.search(r'【([\u4e00-\u9fa5])】',txt)
        if not m or m.group(1) not in ZX: return None
        return set(), S([m.group(1)])
    if kind=='qiwei':
        m=re.search(r'【([0-9.]+)】',txt)
        if not m: return None
        ws=[int(x) for x in m.group(1).split('.') if x]
        return {n for n in range(1,50) if n%10 in ws}, set()
    if kind=='banshuang':
        m=re.search(r'【(大|小)(单|双)】',txt)
        if not m: return None
        da=m.group(1)=='大'; dan=m.group(2)=='单'
        k={n for n in range(1,50) if (n>=25)==da and (n%2==1)==dan}
        return set(), k   # 杀
    return None
MAP={'37259261':('shuangdan','单双'),'37259262':('jiaye','家野'),'37259263':('shuangbo','双波'),
     '37259264':('banshuang','绝杀半单双'),'37259378':('liuxiao','六肖'),'37259268':('tiandi','天地肖'),
     '37259269':('jiugong','九宫'),'37259270':('qiwei','⑦尾')}
REC={}
for aid,(kind,name) in MAP.items():
    c=d[aid].get('c') or ''
    if not c: continue
    items=re.split(r'\|',c.replace('\n','|'))
    cur=None; buf=[]
    lines=[l.strip() for l in c.split('\n') if l.strip()]
    for l in lines:
        m=re.match(r'(\d{3})期',l)
        if m: cur=m.group(1); buf=[l]
        elif cur: buf.append(l)
        if cur and len(buf)>=1 and ('准' in l or '错' in l or '家禽：' in l or '天肖:' in l):
            pass
    # 简化：逐行匹配
    for l in lines:
        m=re.match(r'(\d{3})期',l)
        if not m: continue
        p=m.group(1)
        res='准' if l.rstrip().endswith('准') else ('错' if '错' in l else '?')
        rec=parse_line(kind,l)
        REC.setdefault(p,{})[name]=(rec,res,l)
print("已解析期数:",len(REC))
ok=bad=0
for name,(kind,_) in [(v[1],v) for v in MAP.values()]:
    pass
for p,dd in sorted(REC.items()):
    if p not in PER: continue
    t=PER[p]['sp']
    for name,(rec,res,l) in dd.items():
        if not rec or res=='?': continue
        pus,kil=rec
        hit = (t in pus) and (t not in kil)
        exp = (res=='准')
        if hit==exp: ok+=1
        else:
            bad+=1
            print(f"  不符 {p} {name} 开{t} 标{res} 预测{'中' if hit else '不中'} :: {l[:70]}")
print(f"\n规则还原自洽: {ok} 对 / {bad} 不符")
json.dump({p:{k:[sorted(v[0][0]) if v[0] else [],sorted(v[0][1]) if v[0] else [],v[1],v[2]] for k,v in dd.items()} for p,dd in REC.items()},
          open('mat_rules.json','w'),ensure_ascii=False)
