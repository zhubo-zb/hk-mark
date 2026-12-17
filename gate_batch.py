import json,numpy as np,gate
out={}
for m in ('mo','hk'):
    Z=gate.load(m); rows=[]
    for r in ['cold:5','cold:10','cold:20','cold:50','cold:100','hot:20','hot:50']:
        obs,rs=gate.rate(Z,[r],rep=400)
        rows.append(dict(rule=r,rate=float(obs),mean=float(rs.mean()),p95=float(np.percentile(rs,95)),p=float((rs>=obs).mean())))
    out[m]=rows
json.dump(out,open('gate.json','w'),ensure_ascii=False)
for m,rows in out.items():
    print('==',m)
    for x in rows: print('  %-9s %6.2f%%  置换%6.2f%%  95%%%6.2f%%  p=%.3f  %s'%(x['rule'],100*x['rate'],100*x['mean'],100*x['p95'],x['p'],'过' if x['p']<0.05 else '不过'))
