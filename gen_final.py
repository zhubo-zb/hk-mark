# -*- coding: utf-8 -*-
import json
d=json.load(open('vote9d.json')); recs=d['recs']
# 停手规则：连错2期 → 下一期停注，停完计数归零
out=[];streak=0;skipnext=False
for r in recs:
    skip=skipnext
    skipnext=False
    item=dict(p=r['p'],d=r['d'],z=r['z'],c=r['codes'],sz=r['sz'],sn=r['sn'],t=r['t'])
    if skip:
        item['skip']=1; item['hit']=None; streak=0
    else:
        item['skip']=0; item['hit']=1 if r['hit'] else 0
        streak = 0 if r['hit'] else streak+1
        if streak>=2: skipnext=True
    out.append(item)
# 指标
def stat(rs,label):
    pl=[x for x in rs if not x['skip']]
    hits=sum(x['hit'] for x in pl); nc=sum(len(x['c']) for x in pl)/len(pl)
    ret=sum((46.0/len(x['c'])-1.0) if x['hit'] else -1.0 for x in pl)
    mx=0;c=0;dist={}
    for x in rs:
        if x['skip']: c=0; continue
        if x['hit']: c=0
        else:
            c+=1; mx=max(mx,c)
    # 连错分布（只统计到每个连胜段的长度）
    seg=[];cur=0
    for x in rs:
        if x['skip']:
            if cur: seg.append(cur)
            cur=0
            continue
        if x['hit']:
            if cur: seg.append(cur)
            cur=0
        else: cur+=1
    if cur: seg.append(cur)
    for s in seg: dist[str(s)]=dist.get(str(s),0)+1
    return dict(label=label,n=len(pl),hits=hits,rate=hits/len(pl),nc=nc,ret=ret/len(pl),
                total=ret,mx=mx,dist=dist,skips=sum(1 for x in rs if x['skip']),be=nc/46)
main=stat(out,'冷50榜 + 连错2停1')
base=dict(json.load(open('stop_best.json'))['others']['冷50榜·一直打']); base['label']='冷50榜 每期都打'; base['be']=base['nc']/46
# 分年
yearly={}
for x in out:
    y=x['d'][:4]
    yv=yearly.setdefault(y,dict(n=0,hits=0,skips=0,ret=0.0,mx=0,c=0,nc=0))
    if x['skip']: yv['skips']+=1; yv['c']=0; continue
    yv['n']+=1; yv['nc']+=len(x['c'])
    if x['hit']: yv['hits']+=1; yv['ret']+=46.0/len(x['c'])-1.0; yv['c']=0
    else: yv['ret']-=1.0; yv['c']+=1; yv['mx']=max(yv['mx'],yv['c'])
for y,v in yearly.items():
    v['rate']=v['hits']/v['n']; v['nc']=v['nc']/v['n']; v['ret']=v['ret']/v['n']; v['ret']=round(v['ret'],4)
# 346→347
last=out[-1]
nxt=d['next9']
json.dump(dict(recs=out,main=main,base=base,yearly=yearly,next9=nxt,
               last=dict(p=last['p'],d=last['d'],sz=last['sz'],hit=last['hit']),
               models=json.load(open('exp_gbm.json')),lr24=json.load(open('exp_lr24.json')),
               code=json.load(open('exp_code.json')),others=json.load(open('stop_best.json'))['others']),
          open('final9.json','w'),ensure_ascii=False)
print('主方案',{k:(round(v,4) if isinstance(v,float) else v) for k,v in main.items() if k!='dist'},main['dist'])
print('基准  ',{k:(round(v,4) if isinstance(v,float) else v) for k,v in base.items() if k!='dist'})
for y,v in sorted(yearly.items()): print(y,v['n'],'%.2f%%'%(100*v['rate']),'最长',v['mx'],'停',v['skips'],'每元%.2f%%'%(100*v['ret']))
print('346',last['p'],last['sz'],'hit' if last['hit'] else 'miss')
