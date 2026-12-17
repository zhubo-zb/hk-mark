#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""逐期生成港彩三法（M8/M10/M12）表 → hk_meth.json

页面「杀肖」四条法（周表/投票/连错防护/连错惩罚）里的 M8/M10/M12 取自港彩最近一期，
往期回放必须知道「那一期当时对应的是哪一期港彩」。本脚本按日期配对：
对每一期澳彩，取开奖日当天或之前最近一期港彩，算出当期的 M8/M10/M12。
同时补一条待开期的条目（末期 + 1 天），保证页面现算与回放同步。

输入：ao_draws.json（period/date/nums/sp）、hk_draws.json（period/date/sp/nums）
输出：hk_meth.json，形如 {"2026-351": ["牛","狗","羊"], ...}
"""
import json
import os
import datetime
from bisect import bisect_right

ROOT = os.path.dirname(os.path.abspath(__file__))
Z26 = ['马', '蛇', '龙', '兔', '虎', '牛', '鼠', '猪', '狗', '鸡', '猴', '羊']


def animal_of(n):
    n = ((n - 1) % 49 + 49) % 49 + 1
    return Z26[(n - 1) % 12]


def to_animal(r, zero_to=None):
    r = ((r % 49) + 49) % 49
    if r == 0:
        return zero_to or Z26[0]
    return animal_of(r)


def hk_meth(sp, pm):
    """港彩三法：M8=最大×最小个位积、M10=|特-最大| 的两位数积、M12=平码第4小 的两位数积"""
    mx, mn = max(pm), min(pm)
    d = abs(sp - mx)
    m10 = to_animal((d // 10) * (d % 10))
    x = sorted(pm)[3]
    m12 = to_animal((x // 10) * (x % 10), '兔')
    r8 = (mx % 10) * (mn % 10)
    m8 = to_animal(r8) if r8 != 0 else '兔'
    return [m8, m10, m12]


def main():
    os.chdir(ROOT)
    ao = json.load(open('ao_draws.json', encoding='utf-8'))
    hk = json.load(open('hk_draws.json', encoding='utf-8'))
    hk = sorted([r for r in hk if r.get('sp') and r.get('nums') and len(r['nums']) == 6],
                key=lambda r: (r['date'], r.get('period') or 0))
    dates = [r['date'] for r in hk]
    vals = [hk_meth(int(r['sp']), [int(x) for x in r['nums']]) for r in hk]

    def meth(date_str):
        k = bisect_right(dates, date_str) - 1
        return vals[k] if k >= 0 else None

    out = {}
    for r in sorted(ao, key=lambda r: r['date']):
        m = meth(r['date'])
        if m:
            out['%s-%s' % (r['date'][:4], r['period'])] = m

    last = max(ao, key=lambda r: r['date'])
    nd = (datetime.date.fromisoformat(last['date']) + datetime.timedelta(days=1)).isoformat()
    pend = meth(nd)
    if pend:
        out['%s-%d' % (nd[:4], int(last['period']) + 1)] = pend

    json.dump(out, open('hk_meth.json', 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    print('HK_METH %d 期 · 待开 %s-%d=%s · 末期 %s-%s' % (
        len(out), nd[:4], int(last['period']) + 1, pend,
        last['date'][:4], last['period']))


if __name__ == '__main__':
    main()
