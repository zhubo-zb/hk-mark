import json
R=json.load(open('mat_six.json'));AO=json.load(open('ao_draws.json'))
PER={str(x['period']):x['sp'] for x in AO if x['date'].startswith('2026')}
PUSH=['单双必中','家野','双波','六肖','天地肖','⑦尾']
KILL=['杀半单双','九宫禁一肖']
def comb(names,use_kill=True):
    t=h=sz=0;net=0;cur=mx=0;seq=[]
    for p in sorted(R):
        dd=R[p]
        if p not in PER: continue
        if not all(n in dd for n in names): continue
        pu=set(range(1,50));ki=set()
        for n in names:
            a,b=dd[n]
            if n in KILL: ki|=set(b)
            else: pu&=set(a)
        if use_kill: pu-=ki
        n=len(pu)
        if n==0: continue
        sp=PER[p];hit=sp in pu
        sz+=n;net+=(47-n) if hit else -n;t+=1;h+=hit
        seq.append((p,n,sp,hit))
        if hit: cur=0
        else: cur+=1;mx=max(mx,cur)
    return t,h,sz,net,mx,seq
print("=== 分段稳定性（家野+双波+⑦尾）===")
for a,b in [(335,339),(340,344),(345,348),(335,348)]:
    t=h=sz=0;net=0
    for p in sorted(R):
        if not (str(a)<=p<=str(b)) or p not in PER: continue
        dd=R[p]
        if not all(n in dd for n in ['家野','双波','⑦尾']): continue
        pu=set(range(1,50))
        ki=set()
        for n in ['家野','双波','⑦尾']: pu&=set(dd[n][0])
        if '九宫禁一肖' in dd: ki|=set(dd['九宫禁一肖'][1])
        pu-=ki
        n=len(pu);sp=PER[p];hit=sp in pu
        sz+=n;net+=(47-n) if hit else -n;t+=1;h+=hit
    if t: print(f"  {a}-{b}: {t}期 均{sz/t:.1f}码 命中{100*h/t:.1f}% 保本{100*(sz/t)/47:.1f}% 每期{net/t:+.2f} 净{net:+d}")
print("\n=== 逐期明细（家野+双波+⑦尾+九宫）===")
t,h,sz,net,mx,seq=comb(['家野','双波','⑦尾','九宫禁一肖'])
for p,n,sp,hit in seq:
    print(f"  {p}期 均{n:>2}码 开{sp:02d} {'中' if hit else '漏'}")
print(f"合计 {t}期 命中{100*h/t:.1f}% 每期{net/t:+.2f} 净{net:+d}")
print("\n=== 其他组合 ===")
for names in [['家野','双波','⑦尾'],['双波','⑦尾'],['家野','双波','⑦尾','天地肖'],
              ['家野','双波','⑦尾','单双必中'],['家野','双波','⑦尾','六肖','天地肖','单双必中']]:
    t,h,sz,net,mx,_=comb(names)
    if t: print(f"  {'+'.join(names):<38}{t:>3}期 均{sz/t:>5.1f}码 命中{100*h/t:>5.1f}% 保本{100*(sz/t)/47:>5.1f}% 每期{net/t:>+6.2f} 净{net:>+5d} 连错{mx}")
