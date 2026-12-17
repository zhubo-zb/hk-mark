import json, math
import numpy as np
from collections import Counter
ao = json.load(open('ao_draws.json'))
S = np.array([d['sp'] for d in ao], dtype=float)
N = len(S)
print(f'样本 {N} 期')
print()
# 1 熵
print('== 1. 香农熵 ==')
cnt = Counter(S.astype(int))
p = np.array([v for v in cnt.values()])/N
H = -(p*np.log2(p)).sum()
print(f'  实测熵 {H:.4f} bit   均匀 = log2(49) = {math.log2(49):.4f} bit   最大可能偏差 ~{(49-1)/(2*N*math.log(2)):.4f}')
print()
# 2 互信息（离散化：精确码 / 5头 / 10尾 / 单双）
print('== 2. 相邻两期的互信息（前一期 -> 本期，非线性依赖）==')
def mi(x, y, labels):
    cxy = Counter(zip(x, y)); cx = Counter(x); cy = Counter(y)
    n = len(x); tot = 0.0
    for (a, b), v in cxy.items():
        tot += v/n * math.log2((v/n)/((cx[a]/n)*(cy[b]/n)))
    # 有限样本偏差基线
    bias = (labels-1)**2/(2*n*math.log(2))
    return tot, bias
keys = [(S.astype(int)[:-1], S.astype(int)[1:], 49, '精确码 49 值'),
        (np.minimum(S[:-1]//10, 4).astype(int), np.minimum(S[1:]//10, 4).astype(int), 5, '头 5 值'),
        ((S[:-1] % 10).astype(int), (S[1:] % 10).astype(int), 10, '尾 10 值'),
        ((S[:-1] % 2).astype(int), (S[1:] % 2).astype(int), 2, '单双 2 值')]
for x, y, k, name in keys:
    m, b = mi(x, y, k)
    print(f'  {name:14s} 互信息 {m:.4f} bit   有限样本偏差基线 {b:.4f}   净 {m-b:+.4f}   随机上限约 {b*2:.4f}')
print()
# 3 自相关 ACF
print('== 3. 自相关（lag 1-30，95% 置信带 ±1.96/sqrt(N)）==')
x = S - S.mean()
den = (x*x).sum()
band = 1.96/math.sqrt(N)
mx = 0
for lag in range(1, 31):
    ac = (x[:-lag]*x[lag:]).sum()/den
    if abs(ac) > abs(mx): mx = ac
    flag = '*' if abs(ac) > band else ' '
print(f'  95% 置信带 ±{band:.4f}；lag1-30 里最大 |ACF| = {mx:+.4f}')
vals = []
for lag in range(1, 31):
    ac = (x[:-lag]*x[lag:]).sum()/den
    vals.append(f'{ac:+.3f}')
print('  ' + ' '.join(vals))
print()
# 4 FFT 功率谱
print('== 4. 傅里叶功率谱（找周期）==')
y = S - S.mean()
f = np.fft.rfft(y)
pw = np.abs(f[1:])**2
pw = pw/pw.sum()
kmax = np.argmax(pw)+1
top = np.argsort(pw)[::-1][:5]
print(f'  最强频率对应周期 {N/(kmax+1) if kmax>0 else 0:.1f} 期，占总功率 {pw[kmax-1]*100:.2f}%')
print('  前 5 个峰：' + '  '.join(f'周期{N/(k+1):.1f}期 占{pw[k]*100:.2f}%' for k in top))
print(f'  白噪声下单个频率平均功率 {100/(len(pw)):.3f}%，最强峰超过 5 倍平均才算显著')
mxratio = pw.max()/(1/len(pw))
print(f'  实测最强峰 / 平均 = {mxratio:.2f} 倍')
print()
# 5 赫斯特指数
print('== 5. 赫斯特指数（R/S 分析，0.5=随机，>0.5=趋势持续，<0.5=均值回复）==')
def hurst(ts):
    lags = range(2, 60)
    tau = [np.std(ts[lag:]-ts[:-lag]) for lag in lags]
    poly = np.polyfit(np.log(list(lags)), np.log(tau), 1)
    return poly[0]
print(f'  特码序列 H = {hurst(S):.4f}')
r = (S[1:] > S[:-1]).astype(float)
print(f'  涨跌符号序列 H = {hurst(r):.4f}')
print()
# 6 AR 模型
print('== 6. 线性自回归 AR(p)：能用过去预测当期数值吗 ==')
for p in (1, 2, 3, 5, 10):
    X = np.column_stack([S[p-i-1:N-i-1] for i in range(p)])
    Yv = S[p:]
    w = np.linalg.lstsq(np.column_stack([X, np.ones(len(X))]), Yv, rcond=None)[0]
    pred = np.column_stack([X, np.ones(len(X))]) @ w
    r2 = 1 - ((Yv-pred)**2).sum()/((Yv-Yv.mean())**2).sum()
    rmse = np.sqrt(((Yv-pred)**2).mean())
    print(f'  AR({p:2d})  R² = {r2:+.5f}   RMSE = {rmse:.2f}（随机基线 RMSE ≈ {S.std():.2f}）')
print()
# 7 转移矩阵最大似然卡方（头）
print('== 7. 一阶马尔可夫链（头 5 状态）==')
H5 = np.minimum(S//10, 4).astype(int)
M = np.zeros((5, 5))
for i in range(N-1): M[H5[i], H5[i+1]] += 1
from scipy.stats import chi2_contingency
chi2v, pv, dof, exp = chi2_contingency(M)
print(f'  卡方 {chi2v:.2f}  自由度 {dof}  p = {pv:.4f}  → {"有依赖" if pv<0.05 else "独立，无依赖"}')
print()
# 8 序列随机性：游程检验（单双）
print('== 8. 游程检验（单双序列的连续性）==')
odd = (S.astype(int) % 2)
n1 = odd.sum(); n0 = N-n1
runs = 1 + (np.diff(odd) != 0).sum()
mu = 2*n1*n0/N + 1
sd = math.sqrt(2*n1*n0*(2*n1*n0-N)/(N*N*(N-1)))
z = (runs-mu)/sd
print(f'  单 {n1} 双 {n0}  游程 {runs}  期望 {mu:.1f}  sd {sd:.2f}  z = {z:+.2f} → {"异常" if abs(z)>1.96 else "正常随机"}')
