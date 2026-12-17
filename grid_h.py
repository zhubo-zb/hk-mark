exec(open('grid_new.py').read().split("rep('基线")[0])
for H in (-0.2,-0.3,-0.5):
    rep('H(dh<=1)=%.1f'%H,{'B':0.5,'C':0.8,'H':H})
for H in (-0.3,-0.6):
    rep('dh<=2 H=%.1f'%H,{'B':0.5,'C':0.8,'H':H})
rep('dh==0 -0.6',{'B':0.5,'C':0.8,'H':-0.6,'KK':1})
