import json, math
ao = json.load(open('ao_draws.json'))
N = len(ao)
w = lambda v: v if 1 <= v <= 49 else None
dsum = lambda v: v//10 + v % 10
REL = {
 '同位±0': lambda x: {x},
 '邻码±1': lambda x: {w(x-1), w(x+1)} - {None},
 '邻码±2': lambda x: {w(x-2), w(x+2)} - {None},
 '对码50-x': lambda x: {w(50-x)} - {None},
 '同尾': lambda x: {y for y in range(1, 50) if y % 10 == x % 10},
 '同合数': lambda x: {y for y in range(1, 50) if dsum(y) % 10 == dsum(x) % 10},
 '同段': lambda x: {y for y in range(1, 50) if min(y//10, 4) == min(x//10, 4)},
 '镜像49-n': lambda x: {w(49-x)} - {None},
}
PTS = [('特码', 'sp'), ('平1', 0), ('平2', 1), ('平3', 2), ('平4', 3), ('平5', 4), ('平6', 5)]
hdr = f"{'':10s}" + ''.join(f"{k:>13s}" for k in REL)
print(hdr)
best = []
for pname, key in PTS:
    line = f"{pname:10s}"
    for rn, f in REL.items():
        hit = tot = 0
        base = 0.0
        for i in range(1, N):
            x = ao[i-1]['sp'] if key == 'sp' else ao[i-1]['nums'][key]
            cs = f(x)
            if not cs:
                continue
            tot += 1
            base += len(cs)/49
            if ao[i]['sp'] in cs:
                hit += 1
        p = hit/tot; base = base/tot
        z = (p-base)/math.sqrt(base*(1-base)/tot)
        mark = '*' if abs(z) > 2.5 else ''
        line += f"{100*p:5.1f}/{100*base:4.1f}/{z:+.1f}{mark:<1s}".rjust(13)
        if abs(z) > 2.0:
            best.append((abs(z), pname, rn, 100*p, 100*base, z, tot))
    print(line)
print()
print('== |z|>2.0 的格子（共 56 格比较）==')
for z_, pn, rn, p, b, z, t in sorted(best, reverse=True):
    print(f"  {pn:6s} {rn:10s} 实测 {p:5.2f}%  理论 {b:5.2f}%  z={z:+.2f}  n={t}")
print()
print('多重比较提示：56 个格子里，|z|>2.0 按随机也会出现约 2.5 个；|z|>2.5 约 0.7 个。')
