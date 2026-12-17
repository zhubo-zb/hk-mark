exec(open('grid24c.py').read().split('rows_out=[]')[0])
def seg_acc(B,C):
    return [round(100*acc(s,1,B,C)/len(s),2) for s in third]+[round(100*acc(range(N),1,B,C)/N,2)]
print('基线 .6/.25 ->',seg_acc(0.6,0.25))
print('候选 .6/.8  ->',seg_acc(0.6,0.8))
for C in (1.2,1.6,2.0,2.6):
    print('C=%.1f'%C, seg_acc(0.6,C))
for B in (0.2,0.8,1.0):
    print('B=%.1f C=0.8'%B, seg_acc(B,0.8))
