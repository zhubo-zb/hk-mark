import json
d=json.load(open('code_stat.json'))
NM=['01-05','06-09','10-14','15-19','20-24','25-29','30-34','35-39','40-44','45-49']
base=d['base']
cs=[c for c in d['codes'] if c['n0']>=80]
cold=sorted(cs,key=lambda c:c['r0'])[:7]
hot=sorted(cs,key=lambda c:-c['r0'])[:7]
def line(c):
    r1='%.2f%%'%c['r1'] if c['r1'] else '   -  '
    dev='%+.2f'%(c['r']-base) if c['r'] else '  0.00'
    print(f"码{c['c']:>2} 段{NM[c['seg']]:>6} 训练{c['n0']:>4}次/{c['m0']:>3}中 {c['r0']:>5.2f}%  验证{c['n1']:>4}次/{c['m1']:>3}中 {r1}  合计偏差{dev}")
print('【最冷 7 码】')
for c in cold: line(c)
print('【最热 7 码】')
for c in hot: line(c)
print('\n【段级】')
for s in d['seg']:
    print(f"段{NM[s['i']]:>6} 宽{s['w']}码 被选{s['n']:>6}码次 开出{s['open']:>4}次 占比{100*s['open']/d['n']:.2f}% 期望{100*s['w']/49:.2f}%")
