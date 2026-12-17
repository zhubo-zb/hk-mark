# -*- coding: utf-8 -*-
import subprocess,json,time
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"
def pull(gid):
    recs=[]
    for p in range(1,6):
        u=f"https://49tcc.com/api/v1/client/sites/ST888085/games/{gid}/draw-records?page={p}&page_size=100&order=asc"
        t=subprocess.run(['curl','-sL','--noproxy','*','-m','30','-A',UA,u],capture_output=True,text=True).stdout
        d=json.loads(t)['data']
        recs+=d['list']
        if p>=d['total_pages']: break
        time.sleep(1)
    return recs
out={}
for gid,nm in [("d7mqg11jouo1mg24g6f0","hk"),("d7mqft1jouo1mg24g6e0","tw"),("d7oi9bpjouo5pn7k97b0","mo2026")]:
    r=pull(gid); out[nm]=[dict(issue=x['issue_no'],d=x['open_time'][:10],codes=x['open_code']) for x in r]
    print(nm,len(r),out[nm][0],out[nm][-1])
json.dump(out,open('other_markets.json','w'),ensure_ascii=False)
