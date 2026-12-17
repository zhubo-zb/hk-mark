# -*- coding: utf-8 -*-
"""骨架级改造：滚动自适应参数选择（regime switching）
思路：静态参数只能适配全期平均，改成每期用「过去 K 期表现最好的参数组」出池。
无前视：第 i 期只用 [i-K, i) 的命中记录。
"""
import json, os, subprocess

PY_ = '/opt/python3.12/bin/python3'
ROOT = '/home/user/Doubao/chats/38439444654576130'
BASE = dict(W1=0.35, W2=0.25, W3=0.40, RCAP=24, RX=6, NE1=5)
CFGS = [
    ('base', BASE),
    ('rcap20rx8', dict(BASE, RCAP=20, RX=8)),
    ('rcap26rx5', dict(BASE, RCAP=26, RX=5)),
    ('rcap30rx4', dict(BASE, RCAP=30, RX=4)),
    ('wA', dict(BASE, W1=0.45, W2=0.25, W3=0.30)),
    ('wB', dict(BASE, W1=0.25, W2=0.30, W3=0.45)),
    ('wC', dict(BASE, W1=0.40, W2=0.20, W3=0.40)),
    ('ne4', dict(BASE, NE1=4)),
    ('ne6', dict(BASE, NE1=6)),
    ('rcap18rx10', dict(BASE, RCAP=18, RX=10)),
    ('rcap34rx2', dict(BASE, RCAP=34, RX=2)),
    ('wD', dict(BASE, W1=0.50, W2=0.20, W3=0.30)),
]

def run_once(tag, cfg):
    env = dict(os.environ)
    env.update({'OUT': '/tmp/ad_%s.json' % tag, 'STATE_OUT': '/tmp/ad_%s_s.json' % tag,
                'ROLL_OUT': '/tmp/ad_%s_r.json' % tag})
    env.update({k: str(v) for k, v in cfg.items()})
    p = subprocess.run([PY_, 'gen38m.py'], env=env, capture_output=True, text=True, cwd=ROOT)
    if p.returncode:
        print(tag, 'FAIL', p.stderr[-300:])
        return None, None
    d = json.load(open('/tmp/ad_%s.json' % tag, encoding='utf-8'))
    H = d['hist']
    hit = [1 if int(h[2]) in set(int(v) for v in str(h[3]).split()) else 0 for h in H]
    sel = [set(int(v) for v in str(h[3]).split()) for h in H]
    sp = [int(h[2]) for h in H]
    return hit, sel, sp, d['meta']['rate']

res = {}
for tag, cfg in CFGS:
    out = run_once(tag, cfg)
    if out[0] is None:
        continue
    res[tag] = out
    print('%-10s 全期 %6.2f' % (tag, out[3]))

tags = list(res)
n = min(len(res[t][0]) for t in tags)
H = {t: res[t][0][:n] for t in tags}
S = {t: res[t][1][:n] for t in tags}
SP = res['base'][2][:n]

def rate(sel):
    return round(sum(1 for i in range(n) if SP[i] in sel[i]) * 100.0 / n, 2)

print('\n静态基线', rate(S['base']))
best_any = {}
for i in range(n):
    for t in tags:
        if SP[i] in S[t][i]:
            best_any[i] = 1
            break
    if i not in best_any:
        best_any[i] = 0
print('事后逐期取最优组（上限参考）', round(sum(best_any.values()) * 100.0 / n, 2))

for K in (50, 100, 200, 400):
    pick_sel = []
    for i in range(n):
        if i < K:
            best = 'base'
        else:
            best = max(tags, key=lambda t: (sum(H[t][i - K:i]), -tags.index(t)))
        pick_sel.append(S[best][i])
    print('在线自适应 K=%d' % K, rate(pick_sel))

# 参数组逐段表现（看是否存在互补）
segs = [(300, 700), (700, 1100), (1100, 1500), (1500, n)]
for a, b in segs:
    row = {t: round(sum(H[t][a:b]) * 100.0 / (b - a), 2) for t in tags}
    print('段 %d-%d 最优 %s' % (a, b, max(row, key=row.get)), sorted(row.items(), key=lambda x: -x[1])[:3])
