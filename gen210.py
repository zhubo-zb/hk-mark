import json,re
R=json.load(open('mat_six.json'));AO=json.load(open('ao_draws.json'))
PER={str(x['period']):x['sp'] for x in AO if x['date'].startswith('2026')}
raw=open('mat_tail2.txt').read()
K={}
for m in re.finditer(r'第(\d{3})期\s*(\d)\s+(\d)',raw):
    K[m.group(1)]={int(m.group(2)),int(m.group(3))}
print("绝杀2尾 期数",len(K),"335-349:",[(p,K.get(p)) for p in ['335','340','345','348','349']])
NAMES=['家野','双波','⑦尾','九宫禁一肖']
def build(p,use_kill2=True,use_jg=True):
    dd=R[p]
    pu=set(range(1,50))
    for n in ['家野','双波','⑦尾']: pu&=set(dd[n][0])
    if use_jg and '九宫禁一肖' in dd: pu-=set(dd['九宫禁一肖'][1])
    if use_kill2 and p in K: pu={n for n in pu if n%10 not in K[p]}
    return pu
print(f"\n{'组合':<44}{'期数':>4}{'均码':>6}{'命中%':>7}{'保本%':>7}{'每期':>7}{'净':>6}{'连错':>5}")
for label,uk2,ujg in [('3栏目(家野+双波+⑦尾)',False,False),('3栏目+九宫',False,True),
                      ('3栏目+绝杀2尾',True,False),('3栏目+九宫+绝杀2尾',True,True)]:
    t=h=sz=net=0;cur=mx=0
    for p in sorted(R):
        if p not in PER: continue
        pu=build(p,uk2,ujg); n=len(pu)
        if n==0: continue
        sp=PER[p];hit=sp in pu
        sz+=n;net+=(47-n) if hit else -n;t+=1;h+=hit
        if hit: cur=0
        else: cur+=1;mx=max(mx,cur)
    print(f"{label:<44}{t:>4}{sz/t:>6.1f}{100*h/t:>7.2f}{100*(sz/t)/47:>7.2f}{net/t:>+7.2f}{net:>+6d}{mx:>5}")
# 349
p='349'
pu3=build(p,False,False); pu4=build(p,True,True)
print(f"\n349期 3栏目({len(pu3)}码):",[f"{x:02d}" for x in sorted(pu3)])
print(f"349期 +九宫+绝杀2尾({len(pu4)}码):",[f"{x:02d}" for x in sorted(pu4)])
print("\n349 各栏目:家禽+猴虎/绿波+红波/尾0,3,4,5,6,8,9/杀马/绝杀2尾杀3,9")
print("被剔掉的:",[f"{x:02d}" for x in sorted(pu3-pu4)])
