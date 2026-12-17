# -*- coding: utf-8 -*-
"""读取 m38 产物，算 全窗口/最差6块/留出364/2026 四项指标"""
import json,sys
def stats(path):
    d=json.load(open(path,encoding='utf-8'))
    H=d['hist']; n=len(H)
    # 每期是否命中：特殊号在池中
    hit=[]
    for i in range(n):
        pool=set(int(v) for v in str(H[i][3]).split())
        hit.append(1 if int(H[i][2]) in pool else 0)
    def rate(a,b): return sum(hit[a:b])*100.0/(b-a) if b>a else 0
    BLO=[(300+round(k*(n-300)/6), 300+round((k+1)*(n-300)/6)) for k in range(6)]
    bl=[rate(x,y) for x,y in BLO]
    return dict(n=n, full=rate(0,n), steady=rate(300,n), worst=min(bl), hold=rate(n-364,n), y26=None)
def fmt(tag,s):
    print('%-34s 全 %6.2f 稳(300+) %6.2f 最差 %6.2f 留出 %6.2f'%(tag,s['full'],s['steady'],s['worst'],s['hold']))
if __name__=='__main__':
    for p in sys.argv[1:]:
        fmt(p.split('/')[-1], stats(p))
