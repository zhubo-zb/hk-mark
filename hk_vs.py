# -*- coding: utf-8 -*-
# 覆盖率理论 vs 实测
ao=dict(n=2448,g=1224,avg=6.29,one=54.00,two=80.39,k3avg=6.98,k3=90.93)
hk=dict(n=6091,g=3045,avg=6.52,one=54.95,two=79.24,k3avg=7.19,k3=90.05)
def th_two(v): 
    p=v/12.0; return (1-(1-p)**2)*100
def th_k3(v):
    p=v/12.0; return (p+(1-p)*(v+3)/12)*100
for nm,d in [("澳彩",ao),("港彩",hk)]:
    print(f"{nm} 底组 {d['avg']}肖 实测{d['two']}% 理论{th_two(d['avg']):.2f}% 差{d['two']-th_two(d['avg']):+.2f}")
    print(f"{nm} k=3 {d['k3avg']}肖 实测{d['k3']}% 理论{th_k3(d['k3avg']):.2f}% 差{d['k3']-th_k3(d['k3avg']):+.2f}")
# 合并
N=ao['n']+hk['n']; G=ao['g']+hk['g']
print(f"\n合并 {N} 期 {G} 组")
