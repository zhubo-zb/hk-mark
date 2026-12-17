import json, itertools
ao=json.load(open('ao_draws.json'))
N=len(ao)
def r49(x):
    if x<=0: x=-x
    return (x-1)%49+1
def tail(x): return x%10

# 基础因子（全部取上期 i-1 的 6 平码 + 特码），预测第 i 期
def factors(i):
    p=ao[i-1]; q=ao[i-2]
    nums=p['nums']; sp=p['sp']
    return dict(
        t1=sp, t2=q['sp'],
        mn=min(nums), mx=max(nums),
        n1=nums[0], n6=nums[5],
        sum6=sum(nums), smin_sum=min(nums)+sp, smax_sum=max(nums)+sp,
    )

def prods(i):
    f=factors(i)
    d={}
    d['特×特(t1*t1)']=f['t1']*f['t1']
    d['末特×前特(t1*t2)']=f['t1']*f['t2']
    d['最大平×特(mx*t1)']=f['mx']*f['t1']
    d['最小平×特(mn*t1)']=f['mn']*f['t1']
    d['最大码×特(mx*t1)']=f['mx']*f['t1']
    d['最小平(mn)']=f['mn']
    d['最大平(mx)']=f['mx']
    d['最小平×最大平']=f['mn']*f['mx']
    d['特×最小平×最大平']=f['t1']*f['mn']*f['mx']
    return d

rows=[]
for i in range(2,N):
    d=prods(i)
    rows.append((i,d,ao[i]['sp']))

print("期数",len(rows))
print("\n=== 单码命中率（各乘积按 模49 归约）===")
print(f"{'因子':<22}{'命中':>6}{'率%':>8}{'相对基线':>10}")
for k in rows[0][1]:
    h=sum(1 for i,d,sp in rows if r49(d[k])==sp)
    tot=len(rows)
    print(f"{k:<22}{h:>6}{100*h/tot:>8.2f}{100*h/tot-2.04:>+10.2f}")

print("\n=== 单码命中率（各乘积取尾数，尾对应全部码）===")
for k in rows[0][1]:
    # 取尾：命中若 sp%10 == x%10
    h=sum(1 for i,d,sp in rows if tail(d[k])==tail(sp))
    tot=len(rows)
    print(f"{k:<22}{h:>6}{100*h/tot:>8.2f}")
