import json, re
from collections import Counter

ao = json.load(open('ao_draws.json'))
sp = [x['sp'] for x in ao]
N = len(ao)
raw = open('mat_tail2.txt').read()
K = {m.group(1): {int(m.group(2)), int(m.group(3))} for m in re.finditer(r'第(\d{3})期\s*(\d)\s+(\d)', raw)}


def pool38(i, k=38):
    c = Counter(sp[:i])
    return set(sorted(range(1, 50), key=lambda n: (-c.get(n, 0), n))[:k])


def base30(i):
    p = pool38(i)
    kk = K.get(str(ao[i]['period']), {3, 9})
    return {n for n in p if n % 10 not in kk}


def pick_q(i, q, reverse=False):
    pool = base30(i)
    c = Counter(sp[:i])
    out = set()
    for h in range(5):
        cand = [n for n in pool if n // 10 == h]
        cand.sort(key=lambda n: ((c.get(n, 0) if not reverse else -c.get(n, 0)), n))
        out |= set(cand[:q[h]])
    if len(out) < sum(q):
        rest = sorted(pool - out, key=lambda n: (-c.get(n, 0), n))
        out |= set(rest[:sum(q) - len(out)])
    return out


def run(fn, idxs):
    t = h = net = 0
    cur = mx = 0
    sz = 0
    for i in idxs:
        p = fn(i)
        if not p:
            continue
        n = len(p)
        hit = sp[i] in p
        sz += n
        net += (47 - n) if hit else -n
        t += 1
        h += hit
        cur = 0 if hit else cur + 1
        mx = max(mx, cur)
    return dict(t=t, sz=sz / t, h=100 * h / t, bk=100 * (sz / t) / 47, per=net / t, net=net, mx=mx)


IDX = list(range(800, 2400))
IDX26 = [i for i in range(N) if ao[i]['date'].startswith('2026')]
QS = [(3, 3, 2, 2, 3), (3, 2, 3, 2, 3), (2, 3, 3, 2, 3), (3, 3, 3, 2, 2), (2, 2, 3, 3, 3),
      (3, 2, 2, 3, 3), (2, 3, 2, 3, 3), (2, 3, 3, 3, 2), (3, 3, 2, 3, 2), (2, 2, 2, 3, 4)]
print('=== 头配额重排（30码池内挑13，不改码数）===')
best = []
for q in QS:
    r = run(lambda i: pick_q(i, q), IDX)
    r26 = run(lambda i: pick_q(i, q), IDX26)
    print('配额%s  1600期: 均%.2f码 命中%.2f%% 保本%.2f%% 每期%+.2f 净%+d 连错%d | 2026: %.2f%% %+.2f 连错%d' % (
        ''.join(map(str, q)), r['sz'], r['h'], r['bk'], r['per'], int(r['net']), r['mx'], r26['h'], r26['per'], r26['mx']))
    best.append((r['per'], q, r))
print()
print('=== 反向：取各头最冷码 ===')
for q in [(3, 3, 2, 2, 3), (3, 2, 3, 2, 3)]:
    r = run(lambda i: pick_q(i, q, reverse=True), IDX)
    print('冷码配额%s 命中%.2f%% 每期%+.2f 连错%d' % (''.join(map(str, q)), r['h'], r['per'], r['mx']))

print()
print('=== 现有13码基线（同1600期）===')
rec = json.load(open('stat13.json'))['rec']
h = sum(r['hit'] for r in rec)
net = sum((47 - len(r['cd'])) if r['hit'] else -len(r['cd']) for r in rec)
print('命中%.2f%% 每期%+.2f 净%+d' % (100 * h / 1600, net / 1600, net))

print()
print('=== 13码的头配比现状 ===')
cnt = Counter()
for r in rec:
    for c in r['cd']:
        cnt[c // 10] += 1
tot = sum(cnt.values())
for hh in range(5):
    print('头%d 均码 %.2f (%.1f%%)' % (hh, cnt[hh] / 1600, 100 * cnt[hh] / tot))
print()
print('=== 各头开出时的错率（B口径：该头有码但没中）===')
for hh in range(5):
    s = [r for r in rec if r['a'] // 10 == hh]
    has = [r for r in s if any(c // 10 == hh for c in r['cd'])]
    miss = [r for r in has if not r['hit']]
    print('头%d 开出%d期 该头有码%d期 其中错%d → 错率%.2f%% 该头均码%.2f 占比%.2f%%' % (
        hh, len(s), len(has), len(miss), 100 * len(miss) / max(1, len(has)),
        sum(len([c for c in r['cd'] if c // 10 == hh]) for r in s) / len(s), 100 * len(s) / 1600))
