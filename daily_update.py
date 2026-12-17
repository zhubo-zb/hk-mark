import json,subprocess
old=json.load(open('ao_draws.json'))
have={(r['date'],r['period']) for r in old}
raw=subprocess.run(['curl','-k','-s','-m','25','-H','User-Agent: Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120.0 Mobile Safari/537.36',
 'https://cdnravac.99900cc.app:5222/api/record/list?lotteryType=2&pageSize=100&pageNum=1'],capture_output=True,text=True).stdout
rows=json.loads(raw).get('rows') or []
new=[]
for r in rows:
    d=r['lotteryDate'];p=int(r['period'])
    if (d,p) in have: continue
    nums=[int(r['n%d'%i]) for i in range(1,7)]
    new.append(dict(period=p,date=d,nums=nums,sp=int(r['ns'])))
new.sort(key=lambda x:(x['date'],x['period']))
if new:
    old.extend(new)
    json.dump(old,open('ao_draws.json','w'),ensure_ascii=False)
print('新增',len(new),'条:',[(x['date'],x['period'],x['sp']) for x in new])
print('总条数',len(old))
# 更新港彩
hk=json.load(open('hk_draws.json'))
hh={(r['date'],r['period']) for r in hk}
raw2=subprocess.run(['curl','-k','-s','-m','25','-H','User-Agent: Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120.0 Mobile Safari/537.36',
 'https://cdnravac.99900cc.app:5222/api/record/list?lotteryType=1&pageSize=100&pageNum=1'],capture_output=True,text=True).stdout
rows2=json.loads(raw2).get('rows') or []
nk=[]
for r in rows2:
    d=r['lotteryDate'];p=int(r['period'])
    if (d,p) in hh: continue
    nk.append(dict(period=p,date=d,sp=int(r['ns']),nums=[int(r['n%d'%i]) for i in range(1,7)]))
nk.sort(key=lambda x:(x['date'],x['period']))
if nk:
    hk.extend(nk);json.dump(hk,open('hk_draws.json','w'),ensure_ascii=False)
print('港彩新增',len(nk),'条:',[(x['date'],x['period'],x['sp']) for x in nk])
