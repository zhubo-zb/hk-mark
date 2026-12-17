import json,numpy as np
def load(m):
    d=json.load(open(m))['draws']
    return np.array([int(r['special']) for r in d]),np.array([int(r['issue'][-3:]) for r in d])
out={}
for tag,m in (('mo','mo_hist.json'),('hk','hk_hist.json')):
    NUM,SEQ=load(m)
    big=np.zeros((10,49),int)
    for s,n in zip(SEQ%10,NUM-1): big[s,n]+=1
    diff=np.bincount((NUM-SEQ)%49,minlength=49)
    out[tag]=dict(big=big.tolist(),diff=diff.tolist(),N=int(len(NUM)),
                  empty=int((big==0).sum()),maxc=int(big.max()),
                  tailmatch=float(np.mean(NUM%10==SEQ%10)))
    print(tag,'空格',out[tag]['empty'],'/490  最大单格',out[tag]['maxc'],' 尾一致',100*out[tag]['tailmatch'])
json.dump(out,open('coup_big.json','w'),ensure_ascii=False)
