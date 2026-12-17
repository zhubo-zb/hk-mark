import json
from collections import defaultdict
exec(open('gen224.py').read().split("def calc(v)")[0])
recs.reverse()

FORCE = {1, 2, 3}


def seg_idx(c):
    for i, (a, b) in enumerate(SEG):
        if a <= c <= b:
            return i


def b13(r, force=FORCE):
    bs, sel, _ = pick_f(r['pos'], r['hs'] // 10, r['hs'] % 10, force)
    return trim(r['pos'], codes(sel))


def out_k(r, keep=11, force=FORCE):
    pool = sorted(b13(r, force))
    srt = sorted(pool, key=lambda c: -CR[r['pos']][c])
    out = sorted([c for c in range(1, 50) if c not in pool], key=lambda c: -CR[r['pos']][c])
    return sorted(srt[:keep] + out[:13 - keep])


def out_segcap(r, cap, force=FORCE):
    pool = sorted(b13(r, force))
    srt = sorted(pool, key=lambda c: -CR[r['pos']][c])
    cd = []
    cnt = defaultdict(int)
    for c in srt:
        si = seg_idx(c)
        if cnt[si] >= cap:
            continue
        cd.append(c)
        cnt[si] += 1
        if len(cd) >= 11:
            break
    for c in srt:
        if len(cd) >= 11:
            break
        if c not in cd:
            cd.append(c)
    out = sorted([c for c in range(1, 50) if c not in pool], key=lambda c: -CR[r['pos']][c])
    return sorted(sorted(cd) + out[:2])


if __name__ == '__main__':
    for d in ('2026-12-03', '2026-12-08', '2026-12-12', '2026-12-14'):
        r = [x for x in recs if x['d'] == d][0]
        nick = ' '.join(f'{c:02d}' for c in out_k(r, 11))
        sc = ' '.join(f'{c:02d}' for c in out_segcap(r, 2))
        print(f"{d} pos{r['pos']} 实开{r['a']:02d}")
        print(f'   现在   : {nick}')
        print(f'   每段≤2 : {sc}')
